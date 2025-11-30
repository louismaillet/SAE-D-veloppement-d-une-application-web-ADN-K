import random
from typing import List
from abc import ABC, abstractmethod
import statistics
from typing import List, TYPE_CHECKING, Callable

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
    

# Imports nécessaires pour la Q10


# Cette configuration est utile pour les annotations de type
# lorsque des classes se référencent mutuellement (Espece -> Espece)
if TYPE_CHECKING:
    Espece = 'Espece'


class Espece(ABC):
    """
    Classe de base abstraite pour représenter une espèce.
    """

    @abstractmethod
    def distance(self, autre: 'Espece', func_dist: callable) -> float: # MODIFIÉ
        """
        Calcule la distance (nombre de mutations) entre cette espèce et une autre,
        en utilisant la fonction de distance (func_dist) fournie.
        """
        pass

    # Une propriété 'nom' peut être utile pour l'affichage de l'arbre
    @property
    @abstractmethod
    def nom(self) -> str:
        pass


class EspeceAveree(Espece):
    """
    Représente une espèce avérée (existante) définie par une séquence d'ADN unique.
    """

    def __init__(self, adn: Adn, nom: str = None): # MODIFIÉ : ajout de 'nom'
        self.adn = adn
        # Donne un nom par défaut si aucun n'est fourni (ex: "E1", "E2"...)
        self._nom = nom if nom else f"ADN_({id(adn) % 1000})" 

    @property
    def nom(self) -> str:
        return self._nom

    def distance(self, autre: 'Espece', func_dist: callable) -> float: # MODIFIÉ
        """
        Calcule la distance de cette espèce avérée à une autre espèce.
        """
        if isinstance(autre, EspeceAveree):
            # MODIFIÉ : Utilise la fonction de distance fournie
            return func_dist(self.adn, autre.adn)
        
        if isinstance(autre, EspeceHypothetique):
            # MODIFIÉ : Propage la fonction de distance à l'autre espèce
            return autre.distance(self, func_dist)
            
        return NotImplemented

    def __repr__(self) -> str:
        # MODIFIÉ : Affichage plus simple pour l'arbre
        return f"<Espece: {self.nom}>"


class EspeceHypothetique(Espece):
    """
    Représente une espèce hypothétique (ancêtre), définie par un ensemble 
    d'espèces "filles" qui en descendent.
    """

    def __init__(self, filles: List[Espece]):
        if not filles:
            raise ValueError("Une espèce hypothétique doit avoir au moins une espèce fille.")
        self.filles = filles

    @property
    def nom(self) -> str:
        # Le "nom" d'un ancêtre est une représentation de ses enfants
        return f"Ancetre({[f.nom for f in self.filles]})"

    def distance(self, autre: 'Espece', func_dist: callable) -> float: # MODIFIÉ
        """
        Calcule la distance de cette espèce hypothétique (A) à une autre espèce (B).
        
        distance(A_hyp, B) = moyenne( distance(B, fille_de_A) )
        """
        try:
            # MODIFIÉ : Propage func_dist dans l'appel récursif
            distances_filles = [autre.distance(fille, func_dist) for fille in self.filles]
            return statistics.mean(distances_filles)
        except (TypeError, NotImplementedError):
            return float('nan') 
        
# <-------------------- code fait par ia pour l'affichage --------------------->

    def __repr__(self) -> str:
        # MODIFIÉ : Affichage récursif pour voir la structure de l'arbre
        return f"<Ancetre(filles={repr(self.filles)})>"


# nouvelle fonction d'affichage en arbre lisible
def _format_espece(espece, prefix: str = "") -> list:
    """
    Renvoie une liste de lignes (strings) représentant l'espèce en forme d'arbre.
    Utilise ├─ / └─ et │ pour la mise en forme.
    """
    # feuille (espèce avérée)
    if isinstance(espece, EspeceAveree):
        seq = "".join(espece.adn.sequence)
        return [f"{prefix}{espece.nom} [{seq}]"]
    # ancêtre (noeud interne)
    lines = [f"{prefix}Ancêtre"]
    for i, child in enumerate(espece.filles):
        is_last = (i == len(espece.filles) - 1)
        branch = "└─ " if is_last else "├─ "
        # pour les descendants, on concatène le préfixe + branche :
        child_lines = _format_espece(child, prefix + branch)
        # pour les lignes suivantes du même enfant, on veut conserver l'alignement
        if len(child_lines) > 1:
            aligned = [child_lines[0]]
            for extra in child_lines[1:]:
                spacer = "   " if is_last else "│  "
                aligned.append(prefix + spacer + extra.lstrip())
            lines.extend(aligned)
        else:
            lines.extend(child_lines)
    return lines

