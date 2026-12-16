"""본인 전용 로그인을 검증한다.

@doc: knowledge/semantic/design/Auth.md#7-테스트
"""

import pytest

from common.auth import SECRET
from jjabtero.auth import auth_settings_from_env


def test_settings_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """환경 변수에서 읽고, 허용 이메일이 없으면 꺼진다.

    @doc: knowledge/semantic/design/Auth.md#7-테스트
    """
    assert auth_settings_from_env().enabled is False
    monkeypatch.setenv("JJABTERO_ALLOWED_EMAIL", " me@example.com ")
    monkeypatch.setenv("JJABTERO_SESSION_SECRET", SECRET)
    monkeypatch.setenv("JJABTERO_SECURE_COOKIE", "1")
    settings = auth_settings_from_env()
    assert (settings.enabled, settings.allowed_email, settings.secure_cookie) == (True, "me@example.com", True)
