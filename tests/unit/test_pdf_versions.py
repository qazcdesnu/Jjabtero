"""논문 PDF의 판: 판 찾기, 받아 둔 판, 고르기, 판마다의 위치와 주석을 검증한다.

@doc: knowledge/semantic/design/PdfVersions.md#7-테스트
"""

from common.pdf_versions import ARXIV_RAW, LOCATIONS
from jjabtero.models import PaperPdf
from jjabtero.pdf_versions import arxiv_id, location_versions, parse_arxiv_versions, saved_label


def test_parse_arxiv_versions_orders_versions_with_dates() -> None:
    """arXiv 메타데이터의 판을 번호 순으로 날짜와 함께 읽고, 깨진 응답은 빈 목록이다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    assert parse_arxiv_versions(ARXIV_RAW) == [("v1", "2025-05-29"), ("v2", "2025-09-26"), ("v3", "2026-03-12")]
    assert parse_arxiv_versions("<OAI-PMH><error code='idDoesNotExist'/></OAI-PMH>") == []
    assert parse_arxiv_versions("not xml") == []


def test_arxiv_id_reads_numbers_and_versions() -> None:
    """arXiv 소개·PDF 주소에서 번호와 판을 읽고, 다른 주소는 `None`이다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    assert arxiv_id("https://arxiv.org/pdf/2505.22954v2") == ("2505.22954", "v2")
    assert arxiv_id("http://arxiv.org/abs/2505.22954") == ("2505.22954", None)
    assert arxiv_id("https://arxiv.org/abs/cs/0309048") == ("cs/0309048", None)
    assert arxiv_id("https://example.org/2505.22954.pdf") is None


def test_location_versions_skip_missing_pdf_arxiv_and_repeats() -> None:
    """공개 PDF가 없는 위치, arXiv 위치, 같은 주소는 빼고 출처와 판 종류로 이름을 붙인다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """
    found = location_versions(LOCATIONS)
    assert [(item.key, item.label) for item in found] == [
        ("url:https://s-rsa.com/download/15063.pdf", "SuperIntelligence · 출판판")
    ]


def test_saved_label_by_source() -> None:
    """받아 둔 판의 이름은 arXiv 판, 올린 파일, 비슷한 공개판, 호스트 이름 순으로 정한다.

    @doc: knowledge/semantic/design/PdfVersions.md#7-테스트
    """

    def pdf(source: str, url: str | None) -> PaperPdf:
        return PaperPdf(sha256="a", size=1, source=source, source_url=url)

    assert saved_label(pdf("arxiv", "https://arxiv.org/pdf/2505.22954v1")) == "arXiv v1"
    assert saved_label(pdf("arxiv", "https://arxiv.org/pdf/2505.22954")) == "arXiv"
    assert saved_label(pdf("upload", None)) == "올린 PDF"
    assert saved_label(pdf("alternate", "https://x.org/a.pdf")) == "비슷한 공개판"
    assert saved_label(pdf("openalex", "https://s-rsa.com/a.pdf")) == "s-rsa.com"
