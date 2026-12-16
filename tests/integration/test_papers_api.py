"""논문 검색, 추가, 목록, 삭제 API를 검증한다.

@doc: knowledge/semantic/design/PaperSearch.md#5-테스트
@doc: knowledge/semantic/design/LibraryView.md#4-테스트
@doc: knowledge/semantic/design/ReadingStatus.md#4-테스트
@doc: knowledge/semantic/design/AddPaper.md#6-테스트
@doc: knowledge/semantic/design/LibraryStats.md#7-테스트
"""

from pathlib import Path

import httpx2
import pytest
from fastapi.testclient import TestClient

from common.fakes import OPENALEX_BODY, fixed_responses, make_client
from jjabtero.app import create_app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    """임시 데이터베이스와 가짜 검색 응답을 쓰는 앱의 테스트 클라이언트.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=make_client(fixed_responses),
    )
    return TestClient(app)


def test_search_returns_results_from_all_sources(client: TestClient) -> None:
    """검색원을 고르지 않으면 모든 검색원의 결과를 합쳐 돌려준다.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    response = client.get("/api/search", params={"q": " attention "})
    assert response.status_code == 200
    body = response.json()
    assert [result["source"] for result in body["results"]] == [
        "openalex",
        "openalex",
        "openalex",
        "arxiv",
    ]
    assert all(result["library_paper_id"] is None for result in body["results"])
    assert body["errors"] == []


def test_search_marks_papers_in_library(client: TestClient) -> None:
    """서재에 같은 DOI의 논문이 있으면 그 ID를 채운다.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    created = client.post(
        "/api/papers", json={"title": "Attention", "doi": "10.48550/arXiv.1706.03762"}
    ).json()
    results = client.get("/api/search", params={"q": "attention", "sources": "openalex"}).json()
    assert results["results"][0]["library_paper_id"] == created["id"]
    assert results["results"][1]["library_paper_id"] is None


@pytest.mark.parametrize(
    "params", [{"q": "   "}, {"q": "x", "sources": "scholar"}, {"q": "x", "limit": 0}, {"q": "x", "mode": "venue"}]
)
def test_search_rejects_invalid_query(client: TestClient, params: dict[str, str]) -> None:
    """빈 검색어, 모르는 검색원, 범위 밖 결과 수, 모르는 검색 방식은 422다.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    assert client.get("/api/search", params=params).status_code == 422


def test_create_paper_returns_201(client: TestClient) -> None:
    """논문을 만들면 201과 저장된 논문을 돌려준다.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    response = client.post(
        "/api/papers",
        json={
            "title": "Attention Is All You Need",
            "authors": ["Ashish Vaswani"],
            "item_type": "preprint",
            "year": 2017,
            "doi": "https://doi.org/10.48550/arXiv.1706.03762",
            "tags": ["transformer"],
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["authors"] == ["Ashish Vaswani"]
    assert body["doi"] == "10.48550/arxiv.1706.03762"
    assert body["tags"] == ["transformer"]


def test_create_paper_duplicate_doi_returns_409(client: TestClient) -> None:
    """DOI가 겹치면 409와 이미 있는 논문 ID를 돌려준다.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    first = client.post("/api/papers", json={"title": "A", "doi": "10.1000/x"}).json()
    response = client.post("/api/papers", json={"title": "B", "doi": "10.1000/X"})
    assert response.status_code == 409
    assert response.json()["detail"]["paper_id"] == first["id"]


def test_create_paper_invalid_returns_422(client: TestClient) -> None:
    """검증 오류는 422다.

    @doc: knowledge/semantic/design/PaperSearch.md#5-테스트
    """
    assert client.post("/api/papers", json={"title": " "}).status_code == 422


def test_read_papers_newest_first(client: TestClient) -> None:
    """목록은 최근에 넣은 논문부터 저자와 태그를 담아 돌려준다.

    @doc: knowledge/semantic/design/LibraryView.md#4-테스트
    """
    client.post("/api/papers", json={"title": "old", "authors": ["Kim"]})
    client.post("/api/papers", json={"title": "new", "tags": ["nlp"]})
    papers = client.get("/api/papers").json()
    assert [paper["title"] for paper in papers] == ["new", "old"]
    assert papers[0]["tags"] == ["nlp"]
    assert papers[1]["authors"] == ["Kim"]


