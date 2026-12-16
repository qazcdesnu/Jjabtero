"""test_citations 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/Citations.md#7-테스트
@doc: knowledge/semantic/design/LibraryStats.md#7-테스트
"""

import httpx2

A = "W100"


def work(work_id: str, cited_by: int = 0, refs: list[str] | None = None, published: str = "2018-01-01") -> dict:
    """OpenAlex 작업 응답 하나.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """
    return {
        "id": f"https://openalex.org/{work_id}",
        "doi": f"https://doi.org/10.1/{work_id.lower()}",
        "display_name": f"Paper {work_id}",
        "type": "article",
        "publication_year": int(published[:4]),
        "publication_date": published,
        "cited_by_count": cited_by,
        "authorships": [{"author": {"display_name": "Kim"}}],
        "primary_location": {"source": {"display_name": "Venue"}},
        "referenced_works": [f"https://openalex.org/{ref}" for ref in refs or []],
    }


class FakeOpenAlex:
    """참고문헌과 피인용을 고정해 답하는 가짜 OpenAlex. 받은 요청을 기록한다.

    @doc: knowledge/semantic/design/Citations.md#7-테스트
    """

    def __init__(self, citers: list[dict] | None = None, dois: dict[str, str] | None = None) -> None:
        self.base = {A: {"id": f"https://openalex.org/{A}", "publication_date": "2017-06-12", "referenced_works": ["https://openalex.org/W1", "https://openalex.org/W2"]}}
        self.citers = citers if citers is not None else [
            work("W10", 500, ["W1", "W2", "W50", A]),
            work("W11", 300, ["W1", "W50", "W60", A]),
            work("W12", 100, ["W60", A]),
        ]
        self.dois = dois or {"10.1/a": A}
        self.requests: list[httpx2.Request] = []
        self.budget_left: int | None = None
        self.refs: dict[str, list[str]] = {}

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        if request.url.host == "api.semanticscholar.org":
            return httpx2.Response(404, json={"error": "not found"})
        self.requests.append(request)
        if self.budget_left is not None:
            if self.budget_left <= 0:
                return httpx2.Response(429, json={})
            self.budget_left -= 1
        path = request.url.path
        params = request.url.params
        if path.startswith("/works/doi:"):
            work_id = self.dois.get(path.removeprefix("/works/doi:"))
            return httpx2.Response(200, json={"id": f"https://openalex.org/{work_id}"}) if work_id else httpx2.Response(404)
        if path.startswith("/works/W"):
            body = self.base.get(path.removeprefix("/works/"))
            return httpx2.Response(200, json=body) if body else httpx2.Response(404)
        flt = params["filter"]
        if flt.startswith("cites:"):
            per_page = int(params["per-page"])
            page = int(params["page"])
            chunk = self.citers[(page - 1) * per_page : page * per_page]
            return httpx2.Response(200, json={"meta": {"count": len(self.citers)}, "results": chunk})
        ids = flt.removeprefix("openalex_id:").split("|")
        return httpx2.Response(200, json={"meta": {"count": len(ids)}, "results": [work(i, refs=self.refs.get(i)) for i in ids]})


AI_TOPIC = {
    "id": "https://openalex.org/T10028",
    "display_name": "Topic Modeling",
    "score": 0.99,
    "subfield": {"id": "https://openalex.org/subfields/1702", "display_name": "Artificial Intelligence"},
    "field": {"id": "https://openalex.org/fields/17", "display_name": "Computer Science"},
    "domain": {"id": "https://openalex.org/domains/3", "display_name": "Physical Sciences"},
}
