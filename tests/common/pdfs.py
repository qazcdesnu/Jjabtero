"""test_pdfs 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/Reader.md#8-테스트
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from common.fakes import FakeDrive, write_client_secret
from jjabtero.app import create_app
from jjabtero.drive_sync import DrivePaths
from jjabtero.google_auth import Token, TokenStore

PDF = b"%PDF-1.7\n" + b"x" * 100


class FakeWeb:
    """OpenAlex와 PDF 주소에 답하는 가짜 웹.

    @doc: knowledge/semantic/design/Reader.md#8-테스트
    """

    def __init__(self, oa_url: str | None = "https://example.org/a.pdf", body: bytes = PDF) -> None:
        self.oa_url = oa_url
        self.body = body
        self.urls: list[str] = []

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.urls.append(str(request.url))
        if request.url.host == "api.openalex.org":
            location = {"pdf_url": self.oa_url} if self.oa_url else None
            return httpx2.Response(200, json={"best_oa_location": location, "open_access": {"oa_url": None}})
        if request.url.path == "/redirect.pdf":
            return httpx2.Response(302, headers={"location": "https://example.org/a.pdf"})
        return httpx2.Response(200, content=self.body)


def make_app(tmp_path: Path, web: FakeWeb, drive: FakeDrive | None = None, connected: bool = True):
    """가짜 웹과 가짜 드라이브를 쓰는 앱. 드라이브는 연결된 상태로 둔다.

    @doc: knowledge/semantic/design/Reader.md#8-테스트
    """
    paths = DrivePaths(tmp_path / "client.json", tmp_path / "token.json", tmp_path / "state.json", tmp_path / "backups")
    if connected:
        write_client_secret(paths.client_secret)
        TokenStore(paths.token).save(Token("a", "r", 10**12))
    shared = drive or FakeDrive()
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "data" / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(web)),
        drive_paths=paths,
        drive_files=lambda http, token: shared,
    )
    app.state.drive.schedule_push = lambda: None
    return app, shared


def add_paper(client: TestClient, **fields) -> int:
    """서재에 논문을 넣고 ID를 돌려준다.

    @doc: knowledge/semantic/design/Reader.md#8-테스트
    """
    return client.post("/api/papers", json={"title": "T", **fields}).json()["id"]
