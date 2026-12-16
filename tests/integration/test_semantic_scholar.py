"""Semantic Scholar 참고문헌으로 서재 논문 사이 인용을 확인하는 일을 검증한다.

@doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
"""

from pathlib import Path

import httpx2
from fastapi.testclient import TestClient

from common.citations import FakeOpenAlex
from common.semantic_scholar import FakeS2, ref
from jjabtero.app import create_app


class FakeBoth(FakeOpenAlex):
    """OpenAlex와 Semantic Scholar 둘 다 답하는 가짜.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """

    def __init__(self, s2: FakeS2) -> None:
        super().__init__()
        self.s2 = s2

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        if request.url.host == "api.semanticscholar.org":
            return self.s2(request)
        return super().__call__(request)


def test_graph_uses_semantic_scholar_cites_and_status(tmp_path: Path) -> None:
    """OpenAlex 참고문헌에 없는 서재 논문 사이 인용을 Semantic Scholar로 찾아 그래프에 긋고, 상태에 확인한 수를 보인다.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    s2 = FakeS2({"DOI:10.1/a": [ref("Gated Recurrent Units Explained Here", arxiv="1412.3555v1")]})
    app = create_app(
        frontend_dist=tmp_path / "missing",
        db_path=tmp_path / "library.db",
        http_client=httpx2.Client(transport=httpx2.MockTransport(FakeBoth(s2))),
    )
    client = TestClient(app)
    base = client.post("/api/papers", json={"title": "Base", "doi": "10.1/a"}).json()["id"]
    gru = client.post("/api/papers", json={"title": "GRU", "doi": "10.48550/arXiv.1412.3555"}).json()["id"]
    app.state.citations.run_once()

    edges = client.get("/api/citations/graph").json()["edges"]
    assert {"source": f"p{base}", "target": f"p{gru}", "kind": "cites", "shared_refs": 0, "cocited": 0} in edges
    status = client.get("/api/citations/status").json()
    assert status["s2_checked"] == 1
    assert any(path.startswith("DOI:10.1/a") for path in s2.paths)
