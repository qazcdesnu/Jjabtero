"""서재 통계 API. 서재 데이터베이스와 인용 캐시를 읽기만 한다.

@doc: knowledge/semantic/design/LibraryStats.md#4-api
"""

from collections import Counter
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Query, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from jjabtero.citation_graph import build_graph
from jjabtero.citations import CitationSync, Topic
from jjabtero.models import Annotation, Paper

# 저자·게재처는 많은 순으로 이만큼만 보여 준다.
TOP_NAMES = 15
# 많이 인용된 논문 표의 길이
TOP_PAPERS = 10
# UTC와의 차이로 받을 수 있는 범위(분). 실제 시간대는 -12시간에서 +14시간 사이다.
MAX_OFFSET = 14 * 60

SUMMARY_LABELS = (
    ("total", "전체"),
    ("to-read", "읽을 것"),
    ("reading", "읽는 중"),
    ("read", "다 읽음"),
    ("has_pdf", "PDF 있음"),
    ("annotated", "하이라이트·영역 메모"),
    ("noted", "메모"),
    ("linked", "OpenAlex 연결"),
)


class StatItem(BaseModel):
    """통계 항목의 막대 하나.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """

    key: str | int | None
    label: str
    count: int
    # 세부 학문이 속한 학문 이름
    group: str | None = None


class TopPaper(BaseModel):
    """많이 인용된 논문 표의 한 줄.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """

    paper_id: int
    title: str
    count: int


class LibraryStats(BaseModel):
    """`GET /api/stats` 응답.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """

    summary: list[StatItem]
    years: list[StatItem]
    added: list[StatItem]
    finished: list[StatItem]
    finished_unknown: int
    item_types: list[StatItem]
    tags: list[StatItem]
    subfields: list[StatItem]
    authors: list[StatItem]
    venues: list[StatItem]
    cited_in_library: list[TopPaper]
    cited_overall: list[TopPaper]


def _ranked(counts: Counter[str], limit: int | None = None) -> list[StatItem]:
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [StatItem(key=name, label=name, count=count) for name, count in ordered[:limit]]


def _month_key(value: datetime, offset: int) -> tuple[int, int]:
    # SQLite는 시간대를 지우고 돌려주므로, 시간대가 없으면 UTC로 본다.
    moment = value if value.tzinfo else value.replace(tzinfo=UTC)
    local = moment.astimezone(UTC) + timedelta(minutes=offset)
    return local.year, local.month


def months(times: Iterable[datetime], offset: int) -> list[StatItem]:
    """시각들을 `offset`분 시간대의 달로 세어, 처음 달부터 마지막 달까지 빈 달은 0으로 채워 돌려준다.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """
    counts = Counter(_month_key(value, offset) for value in times)
    if not counts:
        return []
    (year, month), last = min(counts), max(counts)
    items = []
    while (year, month) <= last:
        key = f"{year:04d}-{month:02d}"
        items.append(StatItem(key=key, label=key, count=counts.get((year, month), 0)))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return items


