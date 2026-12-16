"""test_pdf_versions 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/PdfVersions.md#7-테스트
"""


ARXIV_RAW = """<?xml version="1.0" encoding="UTF-8"?>
<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><GetRecord><record><metadata>
<arXivRaw xmlns="http://arxiv.org/OAI/arXivRaw/">
  <id>2505.22954</id>
  <version version="v2"><date>Fri, 26 Sep 2025 16:36:03 GMT</date><size>2259kb</size></version>
  <version version="v1"><date>Thu, 29 May 2025 00:26:15 GMT</date><size>2230kb</size></version>
  <version version="v3"><date>Thu, 12 Mar 2026 23:47:40 GMT</date><size>2241kb</size></version>
</arXivRaw></metadata></record></GetRecord></OAI-PMH>"""


LOCATIONS = [
    {
        "source": {"display_name": "SuperIntelligence"},
        "version": "publishedVersion",
        "pdf_url": "https://s-rsa.com/download/15063.pdf",
        "landing_page_url": "https://doi.org/10.70777/si.v2i3.15063",
    },
    {"source": {"display_name": "NeurIPS"}, "version": "publishedVersion", "pdf_url": None},
    {
        "source": {"display_name": "arXiv (Cornell University)"},
        "version": "submittedVersion",
        "pdf_url": "https://arxiv.org/pdf/2505.22954",
        "landing_page_url": "http://arxiv.org/abs/2505.22954",
    },
    {"source": None, "version": None, "pdf_url": "https://s-rsa.com/download/15063.pdf"},
]
