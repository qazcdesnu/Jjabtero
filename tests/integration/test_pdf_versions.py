"""논문 PDF의 판: 판 찾기, 받아 둔 판, 고르기, 판마다의 위치와 주석을 검증한다.

@doc: knowledge/semantic/design/PdfVersions.md#7-테스트
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from common.pdf_versions import ARXIV_RAW, LOCATIONS
from common.pdfs import FakeWeb, add_paper, make_app


class VersionsWeb(FakeWeb):
    """OpenAlex 위치와 arXiv 메타데이터에 답하는 가짜 웹. PDF 주소마다 다른 내용을 준다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """

    def __init__(self, locations: list[dict] | None = None, arxiv: str = ARXIV_RAW, arxiv_status: int = 200) -> None:
        super().__init__()
        self.locations = LOCATIONS if locations is None else locations
        self.arxiv = arxiv
        self.arxiv_status = arxiv_status

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.urls.append(str(request.url))
        if request.url.host == "api.openalex.org":
            return httpx2.Response(200, json={"locations": self.locations})
        if request.url.host == "export.arxiv.org":
            return httpx2.Response(self.arxiv_status, text=self.arxiv)
        return httpx2.Response(200, content=b"%PDF-1.7 " + str(request.url).encode())


def test_available_versions_from_openalex_and_arxiv(tmp_path: Path) -> None:
    """받을 수 있는 판은 OpenAlex 위치 다음에 arXiv 판을 최신부터 두고, 받아 둔 판은 표시한다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    app, _ = make_app(tmp_path, VersionsWeb())
    client = TestClient(app)
    paper_id = add_paper(client, openalex_id="W1")
    found = client.get(f"/api/papers/{paper_id}/pdf/versions/available").json()
    assert [(item["key"], item["date"], item["latest"]) for item in found] == [
        ("url:https://s-rsa.com/download/15063.pdf", None, False),
        ("arxiv:v3", "2026-03-12", True),
        ("arxiv:v2", "2025-09-26", False),
        ("arxiv:v1", "2025-05-29", False),
    ]
    assert found[1]["url"] == "https://arxiv.org/pdf/2505.22954v3"
    assert client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "arxiv:v1"}).status_code == 200
    again = client.get(f"/api/papers/{paper_id}/pdf/versions/available").json()
    assert [item["saved_sha256"] is not None for item in again] == [False, False, False, True]


def test_available_versions_without_openalex_uses_arxiv_doi_and_reports_failure(tmp_path: Path) -> None:
    """OpenAlex에 연결되지 않은 arXiv 논문은 DOI로 arXiv 판을 찾고, 찾기에 실패하면 502다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    web = VersionsWeb()
    app, _ = make_app(tmp_path, web)
    client = TestClient(app)
    paper_id = add_paper(client, doi="10.48550/arxiv.2505.22954")
    found = client.get(f"/api/papers/{paper_id}/pdf/versions/available").json()
    assert [item["key"] for item in found] == ["arxiv:v3", "arxiv:v2", "arxiv:v1"]
    assert not any("openalex" in url for url in web.urls)
    web.arxiv_status = 503
    assert client.get(f"/api/papers/{paper_id}/pdf/versions/available").status_code == 502


def test_fetch_versions_keeps_each_and_select_switches(tmp_path: Path) -> None:
    """판을 받을 때마다 판이 늘고 지금 판이 되며, 같은 내용은 늘지 않고, 받아 둔 판을 골라 바꾼다. 모르는 판은 404다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    app, _ = make_app(tmp_path, VersionsWeb())
    client = TestClient(app)
    paper_id = add_paper(client, openalex_id="W1")
    assert client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "arxiv:v9"}).status_code == 404
    first = client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "arxiv:v1"}).json()
    second = client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "url:https://s-rsa.com/download/15063.pdf"}).json()
    client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "arxiv:v1"})
    saved = client.get(f"/api/papers/{paper_id}/pdf/versions").json()
    assert [(item["sha256"], item["label"], item["selected"]) for item in saved] == [
        (first["sha256"], "arXiv v1", True),
        (second["sha256"], "s-rsa.com", False),
    ]
    selected = client.put(f"/api/papers/{paper_id}/pdf/selected", json={"sha256": second["sha256"]}).json()
    assert [item["selected"] for item in selected] == [True, False]
    assert selected[0]["sha256"] == second["sha256"]
    assert client.get(f"/api/papers/{paper_id}/pdf").content.endswith(b"15063.pdf")
    assert client.get(f"/api/papers/{paper_id}/pdf", params={"version": first["sha256"]}).content.endswith(b"v1")
    paper = client.get("/api/papers").json()[0]
    assert (paper["has_pdf"], paper["pdf_source"]) == (True, "openalex")
    assert client.put(f"/api/papers/{paper_id}/pdf/selected", json={"sha256": "0" * 64}).status_code == 404
    assert client.get(f"/api/papers/{paper_id}/pdf", params={"version": "0" * 64}).status_code == 404


def test_positions_and_annotations_are_per_version(tmp_path: Path) -> None:
    """읽던 위치와 주석은 판마다 따로이고, 판을 주지 않으면 지금 판이다. 마지막으로 읽은 시각은 판 가운데 가장 늦은 것이다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    app, _ = make_app(tmp_path, VersionsWeb())
    client = TestClient(app)
    paper_id = add_paper(client, openalex_id="W1")
    note = {"kind": "note", "page": 1, "rects": [{"x": 0.1, "y": 0.1, "w": 0.2, "h": 0.2}], "note": "v1"}
    assert client.post(f"/api/papers/{paper_id}/annotations", json=note).status_code == 404
    assert client.get(f"/api/papers/{paper_id}/annotations").json() == []
    old = client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "arxiv:v1"}).json()["sha256"]
    client.put(f"/api/papers/{paper_id}/position", json={"page": 5, "offset": 0, "zoom": 1})
    client.post(f"/api/papers/{paper_id}/annotations", json=note)
    new = client.post(f"/api/papers/{paper_id}/pdf/fetch", json={"version": "arxiv:v3"}).json()["sha256"]
    assert client.get(f"/api/papers/{paper_id}/position").status_code == 204
    assert client.get(f"/api/papers/{paper_id}/annotations").json() == []
    saved = client.put(f"/api/papers/{paper_id}/position", json={"page": 2, "offset": 0, "zoom": 1}).json()
    client.post(f"/api/papers/{paper_id}/annotations", params={"version": old}, json={**note, "note": "v1 again"})
    assert client.get(f"/api/papers/{paper_id}/position", params={"version": old}).json()["page"] == 5
    assert client.get(f"/api/papers/{paper_id}/position", params={"version": new}).json()["page"] == 2
    notes = client.get(f"/api/papers/{paper_id}/annotations", params={"version": old}).json()
    assert [item["note"] for item in notes] == ["v1", "v1 again"]
    assert client.get(f"/api/papers/{paper_id}/position", params={"version": "0" * 64}).status_code == 404
    assert client.get(f"/api/papers/{paper_id}/annotations", params={"version": "0" * 64}).status_code == 404
    assert client.put(f"/api/papers/{paper_id}/position", params={"version": "x"}, json=saved).status_code == 422
    listed = client.get("/api/papers").json()[0]["last_read_at"]
    assert listed.startswith(saved["updated_at"][:19])
