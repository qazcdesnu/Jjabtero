"""참고문헌 항목 글로 논문 찾기를 검증한다.

@doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from common.references import BAHDANAU, DGM, LSTM, TITLES
from jjabtero.app import create_app

A = "W100"


GAN = "Ian Goodfellow et al. Generative adversarial nets. In NIPS, 2014."


def work(work_id: str) -> dict:
    """OpenAlex 작업 응답 하나.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    title, year, doi = TITLES[work_id]
    return {
        "id": f"https://openalex.org/{work_id}",
        "doi": f"https://doi.org/{doi}" if doi else None,
        "display_name": title,
        "type": "article",
        "publication_year": year,
        "publication_date": f"{year}-01-01",
        "cited_by_count": 10,
        "authorships": [],
        "primary_location": None,
    }


class FakeOpenAlex:
    """참고문헌, 검색, 공개 PDF 주소에 답하는 가짜 OpenAlex.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """

    def __init__(self) -> None:
        self.searches: list[str] = []
        self.oa = {"W1": "https://example.org/lstm.pdf"}

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        if request.url.host == "api.semanticscholar.org":
            return httpx2.Response(404, json={"error": "not found"})
        params = request.url.params
        path = request.url.path
        if path == f"/works/{A}":
            refs = [f"https://openalex.org/{w}" for w in ("W1", "W2", "W3")]
            return httpx2.Response(200, json={"id": f"https://openalex.org/{A}", "publication_date": "2017-06-12", "referenced_works": refs})
        if path.startswith("/works/W"):
            url = self.oa.get(path.removeprefix("/works/"))
            return httpx2.Response(200, json={"best_oa_location": {"pdf_url": url} if url else None, "open_access": {"oa_url": None}})
        if "search" in params:
            self.searches.append(params["search"])
            gan = {**work("W1"), "id": "https://openalex.org/W9", "display_name": "Generative Adversarial Nets", "publication_year": 2014}
            return httpx2.Response(200, json={"results": [gan]})
        flt = params.get("filter", "")
        if flt.startswith("cites:"):
            return httpx2.Response(200, json={"meta": {"count": 0}, "results": []})
        ids = flt.removeprefix("openalex_id:").split("|")
        return httpx2.Response(200, json={"meta": {"count": len(ids)}, "results": [work(i) for i in ids if i in TITLES]})


def make_client(tmp_path: Path, openalex: FakeOpenAlex) -> tuple[TestClient, object]:
    """가짜 OpenAlex를 쓰는 앱.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(openalex)),
    )
    return TestClient(app), app


def test_resolve_from_references_with_pdf_url_and_library_state(tmp_path: Path) -> None:
    """참고문헌에서 찾고 공개 PDF 주소를 주며, 서재에 담은 뒤에는 서재 논문 ID를 준다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    openalex = FakeOpenAlex()
    client, app = make_client(tmp_path, openalex)
    paper_id = client.post("/api/papers", json={"title": "Base", "openalex_id": A}).json()["id"]
    app.state.citations.run_once()

    body = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": LSTM}).json()
    assert (body["state"], body["source"], body["work"]["openalex_id"]) == ("found", "references", "W1")
    assert body["pdf_url"] == "https://example.org/lstm.pdf" and body["work"]["library_paper_id"] is None
    assert openalex.searches == []

    arxiv = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": BAHDANAU}).json()
    assert arxiv["pdf_url"] == "https://arxiv.org/pdf/1409.0473"

    added = client.post("/api/papers", json={"title": "Long Short-Term Memory", "openalex_id": "W1"}).json()["id"]
    again = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": LSTM}).json()
    assert again["work"]["library_paper_id"] == added and again["has_pdf"] is False


def test_resolve_falls_back_to_search_and_reports_misses(tmp_path: Path) -> None:
    """참고문헌에 없으면 OpenAlex를 검색하고, 그래도 맞지 않으면 찾지 못함이며, 같은 글은 다시 검색하지 않는다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    openalex = FakeOpenAlex()
    client, _ = make_client(tmp_path, openalex)
    paper_id = client.post("/api/papers", json={"title": "No OpenAlex"}).json()["id"]

    body = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": GAN}).json()
    assert (body["state"], body["source"], body["work"]["title"]) == ("found", "search", "Generative Adversarial Nets")
    assert openalex.searches == ["generative adversarial nets"]
    client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": GAN})
    assert len(openalex.searches) == 1

    # 낱말이 3개 이상인 조각만 제목 후보다. 이 글에서는 하나뿐이라 한 번만 검색한다.
    miss = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": "Someone. Unknown title here. 2020."}).json()
    assert miss == {"state": "not_found", "source": None, "work": None, "has_pdf": False, "pdf_url": None}
    assert openalex.searches[1:] == ["unknown title here"]
    assert client.post("/api/papers/99/references/resolve", json={"text": GAN}).status_code == 404
    assert client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": ""}).status_code == 422


class FakeWithIdentifier(FakeOpenAlex):
    """DOI 조회(`/works/doi:…`)에도 답하는 가짜 OpenAlex.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """

    def __init__(self) -> None:
        super().__init__()
        self.doi_lookups: list[str] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        path = request.url.path
        if path.startswith("/works/doi:"):
            self.doi_lookups.append(path.removeprefix("/works/doi:"))
            if path.endswith("2505.22954"):
                return httpx2.Response(200, json={**work("W1"), "id": "https://openalex.org/W77", "display_name": "Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents", "doi": "https://doi.org/10.9999/mirror"})
            return httpx2.Response(404, json={})
        return super().__call__(request)


def test_resolve_by_identifier_uses_arxiv_pdf(tmp_path: Path) -> None:
    """항목 글에 arXiv 주소가 있으면 검색 없이 그 번호로 찾고, 공개 PDF는 arXiv PDF다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    openalex = FakeWithIdentifier()
    client, _ = make_client(tmp_path, openalex)
    paper_id = client.post("/api/papers", json={"title": "Base"}).json()["id"]
    body = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": DGM}).json()
    assert (body["state"], body["source"], body["work"]["openalex_id"]) == ("found", "identifier", "W77")
    assert body["pdf_url"] == "https://arxiv.org/pdf/2505.22954"
    assert openalex.doi_lookups == ["10.48550/arxiv.2505.22954"] and openalex.searches == []


def test_resolve_identifier_in_own_references_needs_no_lookup(tmp_path: Path) -> None:
    """항목 글의 DOI가 이 논문의 참고문헌에 있으면 OpenAlex를 다시 부르지 않고 그것을 쓴다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    openalex = FakeWithIdentifier()
    client, app = make_client(tmp_path, openalex)
    paper_id = client.post("/api/papers", json={"title": "Base", "openalex_id": A}).json()["id"]
    app.state.citations.run_once()
    text = "D. Bahdanau et al. Some garbled title. arXiv:1409.0473, 2014."
    body = client.post(f"/api/papers/{paper_id}/references/resolve", json={"text": text}).json()
    assert (body["source"], body["work"]["openalex_id"]) == ("identifier", "W2")
    assert openalex.doi_lookups == []
