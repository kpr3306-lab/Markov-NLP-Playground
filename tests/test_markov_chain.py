"""Run with `python -m pytest tests` (or `python tests/test_markov_chain.py`)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from models.markov_chain import MarkovChain, tokenize

TEXT = "The cat sat. The cat ran! The dog sat on the mat."


def test_tokenize_drops_punctuation():
    assert tokenize("Valley. valley, VALLEY!") == ["valley"] * 3
    assert tokenize("don't stop") == ["don't", "stop"]


def test_bigram_probs_sum_to_one():
    m = MarkovChain(); m.train(TEXT)
    assert m.next_word("the") == {"cat": 2 / 4, "dog": 1 / 4, "mat": 1 / 4}
    for probs in m.transition_probs.values():
        assert math.isclose(sum(probs.values()), 1.0)


def test_sentence_probability_and_smoothing():
    m = MarkovChain(); m.train(TEXT)
    assert math.isclose(m.sentence_probability("the cat sat"), 0.5 * 0.5)
    assert m.sentence_probability("the mat ran") == 0
    assert 0 < m.sentence_probability("the mat ran", alpha=1) < 1
    assert m.perplexity("the cat sat") < m.perplexity("mat the on")


def test_generate_follows_observed_transitions():
    random.seed(0)
    for order in (1, 2):
        m = MarkovChain(order); m.train(TEXT)
        out = m.generate("the", 10).split()
        assert out[0] == "the"
        for i in range(len(out) - order):
            assert out[i + order] in m.transition_probs[" ".join(out[i:i + order])]
    assert MarkovChain().generate("zebra") == "Word not found in dataset"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("all tests passed")