def compute_stats(
    papers: list[Paper],
    annotated: set[int],
    topics: dict[str, Topic],
    cited_counts: dict[str, int],
    incoming: dict[int, int],
    offset: int,
) -> LibraryStats:
    """고른 논문들의 통계를 계산한다.

    `annotated`는 주석이 있는 논문 ID, `topics`와 `cited_counts`는 OpenAlex ID에서 학문과 피인용 수로,
    `incoming`은 논문 ID에서 서재 안에서 인용된 수로 간다.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """
    status = Counter(paper.read_status for paper in papers)
    summary_counts = {
        "total": len(papers),
        **{key: status.get(key, 0) for key in ("to-read", "reading", "read")},
        "has_pdf": sum(1 for paper in papers if paper.pdf is not None),
        "annotated": sum(1 for paper in papers if paper.id in annotated),
        "noted": sum(1 for paper in papers if paper.note),
        "linked": sum(1 for paper in papers if paper.openalex_id),
    }
    summary = [StatItem(key=key, label=label, count=summary_counts[key]) for key, label in SUMMARY_LABELS]

    year_counts = Counter(paper.year for paper in papers)
    years = [StatItem(key=year, label=str(year), count=year_counts[year]) for year in sorted(y for y in year_counts if y is not None)]
    if None in year_counts:
        years.append(StatItem(key=None, label="연도 없음", count=year_counts[None]))

    finished_times = [paper.finished_at for paper in papers if paper.finished_at is not None]

    subfield_counts: Counter[str] = Counter()
    groups: dict[str, str | None] = {}
    unknown_topic = 0
    for paper in papers:
        topic = topics.get(paper.openalex_id or "")
        if topic is None or topic.subfield is None:
            unknown_topic += 1
            continue
        subfield_counts[topic.subfield] += 1
        groups.setdefault(topic.subfield, topic.field)
    subfields = [item.model_copy(update={"group": groups[str(item.key)]}) for item in _ranked(subfield_counts)]
    if unknown_topic:
        subfields.append(StatItem(key=None, label="주제 모름", count=unknown_topic))

    def top(counts: dict[int, int]) -> list[TopPaper]:
        rows = [(count, paper) for paper in papers if (count := counts.get(paper.id, 0)) > 0]
        rows.sort(key=lambda row: (-row[0], row[1].id))
        return [TopPaper(paper_id=paper.id, title=paper.title, count=count) for count, paper in rows[:TOP_PAPERS]]

    overall = {paper.id: cited_counts[paper.openalex_id] for paper in papers if paper.openalex_id in cited_counts}
    return LibraryStats(
        summary=summary,
        years=years,
        added=months((paper.created_at for paper in papers), offset),
        finished=months(finished_times, offset),
        finished_unknown=status.get("read", 0) - len(finished_times),
        item_types=_ranked(Counter(paper.item_type for paper in papers)),
        tags=_ranked(Counter(tag for paper in papers for tag in paper.tag_names)),
        subfields=subfields,
        authors=_ranked(Counter(name for paper in papers for name in dict.fromkeys(paper.author_names)), TOP_NAMES),
        venues=_ranked(Counter(paper.venue for paper in papers if paper.venue), TOP_NAMES),
        cited_in_library=top(incoming),
        cited_overall=top(overall),
    )


def library_citation_counts(sync: CitationSync, papers: list[Paper]) -> dict[int, int]:
    """고른 논문들 사이의 인용 선을 인용 그래프와 같은 방법으로 그려, 논문마다 들어오는 선 수를 센다.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """
    store = sync.existing_store()
    if store is None:
        return {}
    rows_by_paper = {}
    for paper in papers:
        if paper.openalex_id:
            rows = store.relation_rows(paper.openalex_id)
            if rows["references"] or rows["citations"]:
                rows_by_paper[paper.openalex_id] = rows
    graph = build_graph(papers, rows_by_paper, {}, {}, [], sync.s2_store.references())
    by_node = {node.id: node.paper_id for node in graph.nodes}
    counts: Counter[int] = Counter()
    for edge in graph.edges:
        target = by_node.get(edge.target)
        if edge.kind == "cites" and target is not None:
            counts[target] += 1
    return dict(counts)


# @doc: knowledge/semantic/design/LibraryStats.md#4-api
router = APIRouter(prefix="/api")


@router.get("/stats")
def library_stats(
    request: Request,
    tags: Annotated[list[str] | None, Query()] = None,
    offset: Annotated[int, Query(ge=-MAX_OFFSET, le=MAX_OFFSET)] = 0,
) -> LibraryStats:
    """`GET /api/stats`를 처리한다. `tags`를 주면 그 태그를 모두 가진 서재 논문만 센다.

    @doc: knowledge/semantic/design/LibraryStats.md#4-api
    """
    sync: CitationSync = request.app.state.citations
    with Session(request.app.state.engine) as session:
        wanted = set(tags or [])
        papers = [paper for paper in session.scalars(select(Paper).order_by(Paper.id)) if wanted <= set(paper.tag_names)]
        annotated = set(session.scalars(select(Annotation.paper_id).distinct()))
        work_ids = {paper.openalex_id for paper in papers if paper.openalex_id}
        store = sync.existing_store()
        topics = store.topics(work_ids) if store else {}
        cited = store.cited_counts(work_ids) if store else {}
        return compute_stats(papers, annotated, topics, cited, library_citation_counts(sync, papers), offset)
