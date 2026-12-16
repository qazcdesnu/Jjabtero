"""태그 붙이기·떼기, 이름 바꾸기·지우기를 검증한다.

@doc: knowledge/semantic/design/Tags.md#6-테스트
"""

import pytest

from jjabtero.tags import TagNameError, clean_tags


def test_clean_tags_rules() -> None:
    """빈칸을 정리하고 빈 이름과 겹친 이름을 빼며, 50자를 넘으면 오류다.

    @doc: knowledge/semantic/design/Tags.md#6-테스트
    """
    assert clean_tags(["  deep   learning ", "", "NLP", "deep learning", "nlp"]) == ["deep learning", "NLP", "nlp"]
    with pytest.raises(TagNameError):
        clean_tags(["x" * 51])
