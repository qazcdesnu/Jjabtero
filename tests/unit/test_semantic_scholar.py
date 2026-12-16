"""Semantic Scholar 참고문헌으로 서재 논문 사이 인용을 확인하는 일을 검증한다.

@doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx2
import pytest
from sqlalchemy import create_engine

from common.semantic_scholar import FakeS2, ref
from jjabtero.semantic_scholar import (
    PaperKeys,
    RequestGap,
    S2BudgetError,
    S2Store,
    arxiv_id,
    fetch_references,
    library_cites,
    paper_keys,
    refresh_references,
    same_paper,
)

NOW = datetime(2026, 11, 15, tzinfo=UTC)


def client_for(fake: FakeS2) -> httpx2.Client:
    """가짜 Semantic Scholar로 가는 HTTP 클라이언트.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    return httpx2.Client(transport=httpx2.MockTransport(fake))


def test_identifiers() -> None:
    """arXiv ID는 버전과 머리를 떼고, arXiv DOI에서 arXiv ID를 얻으며, 짧은 제목은 쓰지 않는다.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    assert arxiv_id("arXiv:1706.03762v5") == "1706.03762"
    keys = paper_keys("10.48550/arXiv.1706.03762", "Attention Is All You Need")
    assert keys == PaperKeys("10.48550/arxiv.1706.03762", "1706.03762", "attention is all you need")
    assert paper_keys(None, "Adam").title is None
    assert same_paper(keys, PaperKeys(None, "1706.03762", None))
    assert same_paper(keys, PaperKeys("10.5555/other", None, "attention is all you need"))
    assert not same_paper(keys, PaperKeys("10.5555/other", "1234.5678", "something else entirely"))


def test_fetch_references_by_doi_then_title() -> None:
    """DOI로 받고, DOI로 없으면 제목이 똑같은 논문으로 받으며, 제목이 다르면 없음이고, 429는 알린다.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    fake = FakeS2(
        {"DOI:10.1/a": [ref("Long Short-Term Memory", doi="10.1162/NECO")], "P9": [ref("Deep Residual Learning for Image Recognition")]},
        {"P9": "Squeeze-and-Excitation Networks"},
    )
    http = client_for(fake)
    assert fetch_references(http, "10.1/a") == [PaperKeys("10.1162/neco", None, "long short term memory")]
    by_title = fetch_references(http, "10.1109/cvpr.2018.00745", "Squeeze-and-Excitation Networks")
    assert by_title == [PaperKeys(None, None, "deep residual learning for image recognition")]
    assert fetch_references(http, "10.1/none", "A Paper That Does Not Exist") is None
    assert fetch_references(http, "10.1/none") is None
    fake.limited = True
    with pytest.raises(S2BudgetError):
        fetch_references(http, "10.1/a")


def test_refresh_saves_skips_fresh_and_stops_on_limit(tmp_path: Path) -> None:
    """오래된 논문만 받고, 7일 안에 받은 논문은 건너뛰며, 429에서 멈추고, 서재에 없는 논문은 지운다.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    store = S2Store(create_engine(f"sqlite:///{tmp_path / 'cache.db'}"))
    fake = FakeS2({"DOI:10.1/a": [ref("Long Short-Term Memory")], "DOI:10.1/b": []})
    http = client_for(fake)
    papers = [("10.1/a", "A"), ("10.1/b", "B"), ("10.1/c", "C")]
    assert refresh_references(http, store, papers, NOW) == (3, "")
    assert store.references() == {"10.1/a": [PaperKeys(None, None, "long short term memory")]}
    assert store.checked_count({"10.1/a", "10.1/b", "10.1/c"}) == 2
    assert refresh_references(http, store, papers, NOW + timedelta(days=1)) == (0, "")
    fake.limited = True
    count, error = refresh_references(http, store, papers, NOW + timedelta(days=8))
    assert count == 0 and "잠시 막았습니다" in error
    refresh_references(http, store, [("10.1/b", "B")], NOW + timedelta(days=8))
    assert store.references() == {}


def test_library_cites_matches_by_doi_arxiv_and_title() -> None:
    """참고문헌을 서재 논문과 DOI, arXiv ID, 제목으로 맞추고, 자기 자신은 잇지 않는다.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    papers = [
        ("p1", "10.48550/arxiv.1706.03762", paper_keys("10.48550/arxiv.1706.03762", "Attention Is All You Need")),
        ("p2", "10.1/bahdanau", paper_keys("10.1/bahdanau", "Neural Machine Translation by Jointly Learning")),
        ("p3", "10.1/bert", paper_keys("10.1/bert", "BERT: Pre-training of Deep Bidirectional Transformers")),
        ("p4", None, paper_keys(None, "Long Short-Term Memory")),
    ]
    references = {
        "10.48550/arxiv.1706.03762": [
            PaperKeys(None, None, "neural machine translation by jointly learning"),
            PaperKeys(None, None, "long short term memory"),
            PaperKeys(None, "1706.03762", None),
        ],
        "10.1/bert": [PaperKeys(None, "1706.03762", None)],
    }
    assert library_cites(papers, references) == {("p1", "p2"), ("p1", "p4"), ("p3", "p1")}


def test_request_gap_spaces_every_request(monkeypatch: pytest.MonkeyPatch) -> None:
    """요청 시작 사이를 1.1초 띄운다. 이미 지난 만큼은 기다리지 않는다(이슈 I38).

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    monkeypatch.setattr("jjabtero.semantic_scholar.S2_REQUEST_GAP_SECONDS", 1.1)
    now = [100.0]
    waits: list[float] = []

    def sleep(seconds: float) -> None:
        waits.append(round(seconds, 3))
        now[0] += seconds

    gap = RequestGap(clock=lambda: now[0], sleep=sleep)
    gap.wait()
    now[0] += 0.3
    gap.wait()
    gap.wait()
    now[0] += 5
    gap.wait()
    assert waits == [0.8, 1.1]


def test_every_request_of_one_paper_waits_for_gap(monkeypatch: pytest.MonkeyPatch) -> None:
    """논문 하나를 제목으로 찾느라 요청이 세 번 나가도 요청마다 간격을 지킨다(이슈 I38).

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    waits: list[str] = []

    class CountingGap:
        def wait(self) -> None:
            waits.append(fake.paths[-1] if fake.paths else "")

    fake = FakeS2({"P9": [ref("Deep Residual Learning for Image Recognition")]}, {"P9": "Squeeze-and-Excitation Networks"})
    monkeypatch.setattr("jjabtero.semantic_scholar._request_gap", CountingGap())
    fetch_references(client_for(fake), "10.1109/cvpr.2018.00745", "Squeeze-and-Excitation Networks")
    assert fake.paths == ["DOI:10.1109/cvpr.2018.00745/references", "search/match", "P9/references"]
    assert len(waits) == 3
