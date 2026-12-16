"""논문 PDF의 가져오기, 보관, 내려주기를 검증한다.

@doc: knowledge/semantic/design/Reader.md#8-테스트
"""

from jjabtero.pdfs import title_similarity


def test_title_similarity_accepts_other_editions_only() -> None:
    """표기가 다른 같은 논문의 판은 비슷하다고 보고, 같은 저자의 다른 논문은 0이다.

    @doc: knowledge/semantic/design/Reader.md#8-테스트
    """
    chapter = "Gödel Machines: Fully Self-referential Optimal Universal Self-improvers"
    preprint = "Goedel Machines: Self-Referential Universal Problem Solvers Making Provably Optimal Self-Improvements"
    assert title_similarity(chapter, preprint) > 0.9
    assert title_similarity(chapter, "Developmental robotics, optimal artificial curiosity, creativity, music") == 0
    assert title_similarity("Learning: a survey", "Learning: other things entirely") == 0
    assert title_similarity("Deep learning in neural networks", "Neural networks and deep learning, revisited") > 0