def test_read_papers_empty(client: TestClient) -> None:
    """서재가 비면 빈 목록이다.

    @doc: knowledge/semantic/design/LibraryView.md#4-테스트
    """
    assert client.get("/api/papers").json() == []


def test_remove_paper_returns_204(client: TestClient) -> None:
    """지우면 204이고 목록에서 사라진다.

    @doc: knowledge/semantic/design/LibraryView.md#4-테스트
    """
    paper = client.post("/api/papers", json={"title": "A"}).json()
    response = client.delete(f"/api/papers/{paper['id']}")
    assert response.status_code == 204
    assert client.get("/api/papers").json() == []


def test_remove_missing_paper_returns_404(client: TestClient) -> None:
    """없는 ID를 지우면 404다.

    @doc: knowledge/semantic/design/LibraryView.md#4-테스트
    """
    assert client.delete("/api/papers/999").status_code == 404


def test_change_reading_returns_updated_paper(client: TestClient) -> None:
    """상태와 메모를 바꾸면 200과 바뀐 논문을 돌려주고, 새 논문은 읽을 것이다.

    @doc: knowledge/semantic/design/ReadingStatus.md#4-테스트
    """
    paper = client.post("/api/papers", json={"title": "A"}).json()
    assert (paper["read_status"], paper["note"]) == ("to-read", None)
    response = client.patch(f"/api/papers/{paper['id']}", json={"read_status": "read", "note": "메모"})
    assert response.status_code == 200
    assert (response.json()["read_status"], response.json()["note"]) == ("read", "메모")


def test_change_reading_returns_read_at(client: TestClient) -> None:
    """다 읽음으로 바꾸면 응답에 다 읽은 시각이 있고, 다른 상태로 바꾸면 비어 있다.

    @doc: knowledge/semantic/design/LibraryStats.md#7-테스트
    """
    paper = client.post("/api/papers", json={"title": "A"}).json()
    assert paper["read_at"] is None
    read = client.patch(f"/api/papers/{paper['id']}", json={"read_status": "read"}).json()
    assert read["read_at"] is not None
    assert client.get("/api/papers").json()[0]["read_at"] == read["read_at"]
    assert client.patch(f"/api/papers/{paper['id']}", json={"read_status": "to-read"}).json()["read_at"] is None


def test_change_reading_missing_returns_404(client: TestClient) -> None:
    """없는 ID면 404다.

    @doc: knowledge/semantic/design/ReadingStatus.md#4-테스트
    """
    assert client.patch("/api/papers/999", json={"read_status": "read"}).status_code == 404


def test_change_reading_invalid_returns_422(client: TestClient) -> None:
    """모르는 상태는 422다.

    @doc: knowledge/semantic/design/ReadingStatus.md#4-테스트
    """
    paper = client.post("/api/papers", json={"title": "A"}).json()
    assert client.patch(f"/api/papers/{paper['id']}", json={"read_status": "done"}).status_code == 422



def test_change_info_keeps_tags_and_reading(client: TestClient) -> None:
    """서지 정보를 바꾸면 200과 바뀐 논문을 돌려주고, 태그·읽기 상태·메모는 그대로다.

    @doc: knowledge/semantic/design/AddPaper.md#6-테스트
    """
    paper = client.post("/api/papers", json={"title": "Draft", "tags": ["책"]}).json()
    client.patch(f"/api/papers/{paper['id']}", json={"read_status": "reading", "note": "메모"})
    info = {
        "title": " The Book ",
        "authors": ["Kim", " ", "Lee"],
        "item_type": "book",
        "year": 2020,
        "venue": "MIT Press",
        "doi": None,
        "url": None,
    }
    response = client.put(f"/api/papers/{paper['id']}", json=info)
    assert response.status_code == 200
    body = response.json()
    assert (body["title"], body["authors"], body["item_type"], body["year"], body["venue"]) == (
        "The Book",
        ["Kim", "Lee"],
        "book",
        2020,
        "MIT Press",
    )
    assert (body["tags"], body["read_status"], body["note"]) == (["책"], "reading", "메모")


