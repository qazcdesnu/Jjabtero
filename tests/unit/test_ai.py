"""AI 대화의 마스터 키, API 키 암호화 저장, 모델 고르기를 검증한다.

@doc: knowledge/semantic/design/AiChat.md#7-테스트
"""

import os
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

from jjabtero import cli
from jjabtero.ai import SECRET_FILE, ModelOut, default_model, is_chat_model, master_cipher


def test_master_key_prefers_env_then_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """환경 변수가 먼저고, 없으면 파일을 읽는다. 둘 다 없으면 만들라고 할 때만 만든다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    assert master_cipher(tmp_path) is None
    assert not (tmp_path / SECRET_FILE).exists()
    created = master_cipher(tmp_path, create=True)
    assert created is not None
    path = tmp_path / SECRET_FILE
    assert oct(os.stat(path).st_mode & 0o777) == "0o600"
    token = created.encrypt(b"x")
    assert master_cipher(tmp_path).decrypt(token) == b"x"  # type: ignore[union-attr]
    other = Fernet.generate_key().decode()
    monkeypatch.setenv("JJABTERO_SECRET_KEY", other)
    assert Fernet(other.encode()).decrypt(master_cipher(tmp_path).encrypt(b"y")) == b"y"  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("name", "chat"),
    [
        ("gemini-3.8-flash", True),
        ("gemini-4-hydrogen", True),
        ("gemini-3.5-flash-lite", True),
        ("gemini-3.1-pro-preview-customtools", True),
        ("gemini-3.8-flash-tts", False),
        ("gemini-3.8-flash-lite-tts", False),
        ("gemini-embedding-001", False),
        ("gemini-3.8-live-extended-thinking", False),
        ("gemini-2.5-flash-native-audio-preview-12-2025", False),
        ("gemini-3.5-transcribe", False),
        ("gemini-3.5-live-translate-preview", False),
        ("gemini-3.1-flash-image", False),
        ("gemini-robotics-er-2-preview", False),
        ("gemini-decision-1", False),
        ("text-embedding-004", False),
    ],
)
def test_is_chat_model(name: str, chat: bool) -> None:
    """대화에 쓰는 언어 모델만 고른다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    assert is_chat_model(name) is chat


def test_default_model_prefers_flash() -> None:
    """`gemini-2.5-flash`가 있으면 그것을, 없으면 첫 모델을 고른다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    flash = ModelOut(name="gemini-2.5-flash", label="", description="")
    pro = ModelOut(name="gemini-2.5-pro", label="", description="")
    assert default_model([pro, flash]) == "gemini-2.5-flash"
    assert default_model([pro]) == "gemini-2.5-pro"
    assert default_model([]) is None


def test_print_secret_key(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """`--print-secret-key`는 마스터 키를 출력하고, 없으면 오류로 끝난다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli.uvicorn, "run", lambda app, **kwargs: pytest.fail("서버를 띄우면 안 됩니다"))
    with pytest.raises(SystemExit):
        cli.main(["--print-secret-key"])
    data_dir = Path(os.environ["JJABTERO_DB"]).parent
    master_cipher(data_dir, create=True)
    cli.main(["--print-secret-key"])
    assert capsys.readouterr().out.strip() == (data_dir / SECRET_FILE).read_text().strip()