def format_arbre(espece) -> str:
    """Renvoie une chaîne multi-lignes représentant l'arbre."""
    return "\n".join(_format_espece(espece))
 
# -------------------- fin du code fait par ia --------------------->


# amélioration de __repr__ pour EspeceHypothetique : afficher l'arbre
try:
    class EspeceHypothetique(Espece):
        """
        Représente une espèce hypothétique (ancêtre), définie par un ensemble 
        d'espèces "filles" qui en descendent.
        """

        def __init__(self, filles: List[Espece]):
            if not filles:
                raise ValueError("Une espèce hypothétique doit avoir au moins une espèce fille.")
            self.filles = filles

        @property
        def nom(self) -> str:
            # Le "nom" d'un ancêtre est une représentation de ses enfants
            return f"Ancetre({[f.nom for f in self.filles]})"

        def distance(self, autre: 'Espece', func_dist: callable) -> float: # MODIFIÉ
            """
            Calcule la distance de cette espèce hypothétique (A) à une autre espèce (B).
            
            distance(A_hyp, B) = moyenne( distance(B, fille_de_A) )
            """
            try:
                # MODIFIÉ : Propage func_dist dans l'appel récursif
                distances_filles = [autre.distance(fille, func_dist) for fille in self.filles]
                return statistics.mean(distances_filles)
            except (TypeError, NotImplementedError):
                return float('nan') 

        def __repr__(self) -> str:
            try:
                return format_arbre(self)
            except Exception:
                return super().__repr__()
            
except Exception as e:
    print(f"Erreur lors de la redéfinition de EspeceHypothetique: {e}")


def reconstruire_arbre(echantillons_adn: List[Adn], fonction_distance: callable) -> Espece:
    """
    Reconstruit un arbre phylogénétique à partir d'échantillons d'ADN
    en utilisant la fonction de distance spécifiée.
    
    Args:
        echantillons_adn: Une liste d'objets Adn (les feuilles de l'arbre).
        fonction_distance: La fonction à utiliser (ex: Adn.distance_naif 
                           ou Adn.distance_levenshtein).

    Returns:
        Une unique Espece (EspeceHypothetique) qui est la racine de l'arbre.
    """
    
    # 1. On crée toutes les espèces (avérées)
    # On leur donne des noms simples (E1, E2...) pour la lisibilité
    # MODIFICATION: Utilise le nom attaché à l'objet Adn s'il existe
    especes_vivantes: List[Espece] = [
        EspeceAveree(adn, nom=getattr(adn, 'nom_espece', f"E{i+1}")) 
        for i, adn in enumerate(echantillons_adn)
    ]
    
    # Copie de la liste pour débogage (optionnel)
    # print(f"Espèces initiales: {[e.nom for e in especes_vivantes]}")

    # 2. Tant qu'il reste au moins deux espèces...
    while len(especes_vivantes) > 1:
        
        # 3. Trouver les deux espèces dont la distance est la plus petite
        min_dist = float('inf')
        paire_plus_proche = (None, None)
        
        # Itération sur toutes les paires uniques
        for i in range(len(especes_vivantes)):
            for j in range(i + 1, len(especes_vivantes)):
                esp_a = especes_vivantes[i]
                esp_b = especes_vivantes[j]
                
                dist = esp_a.distance(esp_b, fonction_distance)
                
                if dist < min_dist:
                    min_dist = dist
                    paire_plus_proche = (esp_a, esp_b)
        
        # 4. On les remplace par leur ancêtre commun
        esp_1, esp_2 = paire_plus_proche
        
        # print(f"  -> Fusion de {esp_1.nom} et {esp_2.nom} (Distance: {min_dist:.2f})")
        
        ancetre_commun = EspeceHypothetique([esp_1, esp_2])
        
        especes_vivantes.remove(esp_1)
        especes_vivantes.remove(esp_2)
        especes_vivantes.append(ancetre_commun)
        
        # print(f"  Espèces restantes: {[e.nom for e in especes_vivantes]}")

    # 5. Il ne reste que la racine de l'arbre
    return especes_vivantes[0]



def fichier_to_lst(fichier):
    res = []
    with open(fichier, 'r') as fh:
        for contenu in fh:
            for char in contenu.strip():
                if char in ['A', 'T', 'C', 'G']:
                    res.append(char)
    return res

