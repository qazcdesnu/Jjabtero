"""참고문헌 항목 글로 논문 찾기를 검증한다.

@doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
"""

from common.references import BAHDANAU, DGM, LSTM, TITLES
from jjabtero.references import match_reference, normalize, title_candidates


def test_normalize_drops_accents_and_symbols() -> None:
    """악센트를 떼고 글자·숫자가 아닌 것을 빈칸으로 바꾼다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    assert normalize("Jürgen  Schmidhuber: Long short-term memory (1997).") == "jurgen schmidhuber long short term memory 1997"


def test_title_candidates_put_title_first() -> None:
    """번호 표시를 떼고 이름 머리글자에서 끊지 않으며, 저자와 게재처 조각보다 제목 조각을 앞에 둔다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    assert title_candidates(f"[12] {LSTM}")[0] == "Long short-term memory"
    assert title_candidates("D. P. Kingma and J. Ba. Adam: A method for stochastic optimization. In ICLR, 2015.")[:2] == [
        "Adam: A method for stochastic optimization",
        "D. P. Kingma and J. Ba",
    ]
    vaswani = "Ashish Vaswani, Noam Shazeer, et al. Attention is all you need. In Advances in NeurIPS, pages 5998–6008, 2017."
    assert title_candidates(vaswani)[0] == "Attention is all you need"
    apa = "Zhang, Y., Li, X., & Wang, Z. (2025b). Scaling laws for retrieval augmented generation. In Proceedings of ICML 2025."
    assert title_candidates(apa)[0] == "Scaling laws for retrieval augmented generation"


def test_match_reference_rules() -> None:
    """제목이 그대로 있거나 낱말이 85% 이상 있으면 맞고, 짧은 제목은 맞추지 않으며, 연도가 맞는 후보를 고른다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    candidates = [{"id": key, "title": title, "year": year} for key, (title, year, _) in TITLES.items()]
    found, score = match_reference(LSTM, candidates)
    assert (found["id"], score) == ("W1", 1.05)
    assert match_reference(BAHDANAU, candidates)[0]["id"] == "W2"
    assert match_reference("D. Kingma and J. Ba. Adam: a method for stochastic optimization. 2014", candidates) is None
    near = "Hochreiter. Long short-term memories. 1997"
    assert match_reference(near, candidates) is None
    twins = [{"id": "old", "title": "Deep Residual Learning", "year": 2015}, {"id": "new", "title": "Deep Residual Learning", "year": 2016}]
    assert match_reference("He et al. Deep residual learning. CVPR 2016.", twins)[0]["id"] == "new"


def test_reference_dois_and_cleaned_candidates() -> None:
    """항목 글의 DOI와 arXiv 주소·번호를 DOI로 꺼내고, 제목 후보에서 끝의 연도와 주소 조각을 뺀다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    from jjabtero.references import reference_dois, short_title

    assert reference_dois(DGM) == ["10.48550/arxiv.2505.22954"]
    assert reference_dois("X. doi:10.1145/3442188.3445922. arXiv:1706.03762v5") == [
        "10.1145/3442188.3445922",
        "10.48550/arxiv.1706.03762",
    ]
    assert title_candidates(DGM)[0] == "Darwin godel machine: Openended evolution of self-improving agents"
    assert all("http" not in candidate for candidate in title_candidates(DGM))
    assert short_title("Darwin godel machine: Openended evolution of self-improving agents") == "Darwin godel machine"
    assert short_title("Long short-term memory") is None


def test_match_reference_handles_joined_hyphen_words_and_year_letters() -> None:
    """줄바꿈 하이픈으로 붙은 낱말("Openended")도 제목과 맞고, "2025b"의 연도도 가산점에 센다.

    @doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
    """
    candidates = [
        {"id": "W1", "title": "Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents", "year": 2025},
        {"id": "W2", "title": "Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents", "year": 2024},
    ]
    found, score = match_reference(DGM, candidates)
    assert (found["id"], score) == ("W1", 1.05)
