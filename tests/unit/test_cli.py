"""실행 명령을 검증한다.

@doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
@doc: knowledge/semantic/design/Auth.md#7-테스트
@doc: knowledge/semantic/design/DriveSync.md#9-테스트
"""

from pathlib import Path
from typing import Any

import pytest

from jjabtero import cli
from jjabtero.db import default_db_path
from jjabtero.drive_sync import default_drive_paths
from jjabtero.google_auth import Token, TokenStore


@pytest.fixture
def uvicorn_calls(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[dict[str, Any]]:
    """실제 서버 대신 uvicorn.run 호출 인자를 모은다. 데이터베이스와 현재 디렉터리는 임시 경로를 쓴다.

    @doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
    """
    monkeypatch.setenv("JJABTERO_DB", str(tmp_path / "library.db"))
    # 개발자의 저장소 루트 .env를 읽지 않도록 임시 디렉터리에서 실행한다.
    monkeypatch.chdir(tmp_path)
    calls: list[dict[str, Any]] = []
    monkeypatch.setattr(cli.uvicorn, "run", lambda app, **kwargs: calls.append(kwargs))
    return calls


def test_main_uses_local_defaults(uvicorn_calls: list[dict[str, Any]]) -> None:
    """옵션이 없으면 127.0.0.1:8000으로 띄운다.

    @doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
    """
    cli.main([])
    assert uvicorn_calls == [
        {"host": "127.0.0.1", "port": 8000, "proxy_headers": True, "forwarded_allow_ips": "127.0.0.1"}
    ]


def test_main_uses_given_host_and_port(
    uvicorn_calls: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """로그인을 켜면 지정한 외부 호스트와 포트로 띄우고, 믿을 프록시 주소를 환경 변수에서 받는다.

    @doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
    @doc: knowledge/semantic/design/Auth.md#7-테스트
    """
    monkeypatch.setenv("JJABTERO_ALLOWED_EMAIL", "me@example.com")
    monkeypatch.setenv("JJABTERO_SESSION_SECRET", "s" * 40)
    monkeypatch.setenv("JJABTERO_FORWARDED_ALLOW_IPS", "*")
    cli.main(["--host", "0.0.0.0", "--port", "9000"])
    assert uvicorn_calls == [
        {"host": "0.0.0.0", "port": 9000, "proxy_headers": True, "forwarded_allow_ips": "*"}
    ]


def test_main_rejects_invalid_port(uvicorn_calls: list[dict[str, Any]]) -> None:
    """포트가 숫자가 아니면 오류로 끝나고 서버를 띄우지 않는다.

    @doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
    """
    with pytest.raises(SystemExit):
        cli.main(["--port", "abc"])
    assert uvicorn_calls == []


def test_main_refuses_external_host_without_login(uvicorn_calls: list[dict[str, Any]]) -> None:
    """로그인이 꺼진 채 외부 주소로 띄우려 하면 오류로 끝난다.

    @doc: knowledge/semantic/design/Auth.md#7-테스트
    """
    with pytest.raises(SystemExit):
        cli.main(["--host", "0.0.0.0"])
    assert uvicorn_calls == []


def test_main_refuses_short_session_secret(
    uvicorn_calls: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """로그인을 켰는데 서명 키가 짧으면 오류로 끝난다.

    @doc: knowledge/semantic/design/Auth.md#7-테스트
    """
    monkeypatch.setenv("JJABTERO_ALLOWED_EMAIL", "me@example.com")
    monkeypatch.setenv("JJABTERO_SESSION_SECRET", "short")
    with pytest.raises(SystemExit):
        cli.main([])
    assert uvicorn_calls == []


def test_print_drive_token_outputs_refresh_token(
    uvicorn_calls: list[dict[str, Any]], capsys: pytest.CaptureFixture[str]
) -> None:
    """로컬 토큰 파일의 갱신 토큰을 출력하고 서버는 띄우지 않는다.

    @doc: knowledge/semantic/design/DriveSync.md#9-테스트
    """
    TokenStore(default_drive_paths(default_db_path()).token).save(Token("a", "r-local", 1))
    cli.main(["--print-drive-token"])
    assert capsys.readouterr().out.strip() == "r-local"
    assert uvicorn_calls == []


def test_print_drive_token_without_connection_fails(uvicorn_calls: list[dict[str, Any]]) -> None:
    """드라이브에 연결되어 있지 않으면 오류로 끝난다.

    @doc: knowledge/semantic/design/DriveSync.md#9-테스트
    """
    with pytest.raises(SystemExit):
        cli.main(["--print-drive-token"])



def test_main_reads_env_file_without_overriding(
    uvicorn_calls: list[dict[str, Any]], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """현재 디렉터리의 `.env`를 읽되, 이미 있는 환경 변수는 덮어쓰지 않는다.

    @doc: knowledge/semantic/design/AppSkeleton.md#4-테스트
    """
    (tmp_path / ".env").write_text("OPENALEX_API_KEY=from-file\nJJABTERO_FORWARDED_ALLOW_IPS=from-file\n")
    monkeypatch.delenv("OPENALEX_API_KEY", raising=False)
    monkeypatch.setenv("JJABTERO_FORWARDED_ALLOW_IPS", "from-shell")
    cli.main([])
    assert cli.os.environ["OPENALEX_API_KEY"] == "from-file"
    assert uvicorn_calls[0]["forwarded_allow_ips"] == "from-shell"
