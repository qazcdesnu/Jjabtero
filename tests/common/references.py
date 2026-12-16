"""test_references 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/ReaderCitations.md#4-논문-찾기
"""


TITLES = {
    "W1": ("Long Short-Term Memory", 1997, None),
    "W2": ("Neural Machine Translation by Jointly Learning to Align and Translate", 2014, "10.48550/arxiv.1409.0473"),
    "W3": ("Adam", 2014, None),
}


LSTM = "Sepp Hochreiter and Jürgen Schmidhuber. Long short-term memory. Neural computation, 9(8):1735–1780, 1997."


BAHDANAU = (
    "Dzmitry Bahdanau, Kyunghyun Cho, and Yoshua Bengio. Neural machine translation by jointly learning to align and "
    "translate. CoRR, abs/1409.0473, 2014."
)


DGM = (
    "Jenny Zhang, Shengran Hu, Cong Lu, Robert Lange, and Jeff Clune. Darwin godel machine: Openended "
    "evolution of self-improving agents, 2025b. URL https://arxiv.org/abs/2505.22954."
)
