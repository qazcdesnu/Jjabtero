"""사용자 설정의 저장과 API를 검증한다.

@doc: knowledge/semantic/design/Settings.md#5-테스트
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from jjabtero.app import create_app


@pytest.fixture
def client(tmp_path: Path) -> tuple[TestClient, list[str]]:
    """임시 데이터베이스를 쓰는 앱의 테스트 클라이언트와 드라이브 올리기 예약 기록.

    @doc: knowledge/semantic/design/Settings.md#5-테스트
    """
    app = create_app(frontend_dist=tmp_path / "missing", db_path=tmp_path / "library.db")
    pushes: list[str] = []
    app.state.drive.schedule_push = lambda: pushes.append("push")
    return TestClient(app), pushes


def test_api_lists_settings_with_metadata(client: tuple[TestClient, list[str]]) -> None:
    """`GET /api/settings`는 항목마다 이름, 설명, 값, 기본값, 범위를 돌려준다.

    @doc: knowledge/semantic/design/Settings.md#5-테스트
    """
    test_client, _ = client
    response = test_client.get("/api/settings")
    assert response.status_code == 200
    [item] = response.json()
    assert item["key"] == "citing_limit"
    assert (item["value"], item["default"], item["minimum"], item["maximum"]) == (10, 10, 1, 1000)
    assert item["label"] and item["description"]


def test_api_update_saves_and_schedules_push(client: tuple[TestClient, list[str]]) -> None:
    """`PUT /api/settings`는 저장하고 바뀐 목록을 돌려주며 드라이브 올리기를 예약한다.

    @doc: knowledge/semantic/design/Settings.md#5-테스트
    """
    test_client, pushes = client
    response = test_client.put("/api/settings", json={"citing_limit": 25})
    assert response.status_code == 200
    assert response.json()[0]["value"] == 25
    assert test_client.get("/api/settings").json()[0]["value"] == 25
    assert pushes == ["push"]


def test_api_rejects_invalid_with_422(client: tuple[TestClient, list[str]]) -> None:
    """잘못된 값은 422와 이유로 거절하고 드라이브 올리기를 예약하지 않는다.

    @doc: knowledge/semantic/design/Settings.md#5-테스트
    """
    test_client, pushes = client
    response = test_client.put("/api/settings", json={"citing_limit": 0})
    assert response.status_code == 422
    assert "1~1000" in response.json()["detail"]
    assert pushes == []
