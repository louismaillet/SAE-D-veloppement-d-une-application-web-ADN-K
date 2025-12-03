import pytest
from monApp import app, db
from monApp.models import *


@pytest.fixture(scope='session')
def testapp():
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI":
        'mysql+pymysql://joubert:joubert@servinfo-maria:3306/DBjoubert?charset=utf8mb4',
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.drop_all()
        db.create_all()

        # Création des habilitations
        habilitations = [
            Habilitation(idH=1, types='Manipulation génétique niveau 1'),
            Habilitation(idH=2, types='Biologie moléculaire'),
            Habilitation(idH=3, types='Microbiologie')
        ]
        db.session.add_all(habilitations)

        # Création des chercheurs
        chercheurs = [
            Chercheur(idChercheur=1,
                      nom='Dupont',
                      prenom='Marie',
                      salaire_par_jour=450.00,
                      identifiant='user1',
                      mot_de_passe='pwd1',
                      role='chercheur'),
            Chercheur(idChercheur=2,
                      nom='Martin',
                      prenom='Jean',
                      salaire_par_jour=520.00,
                      identifiant='user2',
                      mot_de_passe='pwd2',
                      role='chercheur'),
            Chercheur(idChercheur=3,
                      nom='Bernard',
                      prenom='Sophie',
                      salaire_par_jour=380.00,
                      identifiant='user3',
                      mot_de_passe='pwd3',
                      role='technique'),
            Chercheur(idChercheur=99,
                      nom='Admin',
                      prenom='Test',
                      salaire_par_jour=1000.00,
                      identifiant='admin',
                      mot_de_passe='admin',
                      role='admin')
        ]
        db.session.add_all(chercheurs)

        # Création des plateformes
        # minNbPers=0 pour éviter le trigger verif_minNbPers pendant les tests
        plateformes = [
            Plateforme(idPlate=1,
                       nom='Plateforme A',
                       minNbPers=0,
                       jour_avant_maintenance=100),
            Plateforme(idPlate=2,
                       nom='Plateforme B',
                       minNbPers=0,
                       jour_avant_maintenance=50)
        ]
        db.session.add_all(plateformes)

        # Création des possessions (chercheur-habilitation)
        possessions = [
            Posseder(idChercheur=1, idH=1),
            Posseder(idChercheur=1, idH=2),
            Posseder(idChercheur=2, idH=2),
            Posseder(idChercheur=2, idH=3)
        ]
        db.session.add_all(possessions)

        # Création des requis (plateforme-habilitation)
        requis = [Requerir(idPlate=1, idH=1), Requerir(idPlate=2, idH=2)]
        db.session.add_all(requis)

        # Création des campagnes
        from datetime import date
        campagnes = [
            Campagne(id_campagne=1,
                     nom='Campagne Test 1',
                     date_debut=date(2025, 1, 15),
                     duree_jour=31,
                     budget=0.00,
                     statut='Validee',
                     idChercheurPatron=1),
            Campagne(id_campagne=2,
                     nom='Campagne Test 2',
                     date_debut=date(2025, 3, 1),
                     duree_jour=31,
                     budget=0.00,
                     statut='En attente',
                     idChercheurPatron=2)
        ]
        db.session.add_all(campagnes)
        db.session.commit()

        # Création des appartenances (campagne-plateforme)
        appartenances = [
            Appartenir(id_campagne=1, idPlate=1),
            Appartenir(id_campagne=2, idPlate=2)
        ]
        db.session.add_all(appartenances)
        db.session.commit()

        # Création des mobilisations (chercheur-campagne)
        mobilisations = [
            Mobiliser(idChercheur=1, id_campagne=1),
            Mobiliser(idChercheur=2, id_campagne=2)
        ]
        db.session.add_all(mobilisations)
        db.session.commit()

        # Création du matériel
        materiels = [
            Materiel(idMat=1,
                     nomMat='Centrifugeuse',
                     prix=150.00,
                     durabilite=100),
            Materiel(idMat=2, nomMat='Microscope', prix=200.00, durabilite=150)
        ]
        db.session.add_all(materiels)
        db.session.commit()

        # Création des utilisations (campagne-matériel)
        utilisations = [
            Utiliser(id_campagne=1, idMat=1),
            Utiliser(id_campagne=2, idMat=2)
        ]
        db.session.add_all(utilisations)
        db.session.commit()

        # Création des échantillons
        echantillons = [
            Echantillon(idE=1,
                        nom='Échantillon A',
                        nom_fichier_sequence='ech_a.adn',
                        id_campagne=1),
            Echantillon(idE=2,
                        nom='Échantillon B',
                        nom_fichier_sequence='ech_b.adn',
                        id_campagne=2)
        ]
        db.session.add_all(echantillons)
        db.session.commit()

        # Création des obtentions (échantillon-chercheur)
        obtentions = [
            Obtenir(idE=1, idChercheur=1),
            Obtenir(idE=2, idChercheur=2)
        ]
        db.session.add_all(obtentions)
        db.session.commit()
    yield app


@pytest.fixture
def client(testapp):
    return testapp.test_client()
