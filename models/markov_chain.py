import random
import pandas as pd
from collections import defaultdict, Counter

class MarkovChain:

    def __init__(self):
        self.transitions = defaultdict(list)
        self.transition_probs = {}

    def train(self, text):
        words = text.lower().split()

        for i in range(len(words)-1):
            current = words[i]
            nxt = words[i+1]
            self.transitions[current].append(nxt)

        for word, next_words in self.transitions.items():
            counts = Counter(next_words)
            total = sum(counts.values())
            self.transition_probs[word] = {w: counts[w] / total for w in counts}

    def generate(self, start_word, length=20):
        word = start_word.lower()

        if word not in self.transitions:
            return "Word not found in dataset"

        result = [word]

        for _ in range(length-1):
            next_words = self.transitions.get(word)
            if not next_words:
                break
            word = random.choice(next_words)
            result.append(word)

        return " ".join(result)

    def next_word(self, word):
        word = word.lower()
        return self.transition_probs.get(word, {})

    def sentence_probability(self, sentence):
        words = sentence.lower().split()
        prob = 1

        for i in range(len(words)-1):
            current = words[i]
            nxt = words[i+1]

            if current not in self.transition_probs:
                return 0

            prob *= self.transition_probs[current].get(nxt, 0)

        return prob

    def transition_matrix(self):
        matrix = {}
        for word, probs in self.transition_probs.items():
            matrix[word] = probs

        df = pd.DataFrame(matrix).fillna(0)
        return df