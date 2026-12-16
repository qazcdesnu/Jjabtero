"""test_auth 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/Auth.md#7-테스트
"""

import pytest

from jjabtero.auth import AuthSettings

SECRET = "x" * 40


@pytest.fixture
def enabled() -> AuthSettings:
    """로그인을 켠 설정.

    @doc: knowledge/semantic/design/Auth.md#7-테스트
    """
    return AuthSettings(allowed_email="me@example.com", session_secret=SECRET)
