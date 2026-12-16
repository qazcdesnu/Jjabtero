"""모든 테스트를 실제 사용자 데이터에서 떼어 놓는다.

@doc: knowledge/semantic/design/DriveSync.md#9-테스트
"""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def isolated_user_data(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """사용자 데이터 폴더와 데이터베이스, 클라이언트 경로를 임시 폴더로 바꾼다.

    @doc: knowledge/semantic/design/DriveSync.md#9-테스트
    """
    monkeypatch.setenv("JJABTERO_DATA_DIR", str(tmp_path / "user-data"))
    monkeypatch.setenv("JJABTERO_DB", str(tmp_path / "user-data" / "library.db"))
    monkeypatch.delenv("JJABTERO_GOOGLE_CLIENT_SECRET", raising=False)
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    monkeypatch.delenv("SEMANTIC_SCHOLAR_API_KEY", raising=False)
    # 테스트 앱마다 드라이브 확인 스레드를 띄우지 않는다. 확인은 테스트가 직접 부른다.
    monkeypatch.setenv("JJABTERO_DRIVE_WATCH_SECONDS", "0")
    # Semantic Scholar 요청 사이 기다림을 없앤다. 테스트는 가짜 응답을 쓴다.
    monkeypatch.setattr("jjabtero.semantic_scholar.S2_REQUEST_GAP_SECONDS", 0)
    for name in (
        "JJABTERO_ALLOWED_EMAIL",
        "JJABTERO_SESSION_SECRET",
        "JJABTERO_SECURE_COOKIE",
        "JJABTERO_GOOGLE_REFRESH_TOKEN",
        "JJABTERO_INITIAL_SYNC",
        "JJABTERO_FORWARDED_ALLOW_IPS",
        "JJABTERO_SECRET_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