if __name__ == "__main__":

    print("Bienvenue dans le simulateur d'ADN!")
    
    # --- Création d'une séquence ADN ---
    print("\n--- Création d'une séquence ADN ---")
    fini = False
    while not fini:
        try:
            taille_adn = int(input("Entrez la taille de la séquence ADN à créer: "))
            fini = True
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre entier.")
    adn1 = Adn(taille_adn)
    print(f"Séquence ADN initiale: {adn1}")

    # --- Mutation simple ---
    print("\n--- Mutation simple ---")
    fini = False
    while not fini:
        try:
            p_mutation = float(input("Entrez la probabilité de mutation (ex: 0.1 pour 10%): "))
            if 0.00 <= p_mutation <= 1.0:
                fini = True
            else:
                print("La probabilité doit être comprise entre 0.00 et 1.0.")
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre flottant.")

    adn1_mutated = Adn(taille_adn) 
    adn1_mutated.sequence = list(adn1.sequence)
    adn1_mutated.muter(p_mutation)
    print(f"Séquence ADN après mutation simple: {adn1_mutated}")

    # --- Mutations par type ---
    print("\n--- Mutations par type ---")
    fini = False
    while not fini:
        try:
            p_remplacement = float(input("Probabilité de remplacement (ex: 0.05): "))
            if 0.00 <= p_remplacement <= 1.0:
                fini = True
            else:
                print("La probabilité de remplacement doit être comprise entre 0.00 et 1.0.")
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre flottant.")

    fini = False
    while not fini:
        try :
            p_insertion = float(input("Probabilité d'insertion (ex: 0.02): "))
            if 0.00 <= p_insertion <= 1.0:
                fini = True
            else:
                print("La probabilité d'insertion doit être comprise entre 0.00 et 1.0.")
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre flottant.")

    fini = False
    while not fini:
        try :
            p_deletion = float(input("Probabilité de délétion (ex: 0.03): "))
            if 0.00 <= p_deletion <= 1.0:
                fini = True
            else:
                print("La probabilité de délétion doit être comprise entre 0.00 et 1.0.")
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre flottant.")

    adn1_mutated_types = Adn(taille_adn)
    adn1_mutated_types.sequence = list(adn1.sequence)
    adn1_mutated_types.muter_types(p_remplacement, p_insertion, p_deletion)
    print(f"Séquence ADN après mutations par type: {adn1_mutated_types}")

    # --- Calcul de distances ---
    print("\n--- Calcul de distances entre séquences ADN ---")
    fini = False
    while not fini:
        try:
            taille_adn2 = int(input("Entrez la taille de la deuxième séquence ADN pour la comparaison: "))
            fini = True
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre entier.")
    adn2 = Adn(taille_adn2)
    print(f"Séquence ADN 1: {adn1}")
    print(f"Séquence ADN 2: {adn2}")

    dist_naif = Adn.distance_naif(adn1, adn2)
    print(f"Distance naïve entre ADN1 et ADN2: {dist_naif}")

    dist_levenshtein = Adn.distance_levenshtein(adn1, adn2)
    print(f"Distance de Levenshtein entre ADN1 et ADN2: {dist_levenshtein}")

    # --- Reconstruction d'arbre phylogénétique ---
    print("\n--- Reconstruction d'arbre phylogénétique ---")
    fini = False
    while not fini:
        try:
            num_echantillons = int(input("Combien d'échantillons ADN voulez-vous pour l'arbre? (min 2): "))
            fini = True
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre entier.")
    if num_echantillons < 2:
        num_echantillons = 2
        print("Minimum 2 échantillons requis, réglé à 2.")

    fini = False
    while not fini:
        try:
            taille_echantillon = int(input("Quelle taille pour chaque échantillon ADN? "))
            fini = True
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre entier.")
    echantillons = [Adn(taille_echantillon) for _ in range(num_echantillons)]
    print("Échantillons ADN créés:")
    for i, adn_sample in enumerate(echantillons):
        print(f"  Echantillon {i+1}: {adn_sample}")

    choix_dist = input("Quelle fonction de distance utiliser? (naif/levenshtein): ").lower()
    if choix_dist == "levenshtein":
        func_dist_arbre = Adn.distance_levenshtein
        print("Utilisation de la distance de Levenshtein pour l'arbre.")
    elif choix_dist == "naif":
        func_dist_arbre = Adn.distance_naif
        print("Utilisation de la distance naïve pour l'arbre.")
    else:
        print("Fonction de distance non reconnue. Utilisation de la distance naïve par défaut.")
        func_dist_arbre = Adn.distance_naif
        print("Utilisation de la distance naïve pour l'arbre.")

    print("\nReconstruction de l'arbre en cours...")
    arbre_phylogenetique = reconstruire_arbre(echantillons, func_dist_arbre)
    print("\nArbre phylogénétique reconstruit (racine):")
    print(repr(arbre_phylogenetique))

    print("\nFin du simulateur.")