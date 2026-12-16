"""서재 인용 그래프의 데이터와 API를 검증한다.

@doc: knowledge/semantic/design/CitationGraph.md#5-테스트
@doc: knowledge/semantic/design/Tags.md#6-테스트
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from common.citations import A, FakeOpenAlex
from jjabtero.app import create_app


def make_client(tmp_path: Path) -> tuple[TestClient, object]:
    """가짜 OpenAlex를 쓰는 앱. 서재 논문 W10의 OpenAlex 응답을 더한다.

    @doc: knowledge/semantic/design/CitationGraph.md#5-테스트
    """
    openalex = FakeOpenAlex()
    openalex.base["W10"] = {
        "id": "https://openalex.org/W10",
        "publication_date": "2018-01-01",
        "referenced_works": ["https://openalex.org/W1", f"https://openalex.org/{A}"],
    }
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(openalex)),
    )
    app.state.fake_openalex = openalex
    return TestClient(app), app


def test_graph_api_library_and_outside(tmp_path: Path) -> None:
    """그래프 API는 서재 논문을 모두 점으로, 서재 사이 인용을 선으로 주고, 고르면 서재 밖 논문을 더한다.

    @doc: knowledge/semantic/design/CitationGraph.md#5-테스트
    """
    client, app = make_client(tmp_path)
    base = client.post("/api/papers", json={"title": "Base", "openalex_id": A, "authors": ["Kim"]}).json()["id"]
    later = client.post("/api/papers", json={"title": "Later", "openalex_id": "W10"}).json()["id"]
    bare = client.post("/api/papers", json={"title": "No DOI"}).json()["id"]
    app.state.citations.run_once()

    body = client.get("/api/citations/graph").json()
    nodes = {node["id"]: node for node in body["nodes"]}
    assert set(nodes) == {f"p{base}", f"p{later}", f"p{bare}"}
    assert nodes[f"p{base}"]["year"] == 2017 and nodes[f"p{base}"]["authors"] == ["Kim"]
    assert nodes[f"p{bare}"]["has_data"] is False and nodes[f"p{base}"]["has_data"] is True
    assert {"source": f"p{later}", "target": f"p{base}", "kind": "cites", "shared_refs": 0, "cocited": 0} in body["edges"]

    wide = client.get("/api/citations/graph", params={"outside": 3}).json()
    outside = [node for node in wide["nodes"] if node["paper_id"] is None]
    assert len(outside) == 3 and all(node["score"] for node in outside)
    assert outside[0]["title"].startswith("Paper ")
    ids = {node["id"] for node in wide["nodes"]}
    assert all(edge["source"] in ids and edge["target"] in ids for edge in wide["edges"])
    assert client.get("/api/citations/graph", params={"outside": 31}).status_code == 422


def test_graph_api_outside_references(tmp_path: Path) -> None:
    """서재 밖 논문의 참고문헌을 한 번 받아 두고 그 인용 선을 그린다. 받지 못해도 그래프는 나온다.

    @doc: knowledge/semantic/design/CitationGraph.md#5-테스트
    """
    client, app = make_client(tmp_path)
    openalex = app.state.fake_openalex
    client.post("/api/papers", json={"title": "Base", "openalex_id": A})
    app.state.citations.run_once()
    candidates = ["W1", "W2", "W50", "W60", "W10", "W11", "W12"]
    openalex.refs = {work_id: [A, *candidates] for work_id in candidates}

    def ref_requests() -> int:
        return sum(1 for request in openalex.requests if request.url.params.get("select") == "id,referenced_works")

    body = client.get("/api/citations/graph", params={"outside": 3}).json()
    outside = [node["id"] for node in body["nodes"] if node["paper_id"] is None]
    edges = {(edge["source"], edge["target"], edge["kind"]) for edge in body["edges"]}
    assert len(outside) == 3 and ref_requests() == 1
    assert all((a, b, "cites") in edges for a in outside for b in outside if a != b)
    assert not any(kind == "related" and source in outside or kind == "related" and target in outside for source, target, kind in edges)
    client.get("/api/citations/graph", params={"outside": 3})
    assert ref_requests() == 1

    with app.state.citations.store.engine.begin() as connection:
        connection.exec_driver_sql("DELETE FROM outside_references")
    openalex.budget_left = 0
    assert len(client.get("/api/citations/graph", params={"outside": 3}).json()["nodes"]) == 4


def test_graph_api_filters_by_tags(tmp_path: Path) -> None:
    """태그를 주면 그 태그를 모두 가진 서재 논문만 점이 되고, 서재 밖 추천은 그 논문들로 계산하되 서재의 다른 논문은 추천하지 않는다.

    @doc: knowledge/semantic/design/CitationGraph.md#5-테스트
    """
    client, app = make_client(tmp_path)
    base = client.post("/api/papers", json={"title": "Base", "openalex_id": A, "tags": ["nlp", "core"]}).json()["id"]
    later = client.post("/api/papers", json={"title": "Later", "openalex_id": "W10", "tags": ["nlp"]}).json()["id"]
    client.post("/api/papers", json={"title": "Other", "openalex_id": "W11", "tags": ["cv"]})
    app.state.citations.run_once()

    nlp = client.get("/api/citations/graph", params={"tags": ["nlp"]}).json()
    assert {node["id"] for node in nlp["nodes"]} == {f"p{base}", f"p{later}"}
    both = client.get("/api/citations/graph", params=[("tags", "nlp"), ("tags", "core")]).json()
    assert {node["id"] for node in both["nodes"]} == {f"p{base}"}
    assert client.get("/api/citations/graph", params={"tags": ["none"]}).json() == {"nodes": [], "edges": []}
    wide = client.get("/api/citations/graph", params={"tags": ["core"], "outside": 5}).json()
    outside_ids = {node["openalex_id"] for node in wide["nodes"] if node["paper_id"] is None}
    assert outside_ids and "W10" not in outside_ids and "W11" not in outside_ids


def test_graph_nodes_carry_dates(tmp_path: Path) -> None:
    """그래프의 서재 점은 인용 데이터의 공개일을, 서재 밖 점은 서지 정보의 공개일을 정밀도와 함께 가진다.

    @doc: knowledge/semantic/design/CitationGraph.md#5-테스트
    """
    client, app = make_client(tmp_path)
    base = client.post("/api/papers", json={"title": "Base", "openalex_id": A}).json()["id"]
    app.state.citations.run_once()
    body = client.get("/api/citations/graph", params={"outside": 3}).json()
    nodes = {node["id"]: node for node in body["nodes"]}
    assert (nodes[f"p{base}"]["date"], nodes[f"p{base}"]["date_precision"]) == ("2017-06-12", "day")
    outside = [node for node in body["nodes"] if node["paper_id"] is None]
    assert all(node["date_precision"] in ("day", "year") for node in outside)
