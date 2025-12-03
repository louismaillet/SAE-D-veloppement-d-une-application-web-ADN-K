from monApp.models import *
from decimal import Decimal
from datetime import date


def test_chercheur_init():
    chercheur = Chercheur(idChercheur=1,
                          nom='Dupont',
                          prenom='Marie',
                          salaire_par_jour=Decimal('450.00'),
                          identifiant='user1',
                          mot_de_passe='hashed_pwd',
                          role='chercheur')
    assert chercheur.idChercheur == 1
    assert chercheur.nom == 'Dupont'
    assert chercheur.prenom == 'Marie'
    assert chercheur.salaire_par_jour == Decimal('450.00')
    assert chercheur.identifiant == 'user1'
    assert chercheur.mot_de_passe == 'hashed_pwd'
    assert chercheur.role == 'chercheur'


def test_plateforme_init():
    plateforme = Plateforme(idPlate=1,
                            nom='Séquençage NGS',
                            minNbPers=0,
                            cout_par_jour=Decimal('3500.00'),
                            jour_avant_maintenance=100)
    assert plateforme.idPlate == 1
    assert plateforme.nom == 'Séquençage NGS'
    assert plateforme.minNbPers == 0
    assert plateforme.cout_par_jour == Decimal('3500.00')
    assert plateforme.jour_avant_maintenance == 100


def test_habilitation_init():
    habilitation = Habilitation(idH=1, types='Manipulation génétique niveau 1')
    assert habilitation.idH == 1
    assert habilitation.types == 'Manipulation génétique niveau 1'


def test_posseder_init():
    posseder = Posseder(idChercheur=1, idH=1)
    assert posseder.idChercheur == 1
    assert posseder.idH == 1


def test_requerir_init():
    requerir = Requerir(idH=1, idPlate=1)
    assert requerir.idH == 1
    assert requerir.idPlate == 1


def test_campagne_init():
    campagne = Campagne(id_campagne=1,
                        nom='Exploration Urbaine',
                        date_debut=date(2025, 1, 15),
                        duree_jour=10,
                        budget=Decimal('0.0'),
                        statut='En attente',
                        idChercheurPatron=1)
    assert campagne.id_campagne == 1
    assert campagne.nom == 'Exploration Urbaine'
    assert campagne.date_debut == date(2025, 1, 15)
    assert campagne.duree_jour == 10
    assert campagne.budget == Decimal('0.0')
    assert campagne.statut == 'En attente'
    assert campagne.idChercheurPatron == 1


def test_mobiliser_init():
    mobiliser = Mobiliser(idChercheur=1, id_campagne=1)
    assert mobiliser.idChercheur == 1
    assert mobiliser.id_campagne == 1


def test_appartenir_init():
    appartenir = Appartenir(id_campagne=1, idPlate=1)
    assert appartenir.id_campagne == 1
    assert appartenir.idPlate == 1


def test_echantillon_init():
    echantillon = Echantillon(idE=1,
                              nom='Échantillon ADN Humain',
                              nom_fichier_sequence='humain.adn',
                              id_campagne=1)
    assert echantillon.idE == 1
    assert echantillon.nom == 'Échantillon ADN Humain'
    assert echantillon.nom_fichier_sequence == 'humain.adn'
    assert echantillon.id_campagne == 1


def test_obtenir_init():
    obtenir = Obtenir(idE=1, idChercheur=1)
    assert obtenir.idE == 1
    assert obtenir.idChercheur == 1


def test_maintenance_init():
    maintenance = Maintenance(idMaintenance=1,
                              dateRealise=date(2025, 12, 1),
                              commentaire='Maintenance planifiée')
    assert maintenance.idMaintenance == 1
    assert maintenance.dateRealise == date(2025, 12, 1)
    assert maintenance.commentaire == 'Maintenance planifiée'


def test_necessiter_init():
    necessiter = Necessiter(idMaintenance=1, idPlate=1)
    assert necessiter.idMaintenance == 1
    assert necessiter.idPlate == 1


def test_materiel_init():
    materiel = Materiel(idMat=1,
                        nomMat='Kit extraction ADN',
                        prix=Decimal('150.00'),
                        durabilite=1)
    assert materiel.idMat == 1
    assert materiel.nomMat == 'Kit extraction ADN'
    assert materiel.prix == Decimal('150.00')
    assert materiel.durabilite == 1


def test_utiliser_init():
    utiliser = Utiliser(idMat=1, id_campagne=1)
    assert utiliser.idMat == 1
    assert utiliser.id_campagne == 1


def test_budget_mensuel_init():
    budget = BudgetMensuel(id_budget=1,
                           mois=1,
                           annee=2025,
                           montant_budget=Decimal('250000.00'))
    assert budget.id_budget == 1
    assert budget.mois == 1
    assert budget.annee == 2025
    assert budget.montant_budget == Decimal('250000.00')
