"""test_semantic_scholar 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
"""

import httpx2


def ref(title: str, doi: str | None = None, arxiv: str | None = None) -> dict:
    """Semantic Scholar 참고문헌 항목 하나.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """
    ids = {key: value for key, value in (("DOI", doi), ("ArXiv", arxiv)) if value}
    return {"citedPaper": {"paperId": "x", "title": title, "externalIds": ids}}


class FakeS2:
    """DOI별 참고문헌과 제목 맞추기에 답하는 가짜 Semantic Scholar. 받은 요청을 기록한다.

    @doc: knowledge/semantic/design/Citations.md#9-semantic-scholar-참고문헌
    """

    def __init__(self, references: dict[str, list[dict]], titles: dict[str, str] | None = None) -> None:
        self.references = references
        self.titles = titles or {}
        self.paths: list[str] = []
        self.limited = False

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        path = request.url.path.removeprefix("/graph/v1/paper/")
        self.paths.append(path)
        if self.limited:
            return httpx2.Response(429, json={"message": "Too Many Requests"})
        if path == "search/match":
            query = request.url.params["query"]
            for paper_id, title in self.titles.items():
                if title.lower() == query.lower():
                    return httpx2.Response(200, json={"data": [{"paperId": paper_id, "title": title}]})
            return httpx2.Response(404, json={"error": "Title match not found"})
        key = path.removesuffix("/references")
        if key.lower() in {k.lower() for k in self.references}:
            data = next(v for k, v in self.references.items() if k.lower() == key.lower())
            return httpx2.Response(200, json={"data": data})
        return httpx2.Response(404, json={"error": "not found"})
