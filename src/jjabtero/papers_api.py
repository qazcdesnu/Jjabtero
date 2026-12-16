"""논문 검색, 추가, 목록, 삭제 API.

@doc: knowledge/semantic/design/PaperSearch.md#3-api
@doc: knowledge/semantic/design/LibraryView.md#1-api
@doc: knowledge/semantic/design/ReadingStatus.md#2-저장-함수와-api
"""

from collections.abc import Iterator
from datetime import datetime
from typing import Annotated

import httpx2
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from jjabtero.citations import Topic
from jjabtero.library import (
    DuplicateDoiError,
    PaperData,
    PaperInfo,
    PaperNotFoundError,
    ReadingUpdate,
    add_paper,
    delete_paper,
    list_papers,
    normalize_doi,
    update_info,
    update_reading,
)
from jjabtero.models import Paper
from jjabtero.search import (
    SOURCES,
    SearchMode,
    SearchResponse,
    SearchResult,
    lookup_doi,
    search_papers,
)

router = APIRouter(prefix="/api")


def _session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session


def _http_client(request: Request) -> httpx2.Client:
    return request.app.state.http_client


class PaperOut(BaseModel):
    """논문 응답.

    @doc: knowledge/semantic/design/PaperSearch.md#3-api
    """

    id: int
    title: str
    authors: list[str]
    item_type: str
    year: int | None
    venue: str | None
    doi: str | None
    url: str | None
    tags: list[str]
    read_status: str
    note: str | None
    read_at: datetime | None = None
    openalex_id: str | None
    has_pdf: bool
    pdf_source: str | None = None
    pdf_source_url: str | None = None
    created_at: datetime
    updated_at: datetime
    last_read_at: datetime
    # OpenAlex 대표 주제의 학문과 세부 학문 이름. 모르면 비어 있다.
    field: str | None = None
    subfield: str | None = None

    @classmethod
    def from_paper(cls, paper: Paper, topic: Topic | None = None) -> "PaperOut":
        """모델 객체를 응답으로 바꾼다. 학문은 인용 캐시에서 찾은 `topic`에서 온다.

        @doc: knowledge/semantic/design/PaperSearch.md#3-api
        @doc: knowledge/semantic/design/LibraryStats.md#32-openalex-학문세부-학문
        """
        topic = topic or Topic()
        return cls(
            id=paper.id,
            title=paper.title,
            authors=paper.author_names,
            item_type=paper.item_type,
            year=paper.year,
            venue=paper.venue,
            doi=paper.doi,
            url=paper.url,
            tags=paper.tag_names,
            read_status=paper.read_status,
            read_at=paper.finished_at,
            note=paper.note,
            openalex_id=paper.openalex_id,
            has_pdf=paper.pdf is not None,
            pdf_source=paper.pdf.source if paper.pdf is not None else None,
            pdf_source_url=paper.pdf.source_url if paper.pdf is not None else None,
            created_at=paper.created_at,
            updated_at=paper.updated_at,
            last_read_at=paper.last_read_at,
            field=topic.field,
            subfield=topic.subfield,
        )


def papers_out(request: Request, papers: list[Paper]) -> list[PaperOut]:
    """논문들을 인용 캐시의 학문과 함께 응답으로 바꾼다. 학문은 한 번에 찾는다.

    @doc: knowledge/semantic/design/LibraryStats.md#32-openalex-학문세부-학문
    """
    topics = request.app.state.citations.topics({paper.openalex_id for paper in papers if paper.openalex_id})
    return [PaperOut.from_paper(paper, topics.get(paper.openalex_id or "")) for paper in papers]


def paper_out(request: Request, paper: Paper) -> PaperOut:
    """논문 하나를 인용 캐시의 학문과 함께 응답으로 바꾼다.

    @doc: knowledge/semantic/design/LibraryStats.md#32-openalex-학문세부-학문
    """
    return papers_out(request, [paper])[0]


