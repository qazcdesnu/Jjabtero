"""서재 통계 계산과 API를 검증한다.

@doc: knowledge/semantic/design/LibraryStats.md#7-테스트
"""

from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from jjabtero.citations import Topic
from jjabtero.db import create_db_engine, upgrade_database
from jjabtero.library import PaperData, ReadingUpdate, add_paper, update_reading
from jjabtero.models import Paper
from jjabtero.stats import TOP_NAMES, compute_stats, months

AI = Topic("17", "Computer Science", "1702", "Artificial Intelligence")


ALGEBRA = Topic("26", "Mathematics", "2602", "Algebra and Number Theory")


def counts(items) -> list[tuple]:
    """막대를 (key, count)로 줄인다.

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
    """
    return [(item.key, item.count) for item in items]


def test_months_fill_gaps_and_use_offset() -> None:
    """달은 주어진 시간대로 나누고, 처음 달부터 마지막 달까지 빈 달을 0으로 채운다. 시간대가 없는 시각은 UTC다.

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
    """
    times = [datetime(2026, 10, 31, 16, 0), datetime(2026, 12, 5, tzinfo=UTC), datetime(2027, 1, 2, tzinfo=UTC)]
    assert counts(months(times, 0)) == [("2026-10", 1), ("2026-11", 0), ("2026-12", 1), ("2027-01", 1)]
    # 한국 시각으로는 10월 31일 16시(UTC)가 11월 1일이다.
    assert counts(months(times, 540))[:2] == [("2026-11", 1), ("2026-12", 1)]
    assert months([], 540) == []


def test_compute_stats_counts_every_item(tmp_path: Path) -> None:
    """요약, 연도, 다 읽은 시기, 종류, 태그, 세부 학문, 저자, 게재처, 많이 인용된 논문을 센다.

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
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
