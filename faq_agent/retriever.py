"""BM25 retrieval over passages, written from scratch (no external libraries)."""

import math
from collections import Counter


class BM25:
    def __init__(self, passages, k1=1.5, b=0.75):
        self.passages = passages
        self.k1, self.b = k1, b
        self.n = len(passages)
        self.tf = [Counter(p.tokens) for p in passages]
        self.lengths = [len(p.tokens) for p in passages]
        self.avg_len = sum(self.lengths) / max(self.n, 1)
        df = Counter()
        for tf in self.tf:
            df.update(tf.keys())
        self.df = df

    def idf(self, term):
        # Standard BM25 idf. A word that appears in no document gets the
        # highest possible idf, so an unknown key word weighs heavily.
        df = self.df.get(term, 0)
        return math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def score(self, index, terms):
        tf, length = self.tf[index], self.lengths[index]
        s = 0.0
        for t in terms:
            f = tf.get(t, 0)
            if f:
                s += self.idf(t) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg_len))
        return s

    def search(self, groups, top_k=3):
        terms = list(dict.fromkeys(t for g in groups for t in g))
        scored = [(self.score(i, terms), i) for i in range(self.n)]
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [(s, self.passages[i]) for s, i in scored[:top_k] if s > 0]

    def group_weight(self, group):
        return max(self.idf(t) for t in group)

    def coverage(self, groups, token_list):
        """Share of the question's meaning (idf-weighted) found in token_list.

        1.0 means every key word of the question (or a synonym) is present.
        """
        present = set(token_list)
        total = sum(self.group_weight(g) for g in groups)
        if total == 0:
            return 0.0
        hit = sum(self.group_weight(g) for g in groups if any(t in present for t in g))
        return hit / total
