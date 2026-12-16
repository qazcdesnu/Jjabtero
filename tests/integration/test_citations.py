"""인용 데이터의 연결, 가져오기, 저장, 갱신, API를 검증한다.

@doc: knowledge/semantic/design/Citations.md#7-테스트
@doc: knowledge/semantic/design/LibraryStats.md#7-테스트
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from common.citations import AI_TOPIC, A, FakeOpenAlex
from jjabtero.app import create_app
from jjabtero.citations import CACHE_FILE


def test_api_status_and_refresh(tmp_path: Path) -> None:
    """상태 API는 서재·연결·가져온 수를, 새로 받기는 상태를 돌려준다.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """
    openalex = FakeOpenAlex()
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(openalex)),
    )
    client = TestClient(app)
    client.post("/api/papers", json={"title": "T", "openalex_id": A})
    app.state.citations.run_once()
    status = client.get("/api/citations/status").json()
    assert (status["papers"], status["linked"], status["fetched"]) == (1, 1, 1)
    assert client.post("/api/citations/refresh").json()["fetched"] == 0


def test_paper_citations_api_lists_and_marks_library(tmp_path: Path) -> None:
    """논문의 인용 목록은 참고문헌과 피인용을 피인용 많은 순으로 주고, 서재에 있는 논문을 표시한다.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """
    openalex = FakeOpenAlex()
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(openalex)),
    )
    client = TestClient(app)
    paper_id = client.post("/api/papers", json={"title": "T", "openalex_id": A}).json()["id"]
    assert client.get(f"/api/papers/{paper_id}/citations").json()["state"] == "pending"
    app.state.citations.run_once()
    owned = client.post("/api/papers", json={"title": "Owned", "doi": "10.1/w11"}).json()["id"]

    body = client.get(f"/api/papers/{paper_id}/citations").json()
    assert body["state"] == "ready"
    assert (body["window_start"], body["window_end"], body["citing_total"], body["citing_limit"]) == ("2017-06-12", "2018-06-12", 3, 10)
    assert [item["openalex_id"] for item in body["citations"]] == ["W10", "W11", "W12"]
    first = body["citations"][0]
    assert (first["title"], first["authors"], first["doi"], first["shared_refs"], first["cited_by_count"]) == ("Paper W10", ["Kim"], "10.1/w10", 2, 500)
    assert body["citations"][1]["library_paper_id"] == owned
    assert {item["openalex_id"] for item in body["references"]} == {"W1", "W2"}


def test_paper_citations_states_without_link(tmp_path: Path) -> None:
    """DOI가 없으면 no_doi, 찾지 못했으면 not_found, 없는 논문은 404다.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(FakeOpenAlex())),
    )
    client = TestClient(app)
    no_doi = client.post("/api/papers", json={"title": "T"}).json()["id"]
    missing = client.post("/api/papers", json={"title": "M", "doi": "10.1/missing"}).json()["id"]
    app.state.citations.run_once()
    assert client.get(f"/api/papers/{no_doi}/citations").json()["state"] == "no_doi"
    assert client.get(f"/api/papers/{missing}/citations").json()["state"] == "not_found"
    assert client.get("/api/papers/99/citations").status_code == 404


