from adn import *
from statistics import mean
import random


def test_genererateur_adn():
    adn1 = Adn(10)
    assert len(adn1.sequence
               ) == 10, "La séquence générée doit avoir une longueur de 10"

    for nucleotide in adn1.sequence:
        assert nucleotide in "ACGT", f"Le nucléotide {nucleotide} n'est pas valide"

    adn2 = Adn(20)
    assert len(adn2.sequence
               ) == 20, "La séquence générée doit avoir une longueur de 20"
    for nucleotide in adn2.sequence:
        assert nucleotide in "ACGT", f"Le nucléotide {nucleotide} n'est pas valide"


def test_muter_adn():
    adn = Adn(100)
    sequence_originale = adn.sequence.copy()
    adn.muter(0.1)
    sequence_mutée = adn.sequence
    assert sequence_mutée != sequence_originale, "La séquence devrait avoir changé après mutation"


def test_muter_types_adn():
    adn = Adn(100)
    sequence_originale = adn.sequence.copy()
    adn.muter_types(p_remplacement=0.1, p_insertion=0.2, p_deletion=0.05)
    sequence_mutée = adn.sequence
    assert sequence_mutée != sequence_originale, "La séquence devrait avoir changé après mutation"
    assert len(sequence_mutée) != len(
        sequence_originale) and sequence_mutée != sequence_originale


def test_question_10_especes():
    print("\nLancement des tests pour Espece (Q10)...")

    adn_a = Adn(5)
    adn_b = Adn(5)
    adn_c = Adn(5)
    adn_d = Adn(5)

    adn_a.sequence = list("AAAAA")  # Base
    adn_b.sequence = list("AAAAT")  # 1 mutation (remplacement) de A
    adn_c.sequence = list("AAATT")  # 2 mutations (remplacement) de A
    adn_d.sequence = list("GGGGG")  # 5 mutations (remplacement) de A

    esp_a = EspeceAveree(adn_a)
    esp_b = EspeceAveree(adn_b)
    esp_c = EspeceAveree(adn_c)
    esp_d = EspeceAveree(adn_d)

    dist_func = Adn.distance_levenshtein

    assert esp_a.distance(esp_b, dist_func) == 1, "Distance A-B (Levenshtein)"
    assert esp_a.distance(esp_c, dist_func) == 2, "Distance A-C (Levenshtein)"
    assert esp_a.distance(esp_d, dist_func) == 5, "Distance A-D (Levenshtein)"
    assert esp_b.distance(esp_c, dist_func) == 1, "Distance B-C (Levenshtein)"
    assert esp_b.distance(esp_d, dist_func) == 5, "Distance B-D (Levenshtein)"
    print("Test (Avérée, Avérée) OK")

    try:
        EspeceHypothetique([])
        assert False, "Devrait lever une ValueError si la liste des filles est vide"
    except ValueError:
        assert True

    esp_h1 = EspeceHypothetique([esp_b, esp_c])
    print("Test (Création Hypothetique) OK")

    dist_a_b = esp_a.distance(esp_b, dist_func)
    dist_a_c = esp_a.distance(esp_c, dist_func)
    attendu_a_h1 = mean([dist_a_b, dist_a_c])

    assert esp_a.distance(
        esp_h1, dist_func) == attendu_a_h1, "Distance (Avérée, Hypothetique)"
    print("Test (Avérée, Hypothetique) OK")

    assert esp_h1.distance(
        esp_a, dist_func
    ) == attendu_a_h1, "Distance (Hypothetique, Avérée) doit être symétrique"
    print("Test (Hypothetique, Avérée) OK")

    esp_h2 = EspeceHypothetique([esp_a, esp_d])  # Ancêtre de A et D

    dist_h2_b = esp_h2.distance(esp_b, dist_func)
    assert dist_h2_b == 3.0

    dist_h2_c = esp_h2.distance(esp_c, dist_func)
    assert dist_h2_c == 3.5

    attendu_h1_h2 = mean([dist_h2_b, dist_h2_c])  # moyenne(3.0, 3.5) = 3.25
    assert esp_h1.distance(
        esp_h2,
        dist_func) == attendu_h1_h2, "Distance (Hypothetique, Hypothetique)"
    print("Test (Hypothetique, Hypothetique) OK")

    print("Test (Vérification avec distance_naif)...")
    adn_e = Adn(6)
    adn_e.sequence = list("AAAAAT")

    esp_e = EspeceAveree(adn_e)

    assert esp_a.distance(
        esp_e,
        Adn.distance_levenshtein) == 1, "Levenshtein doit voir l'insertion"

    assert esp_a.distance(
        esp_e, Adn.distance_naif) == 0, "Naif doit ignorer l'insertion"
    print("Test (Flexibilité de la fonction de distance) OK")


def test_question_12_reconstruire_arbre():
    random.seed(42)
    adn1 = Adn(20)
    adn2 = Adn(20)
    adn3 = Adn(20)
    adn4 = Adn(20)

    adn2.sequence = list(adn1.sequence)
    adn2.muter(0.1)

    adn4.sequence = list(adn3.sequence)
    adn4.muter(0.1)

    adn3.muter(0.8)
    adn4.muter(0.8)

    echantillons = [adn1, adn2, adn3, adn4]

    print("\nReconstruction avec distance_levenshtein:")
    arbre_levenshtein = reconstruire_arbre(echantillons,
                                           Adn.distance_levenshtein)

    print(f"Structure de l'arbre: \n{arbre_levenshtein}")

    print("\nReconstruction avec distance_naif:")
    arbre_naif = reconstruire_arbre(echantillons, Adn.distance_naif)
    print(f"Structure de l'arbre: \n{arbre_naif}")


if __name__ == '__main__':
    test_genererateur_adn()
    test_muter_adn()
    test_muter_types_adn()
    test_question_10_especes()
    test_question_12_reconstruire_arbre()
    print("Tous les tests sont passés avec succès.")
