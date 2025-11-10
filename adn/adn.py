import random
import random
from typing import List

NUCLEOTIDES = ['A', 'T', 'C', 'G']


class Adn:
    """Représentation minimale d'une séquence d'ADN."""

    def __init__(self, taille: int):
        self.taille = int(taille)
        self.sequence: List[str] = [random.choice(NUCLEOTIDES) for _ in range(self.taille)]

    def muter(self, p: float) -> None:
        for i in range(len(self.sequence)):
            if random.random() < p:
                original = self.sequence[i]
                choices = [n for n in NUCLEOTIDES if n != original]
                self.sequence[i] = random.choice(choices)
        self.taille = len(self.sequence)

    def muter_types(self, p_remplacement: float = 0.0, p_insertion: float = 0.0, p_deletion: float = 0.0) -> None:
        i = 0
        while i < len(self.sequence):
            if random.random() < p_deletion:
                del self.sequence[i]
                continue
            if random.random() < p_remplacement:
                original = self.sequence[i]
                choices = [n for n in NUCLEOTIDES if n != original]
                self.sequence[i] = random.choice(choices)
            if random.random() < p_insertion:
                self.sequence.insert(i + 1, random.choice(NUCLEOTIDES))
                i += 1 
            i += 1
        self.taille = len(self.sequence)

    @staticmethod
    def distance_naif(adn: 'Adn', autre: 'Adn') -> int:
        cpt_mutations = 0
        for i in range(min(adn.taille, autre.taille)):
            if adn.sequence[i] != autre.sequence[i]:
                cpt_mutations += 1
        return cpt_mutations

    @staticmethod
    def distance_levenshtein(a: 'Adn', b: 'Adn') -> int:
        """Compute Levenshtein distance (edit distance) between two ADN sequences.

        This is an optional implementation (question 6) using an O(min(n,m)) space DP.
        """
        s = "".join(a.sequence)
        t = "".join(b.sequence)
        m = len(s)
        n = len(t)
        if m == 0:
            return n
        if n == 0:
            return m

        prev = list(range(n + 1))
        for i in range(1, m + 1):
            curr = [i] + [0] * n
            si = s[i - 1]
            for j in range(1, n + 1):
                cost = 0 if si == t[j - 1] else 1
                curr[j] = min(prev[j] + 1,
                              curr[j - 1] + 1,
                              prev[j - 1] + cost)
            prev = curr
        return prev[n]

    def __repr__(self) -> str:
        return f"Adn(taille={self.taille}, sequence={self.sequence})"