def test_paper_related_api_fills_missing_works(tmp_path: Path) -> None:
    """가까운 논문 API는 점수 순 목록을 주고, 서지 정보가 없는 공동 인용 논문은 OpenAlex에서 받아 둔다.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """
    openalex = FakeOpenAlex()
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(openalex)),
    )
    client = TestClient(app)
    paper_id = client.post("/api/papers", json={"title": "T", "openalex_id": A}).json()["id"]
    assert client.get(f"/api/papers/{paper_id}/related").json()["state"] == "pending"
    app.state.citations.run_once()
    body = client.get(f"/api/papers/{paper_id}/related").json()
    assert (body["state"], body["citing_count"], body["reference_count"]) == ("ready", 3, 2)
    works = {item["openalex_id"]: item for item in body["works"]}
    assert body["works"][0]["openalex_id"] == "W10"
    assert works["W50"]["title"] == "Paper W50"
    assert works["W50"]["cocited"] == 2 and works["W50"]["cites_paper"] is False
    assert (works["W10"]["direction"], works["W10"]["direction_basis"]) == ("later", "citation")
    assert (works["W1"]["direction"], works["W1"]["direction_basis"]) == ("prior", "citation")
    assert (works["W50"]["direction"], works["W50"]["direction_basis"]) == ("later", "date")
    lookups = [r for r in openalex.requests if r.url.params.get("filter", "").startswith("openalex_id:") and "W50" in r.url.params["filter"]]
    assert len(lookups) == 1
    client.get(f"/api/papers/{paper_id}/related")
    lookups = [r for r in openalex.requests if r.url.params.get("filter", "").startswith("openalex_id:") and "W50" in r.url.params["filter"]]
    assert len(lookups) == 1


def test_recommendations_api(tmp_path: Path) -> None:
    """추천 API는 서재 밖 논문을 점수 순으로 주고, 이어진 서재 논문과 서지 정보를 담으며, 서재 DOI는 뺀다.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(FakeOpenAlex())),
    )
    client = TestClient(app)
    empty = client.get("/api/citations/recommendations").json()
    assert (empty["papers"], empty["papers_used"], empty["works"]) == (0, 0, [])
    paper_id = client.post("/api/papers", json={"title": "Base", "openalex_id": A}).json()["id"]
    app.state.citations.run_once()
    client.post("/api/papers", json={"title": "Owned", "doi": "10.1/w11"})
    body = client.get("/api/citations/recommendations").json()
    assert (body["papers"], body["papers_used"]) == (2, 1)
    ids = [item["openalex_id"] for item in body["works"]]
    assert ids[0] == "W10" and "W11" not in ids and A not in ids
    assert body["works"][0]["sources"] == [
        {"paper_id": paper_id, "title": "Base", "direction": "later", "direction_basis": "citation"}
    ]
    assert body["works"][0]["direction"] == "later"
    w1 = next(item for item in body["works"] if item["openalex_id"] == "W1")
    assert (w1["direction"], w1["sources"][0]["direction_basis"]) == ("prior", "citation")
    assert next(item for item in body["works"] if item["openalex_id"] == "W50")["title"] == "Paper W50"


def test_fetched_topic_is_in_every_paper_response(tmp_path: Path) -> None:
    """가져온 학문은 목록, 읽기 상태, 태그 응답에 모두 들어 있다. 가져오기 전에는 비어 있고 캐시 파일을 만들지 않는다.

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
    """
    openalex = FakeOpenAlex()
    openalex.base[A]["primary_topic"] = AI_TOPIC
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(openalex)),
    )
    client = TestClient(app)
    paper_id = client.post("/api/papers", json={"title": "T", "openalex_id": A}).json()["id"]
    before = client.get("/api/papers").json()[0]
    assert (before["field"], before["subfield"]) == (None, None)
    assert not (tmp_path / CACHE_FILE).exists()
    app.state.citations.run_once()
    assert any("primary_topic" in request.url.params.get("select", "") for request in openalex.requests)
    expected = ("Computer Science", "Artificial Intelligence")
    listed = client.get("/api/papers").json()[0]
    assert (listed["field"], listed["subfield"]) == expected
    reading = client.patch(f"/api/papers/{paper_id}", json={"read_status": "reading"}).json()
    assert (reading["field"], reading["subfield"]) == expected
    tagged = client.put(f"/api/papers/{paper_id}/tags", json={"tags": ["nlp"]}).json()
    assert (tagged["field"], tagged["subfield"]) == expected
    assert app.state.citations.store.rows("fetches")[0]["subfield_id"] == "1702"
