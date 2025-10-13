from adn import Adn

def test_genererateur_adn():
    # Test de la longueur de la séquence générée
    adn1 = Adn(10)
    assert len(adn1.sequence) == 10, "La séquence générée doit avoir une longueur de 10"

    # Test que la séquence ne contient que des caractères valides
    for nucleotide in adn1.sequence:
        assert nucleotide in "ACGT", f"Le nucléotide {nucleotide} n'est pas valide"

    # Test avec une longueur différente
    adn2 = Adn(20)
    assert len(adn2.sequence) == 20, "La séquence générée doit avoir une longueur de 20"
    for nucleotide in adn2.sequence:
        assert nucleotide in "ACGT", f"Le nucléotide {nucleotide} n'est pas valide"

def test_muter_adn():
    adn = Adn(100)
    sequence_originale = adn.sequence.copy()
    adn.muter(0.1)  # Mutation avec une probabilité de 10%
    sequence_mutée = adn.sequence
    assert sequence_mutée != sequence_originale, "La séquence devrait avoir changé après mutation"

if __name__ == '__main__':
    test_genererateur_adn()
    test_muter_adn()