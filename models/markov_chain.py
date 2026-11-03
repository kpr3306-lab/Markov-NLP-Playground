import math
import random
import re
import pandas as pd
from collections import defaultdict, Counter


def tokenize(text):
    """Lowercase word tokens; punctuation dropped so 'valley.' and 'valley' are one state."""
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())


class MarkovChain:
    """
    n-th order Markov chain over words. A state is the last `order` words
    joined by a space, so order=1 states are plain words.
    """

    def __init__(self, order=1):
        self.order = order
        self.transitions = defaultdict(list)
        self.transition_probs = {}
        self.vocab = set()

    def train(self, text):
        words = tokenize(text)
        self.vocab = set(words)
        k = self.order
        for i in range(len(words) - k):
            self.transitions[" ".join(words[i:i + k])].append(words[i + k])

        for state, next_words in self.transitions.items():
            counts = Counter(next_words)
            total = sum(counts.values())
            self.transition_probs[state] = {w: c / total for w, c in counts.items()}

    def prob(self, state, nxt, alpha=0.0):
        """P(nxt | state), with optional add-alpha (Laplace) smoothing."""
        if not alpha:
            return self.transition_probs.get(state, {}).get(nxt, 0.0)
        seen = self.transitions.get(state, [])
        return (seen.count(nxt) + alpha) / (len(seen) + alpha * len(self.vocab))

    def generate(self, start_word, length=20, temperature=1.0):
        """Walk the chain. temperature < 1 sharpens toward likely words, > 1 flattens."""
        start = " ".join(tokenize(start_word))
        if start in self.transitions:
            state = start
        else:
            # For order > 1 a single seed word picks a state that begins with it
            options = [s for s in self.transitions if s.split()[0] == start]
            if not options:
                return "Word not found in dataset"
            state = random.choice(options)

        result = state.split()
        while len(result) < length:
            probs = self.transition_probs.get(state)
            if not probs:
                break
            words = list(probs)
            weights = [p ** (1 / max(temperature, 1e-3)) for p in probs.values()]
            result.append(random.choices(words, weights)[0])
            state = " ".join(result[-self.order:])

        return " ".join(result)

    def next_word(self, word):
        return self.transition_probs.get(" ".join(tokenize(word)), {})

    def sentence_probability(self, sentence, alpha=0.0):
        words = tokenize(sentence)
        k = self.order
        prob = 1.0
        for i in range(len(words) - k):
            prob *= self.prob(" ".join(words[i:i + k]), words[i + k], alpha)
        return prob

    def perplexity(self, sentence, alpha=1.0):
        """exp(-mean log P) over the sentence's transitions; lower = more familiar."""
        words = tokenize(sentence)
        k = self.order
        logs = [math.log(self.prob(" ".join(words[i:i + k]), words[i + k], alpha) or 1e-300)
                for i in range(len(words) - k)]
        return math.exp(-sum(logs) / len(logs)) if logs else float("nan")

    def transition_matrix(self):
        return pd.DataFrame(self.transition_probs).fillna(0)
