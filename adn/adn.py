import random

class Adn:
    def __init__(self, taille):
        self.taille = taille
        self.sequence = [random.choice(['A', 'T', 'C', 'G']) for _ in range(taille)]

    def afficher_sequence(self):
        print("".join(self.sequence))

    def muter(self, p):
        for i in range(self.taille):
            if random.random() < p:
                original = self.sequence[i]
                nucleotides = ['A', 'T', 'C', 'G']
                nucleotides.remove(original)
                self.sequence[i] = random.choice(nucleotides)

    def __repr__(self):
        return f"Adn(taille={self.taille}, sequence={self.sequence})"