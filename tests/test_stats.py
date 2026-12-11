"""서재 통계 계산과 API를 검증한다.

@doc: docs/design/LibraryStats.md#7-테스트
"""

from datetime import UTC, datetime
from pathlib import Path

import httpx2
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from jjabtero.app import create_app
from jjabtero.citations import CACHE_FILE, Topic
from jjabtero.db import create_db_engine, upgrade_database
from jjabtero.library import PaperData, ReadingUpdate, add_paper, update_reading
from jjabtero.models import Paper
from jjabtero.stats import TOP_NAMES, compute_stats, months

AI = Topic("17", "Computer Science", "1702", "Artificial Intelligence")
ALGEBRA = Topic("26", "Mathematics", "2602", "Algebra and Number Theory")


def counts(items) -> list[tuple]:
    """막대를 (key, count)로 줄인다.

    @doc: docs/design/LibraryStats.md#7-테스트
    """
    return [(item.key, item.count) for item in items]


def test_months_fill_gaps_and_use_offset() -> None:
    """달은 주어진 시간대로 나누고, 처음 달부터 마지막 달까지 빈 달을 0으로 채운다. 시간대가 없는 시각은 UTC다.

    @doc: docs/design/LibraryStats.md#7-테스트
    """
    times = [datetime(2026, 10, 31, 16, 0), datetime(2026, 12, 5, tzinfo=UTC), datetime(2027, 1, 2, tzinfo=UTC)]
    assert counts(months(times, 0)) == [("2026-10", 1), ("2026-11", 0), ("2026-12", 1), ("2027-01", 1)]
    # 한국 시각으로는 10월 31일 16시(UTC)가 11월 1일이다.
    assert counts(months(times, 540))[:2] == [("2026-11", 1), ("2026-12", 1)]
    assert months([], 540) == []


def test_compute_stats_counts_every_item(tmp_path: Path) -> None:
    """요약, 연도, 다 읽은 시기, 종류, 태그, 세부 학문, 저자, 게재처, 많이 인용된 논문을 센다.

    @doc: docs/design/LibraryStats.md#7-테스트
    """
    engine = create_db_engine(tmp_path / "library.db")
    upgrade_database(engine)
    with Session(engine) as session:
        a = add_paper(session, PaperData(title="A", authors=["Kim", "Lee"], year=2020, venue="NeurIPS", tags=["nlp"], openalex_id="W1"))
        b = add_paper(session, PaperData(title="B", authors=["Kim"], year=2018, venue="NeurIPS", item_type="book", openalex_id="W2"))
        c = add_paper(session, PaperData(title="C", authors=[f"Author {i}" for i in range(20)], openalex_id="W3"))
        d = add_paper(session, PaperData(title="D", tags=["nlp"]))
        update_reading(session, a.id, ReadingUpdate(read_status="read", note="좋음"))
        b.read_status = "read"
        update_reading(session, c.id, ReadingUpdate(read_status="reading"))
        papers = list(session.scalars(select(Paper).order_by(Paper.id)))
        stats = compute_stats(
            papers,
            annotated={b.id},
            topics={"W1": AI, "W2": AI, "W3": ALGEBRA},
            cited_counts={"W1": 100, "W2": 5000},
            incoming={a.id: 2, b.id: 1, d.id: 0},
            offset=540,
        )

        assert counts(stats.summary) == [
            ("total", 4),
            ("to-read", 1),
            ("reading", 1),
            ("read", 2),
            ("has_pdf", 0),
            ("annotated", 1),
            ("noted", 1),
            ("linked", 3),
        ]
        assert counts(stats.years) == [(2018, 1), (2020, 1), (None, 2)]
        assert stats.years[-1].label == "연도 없음"
        assert sum(item.count for item in stats.added) == 4
        assert sum(item.count for item in stats.finished) == 1
        assert stats.finished_unknown == 1
        assert counts(stats.item_types) == [("other", 3), ("book", 1)]
        assert counts(stats.tags) == [("nlp", 2)]
        assert [(item.key, item.count, item.group) for item in stats.subfields] == [
            ("Artificial Intelligence", 2, "Computer Science"),
            ("Algebra and Number Theory", 1, "Mathematics"),
            (None, 1, None),
        ]
        assert stats.subfields[-1].label == "주제 모름"
        assert len(stats.authors) == TOP_NAMES
        assert counts(stats.authors)[0] == ("Kim", 2)
        assert counts(stats.venues) == [("NeurIPS", 2)]
        assert [(row.title, row.count) for row in stats.cited_in_library] == [("A", 2), ("B", 1)]
        assert [(row.title, row.count) for row in stats.cited_overall] == [("B", 5000), ("A", 100)]


