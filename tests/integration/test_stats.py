"""서재 통계 계산과 API를 검증한다.

@doc: knowledge/semantic/design/LibraryStats.md#7-테스트
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from jjabtero.app import create_app
from jjabtero.citations import CACHE_FILE


def _openalex(request: httpx2.Request) -> httpx2.Response:
    """W100이 W1을 인용하는 서재를 답하는 가짜 OpenAlex.

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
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

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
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

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
    """
    app = create_app(frontend_dist=tmp_path / "missing", db_path=tmp_path / "library.db")
    assert TestClient(app).get("/api/stats", params={"offset": 900}).status_code == 422