@router.get("/search")
def search(
    q: Annotated[str, Query()],
    session: Annotated[Session, Depends(_session)],
    client: Annotated[httpx2.Client, Depends(_http_client)],
    sources: Annotated[list[str] | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=25)] = 10,
    mode: Annotated[SearchMode, Query()] = "all",
) -> SearchResponse:
    """`GET /api/search`를 처리한다.

    @doc: knowledge/semantic/design/PaperSearch.md#3-api
    """
    query = q.strip()
    if not query:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "검색어가 비어 있습니다")
    chosen = sources or list(SOURCES)
    unknown = [name for name in chosen if name not in SOURCES]
    if unknown:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"알 수 없는 검색원입니다: {', '.join(unknown)}"
        )
    response = search_papers(client, query, chosen, limit, mode)
    dois = {result.doi for result in response.results if result.doi}
    rows = session.execute(select(Paper.doi, Paper.id).where(Paper.doi.in_(dois)))
    owners = {doi: paper_id for doi, paper_id in rows}
    for result in response.results:
        result.library_paper_id = owners.get(result.doi)
    return response


@router.get("/lookup/doi")
def lookup_by_doi(
    doi: str,
    session: Annotated[Session, Depends(_session)],
    client: Annotated[httpx2.Client, Depends(_http_client)],
) -> SearchResult:
    """`GET /api/lookup/doi`를 처리한다. OpenAlex에서 DOI 하나의 정보를 찾는다.

    @doc: knowledge/semantic/design/AddPaper.md#4-api
    """
    try:
        normalized = normalize_doi(doi)
    except ValueError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from error
    try:
        result = lookup_doi(client, normalized)
    except httpx2.HTTPError as error:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, f"OpenAlex에서 찾지 못했습니다: {error}") from error
    if result is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "OpenAlex에 없는 DOI입니다.")
    result.library_paper_id = session.scalar(select(Paper.id).where(Paper.doi == (result.doi or normalized)))
    return result


@router.post("/papers", status_code=status.HTTP_201_CREATED)
def create_paper(
    data: PaperData, request: Request, session: Annotated[Session, Depends(_session)]
) -> PaperOut:
    """`POST /api/papers`를 처리한다.

    @doc: knowledge/semantic/design/PaperSearch.md#3-api
    """
    try:
        paper = add_paper(session, data)
    except DuplicateDoiError as error:
        raise HTTPException(
            status.HTTP_409_CONFLICT, {"message": str(error), "paper_id": error.paper_id}
        ) from error
    request.app.state.drive.schedule_push()
    request.app.state.citations.wake()
    return paper_out(request, paper)


@router.get("/papers")
def read_papers(request: Request, session: Annotated[Session, Depends(_session)]) -> list[PaperOut]:
    """`GET /api/papers`를 처리한다.

    @doc: knowledge/semantic/design/LibraryView.md#1-api
    """
    return papers_out(request, list_papers(session))


@router.delete("/papers/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_paper(
    paper_id: int, request: Request, session: Annotated[Session, Depends(_session)]
) -> Response:
    """`DELETE /api/papers/{paper_id}`를 처리한다.

    @doc: knowledge/semantic/design/LibraryView.md#1-api
    """
    try:
        delete_paper(session, paper_id)
    except PaperNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
    request.app.state.drive.schedule_push()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/papers/{paper_id}")
def change_info(
    paper_id: int,
    info: PaperInfo,
    request: Request,
    session: Annotated[Session, Depends(_session)],
) -> PaperOut:
    """`PUT /api/papers/{paper_id}`를 처리한다. 서지 정보만 바꾼다.

    @doc: knowledge/semantic/design/AddPaper.md#4-api
    """
    try:
        paper = update_info(session, paper_id, info)
    except PaperNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
    except DuplicateDoiError as error:
        raise HTTPException(
            status.HTTP_409_CONFLICT, {"message": str(error), "paper_id": error.paper_id}
        ) from error
    request.app.state.drive.schedule_push()
    request.app.state.citations.wake()
    return paper_out(request, paper)


@router.patch("/papers/{paper_id}")
def change_reading(
    paper_id: int,
    update: ReadingUpdate,
    request: Request,
    session: Annotated[Session, Depends(_session)],
) -> PaperOut:
    """`PATCH /api/papers/{paper_id}`를 처리한다.

    @doc: knowledge/semantic/design/ReadingStatus.md#2-저장-함수와-api
    """
    try:
        paper = update_reading(session, paper_id, update)
    except PaperNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(error)) from error
    request.app.state.drive.schedule_push()
    return paper_out(request, paper)