def _openalex(request: httpx2.Request) -> httpx2.Response:
    """W100이 W1을 인용하는 서재를 답하는 가짜 OpenAlex.

    @doc: docs/design/LibraryStats.md#7-테스트
    """
    if request.url.host != "api.openalex.org":
        return httpx2.Response(404, json={})
    path = request.url.path
    bases = {
        "/works/W100": {"id": "https://openalex.org/W100", "publication_date": "2020-01-01", "cited_by_count": 50, "referenced_works": ["https://openalex.org/W1"]},
        "/works/W1": {"id": "https://openalex.org/W1", "publication_date": "2018-01-01", "cited_by_count": 900, "referenced_works": []},
    }
    if path in bases:
        return httpx2.Response(200, json=bases[path])
    flt = request.url.params.get("filter", "")
    if flt.startswith("cites:"):
        return httpx2.Response(200, json={"meta": {"count": 0}, "results": []})
    ids = flt.removeprefix("openalex_id:").split("|")
    results = [{"id": f"https://openalex.org/{work_id}", "display_name": work_id, "publication_year": 2018} for work_id in ids]
    return httpx2.Response(200, json={"meta": {"count": len(ids)}, "results": results})


def test_stats_api_filters_by_tags_and_reads_citation_cache(tmp_path: Path) -> None:
    """태그로 거르고, 캐시가 없으면 인용 항목을 비우며 파일을 만들지 않는다. 가져온 뒤에는 서재 안 인용과 피인용 수가 보인다.

    @doc: docs/design/LibraryStats.md#7-테스트
    """
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(_openalex)),
    )
    client = TestClient(app)
    client.post("/api/papers", json={"title": "Citing", "openalex_id": "W100", "tags": ["nlp"]})
    client.post("/api/papers", json={"title": "Cited", "openalex_id": "W1", "tags": ["nlp", "old"]})
    client.post("/api/papers", json={"title": "Other"})

    before = client.get("/api/stats").json()
    assert before["summary"][0] == {"key": "total", "label": "전체", "count": 3, "group": None}
    assert (before["cited_in_library"], before["cited_overall"]) == ([], [])
    assert not (tmp_path / CACHE_FILE).exists()
    assert client.get("/api/stats", params={"tags": ["nlp", "old"]}).json()["summary"][0]["count"] == 1

    app.state.citations.run_once()
    after = client.get("/api/stats", params={"tags": ["nlp"], "offset": 540}).json()
    assert after["summary"][0]["count"] == 2
    assert [(row["title"], row["count"]) for row in after["cited_in_library"]] == [("Cited", 1)]
    assert [(row["title"], row["count"]) for row in after["cited_overall"]] == [("Cited", 900), ("Citing", 50)]


def test_stats_api_rejects_impossible_offset(tmp_path: Path) -> None:
    """시간대 차이가 14시간을 넘으면 422다.

    @doc: docs/design/LibraryStats.md#7-테스트
    """
    app = create_app(frontend_dist=tmp_path / "missing", db_path=tmp_path / "library.db")
    assert TestClient(app).get("/api/stats", params={"offset": 900}).status_code == 422