def test_change_info_clears_openalex_link_when_doi_changes(client: TestClient) -> None:
    """DOI가 바뀌면 OpenAlex 연결을 비우고, 그대로면 둔다.

    @doc: knowledge/semantic/design/AddPaper.md#6-테스트
    """
    paper = client.post(
        "/api/papers", json={"title": "A", "doi": "10.1/a", "openalex_id": "W1"}
    ).json()
    same = client.put(f"/api/papers/{paper['id']}", json={"title": "A2", "doi": "10.1/A"}).json()
    assert same["openalex_id"] == "W1"
    changed = client.put(f"/api/papers/{paper['id']}", json={"title": "A2", "doi": "10.1/b"}).json()
    assert (changed["doi"], changed["openalex_id"]) == ("10.1/b", None)


def test_change_info_errors(client: TestClient) -> None:
    """없는 ID는 404, 다른 논문의 DOI는 409와 그 논문 ID, 빈 제목은 422다.

    @doc: knowledge/semantic/design/AddPaper.md#6-테스트
    """
    first = client.post("/api/papers", json={"title": "A", "doi": "10.1/a"}).json()
    second = client.post("/api/papers", json={"title": "B"}).json()
    assert client.put("/api/papers/999", json={"title": "X"}).status_code == 404
    duplicate = client.put(f"/api/papers/{second['id']}", json={"title": "B", "doi": "10.1/a"})
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]["paper_id"] == first["id"]
    assert client.put(f"/api/papers/{second['id']}", json={"title": " "}).status_code == 422


def _doi_web(request: httpx2.Request) -> httpx2.Response:
    # DOI 찾기의 가짜 OpenAlex. 10.1/found만 있고, 10.1/broken은 서버 오류다.
    path = request.url.path
    if path.endswith("/doi:10.1/found"):
        return httpx2.Response(200, json={**OPENALEX_BODY["results"][0], "doi": "https://doi.org/10.1/FOUND"})
    if path.endswith("/doi:10.1/broken"):
        return httpx2.Response(500)
    return httpx2.Response(404)


@pytest.fixture
def doi_client(tmp_path: Path) -> TestClient:
    """DOI 찾기용 가짜 OpenAlex를 쓰는 앱의 테스트 클라이언트.

    @doc: knowledge/semantic/design/AddPaper.md#6-테스트
    """
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=make_client(_doi_web),
    )
    return TestClient(app)


def test_lookup_doi_returns_openalex_info(doi_client: TestClient) -> None:
    """DOI의 정보를 검색 결과 모양으로 돌려주고, 서재에 있으면 그 항목 ID를 담는다.

    @doc: knowledge/semantic/design/AddPaper.md#6-테스트
    """
    response = doi_client.get("/api/lookup/doi", params={"doi": "https://doi.org/10.1/Found"})
    assert response.status_code == 200
    body = response.json()
    assert (body["title"], body["doi"], body["year"], body["library_paper_id"]) == (
        "Attention Is All You Need",
        "10.1/found",
        2017,
        None,
    )
    paper = doi_client.post("/api/papers", json={"title": "A", "doi": "10.1/found"}).json()
    again = doi_client.get("/api/lookup/doi", params={"doi": "10.1/found"}).json()
    assert again["library_paper_id"] == paper["id"]


def test_lookup_doi_errors(doi_client: TestClient) -> None:
    """DOI 형식이 아니면 422, OpenAlex에 없으면 404, OpenAlex가 실패하면 502다.

    @doc: knowledge/semantic/design/AddPaper.md#6-테스트
    """
    assert doi_client.get("/api/lookup/doi", params={"doi": "abc"}).status_code == 422
    assert doi_client.get("/api/lookup/doi", params={"doi": "10.1/none"}).status_code == 404
    assert doi_client.get("/api/lookup/doi", params={"doi": "10.1/broken"}).status_code == 502
