from monApp.models import *
from monApp import db


def test_chercheur_repr(testapp):
    """Test la représentation string d'un chercheur"""
    with testapp.app_context():
        chercheur = db.session.get(Chercheur, 1)
        assert repr(chercheur) == "<Chercheur Dupont Marie (1)>"


def test_chercheur_is_admin(testapp):
    """Test la méthode is_admin"""
    with testapp.app_context():
        admin = db.session.get(Chercheur, 99)
        assert admin.is_admin() is True
        
        chercheur = db.session.get(Chercheur, 1)
        assert chercheur.is_admin() is False


def test_chercheur_get_id(testapp):
    """Test la méthode get_id pour Flask-Login"""
    with testapp.app_context():
        chercheur = db.session.get(Chercheur, 1)
        assert chercheur.get_id() == 'user1'


def test_chercheur_relationships(testapp):
    """Test les relations du chercheur"""
    with testapp.app_context():
        chercheur = db.session.get(Chercheur, 1)
        assert len(chercheur.posseder) == 2  # 2 habilitations
        assert len(chercheur.mobiliser) == 1  # 1 mobilisation
        assert len(chercheur.campagnes_dirigees) == 1  # 1 campagne dirigée


def test_plateforme_repr(testapp):
    """Test la représentation string d'une plateforme"""
    with testapp.app_context():
        plateforme = db.session.get(Plateforme, 1)
        assert repr(plateforme) == "<Plateforme Plateforme A (1)>"


def test_plateforme_relationships(testapp):
    """Test les relations de la plateforme"""
    with testapp.app_context():
        plateforme = db.session.get(Plateforme, 1)
        assert len(plateforme.appartenir) == 1  # 1 appartenance
        assert len(plateforme.requerir) == 1  # 1 requis


def test_habilitation_repr(testapp):
    """Test la représentation string d'une habilitation"""
    with testapp.app_context():
        habilitation = db.session.get(Habilitation, 1)
        assert repr(habilitation) == "<Habilitation Manipulation génétique niveau 1 (1)>"
        assert habilitation.types == 'Manipulation génétique niveau 1'


def test_habilitation_relationships(testapp):
    """Test les relations de l'habilitation"""
    with testapp.app_context():
        habilitation = db.session.get(Habilitation, 1)
        assert len(habilitation.posseder) == 1  # 1 possession (chercheur 1)
        assert len(habilitation.requerir) == 1  # 1 requis (plateforme 1)


def test_posseder_repr(testapp):
    """Test la représentation string d'une possession"""
    with testapp.app_context():
        posseder = db.session.get(Posseder, (1, 1))
        assert repr(posseder) == "<Posseder chercheur=1 habilitation=1>"


def test_posseder_relationships(testapp):
    """Test les relations de possession"""
    with testapp.app_context():
        posseder = db.session.get(Posseder, (1, 1))
        assert posseder.chercheur.nom == 'Dupont'
        assert posseder.habilitation.types == 'Manipulation génétique niveau 1'


def test_requerir_repr(testapp):
    """Test la représentation string d'un requis"""
    with testapp.app_context():
        requerir = db.session.get(Requerir, (1, 1))
        assert repr(requerir) == "<Requerir habilitation=1 plateforme=1>"


def test_requerir_relationships(testapp):
    """Test les relations de requis"""
    with testapp.app_context():
        requerir = db.session.get(Requerir, (1, 1))
        assert requerir.plateforme.nom == 'Plateforme A'
        assert requerir.habilitation.types == 'Manipulation génétique niveau 1'


def test_campagne_repr(testapp):
    """Test la représentation string d'une campagne"""
    with testapp.app_context():
        campagne = db.session.get(Campagne, 1)
        assert repr(campagne) == "<Campagne 1 nom=Campagne Test 1>"


def test_campagne_relationships(testapp):
    """Test les relations de la campagne"""
    with testapp.app_context():
        campagne = db.session.get(Campagne, 1)
        assert campagne.chercheur_patron.nom == 'Dupont'
        assert len(campagne.appartenir) == 1  # 1 plateforme
        assert len(campagne.mobiliser) == 1  # 1 mobilisation
        assert len(campagne.utiliser) == 1  # 1 utilisation matériel


def test_mobiliser_repr(testapp):
    """Test la représentation string d'une mobilisation"""
    with testapp.app_context():
        mobiliser = db.session.get(Mobiliser, (1, 1))
        assert repr(mobiliser) == "<Mobiliser chercheur=1 campagne=1>"


def test_mobiliser_relationships(testapp):
    """Test les relations de mobilisation"""
    with testapp.app_context():
        mobiliser = db.session.get(Mobiliser, (1, 1))
        assert mobiliser.chercheur.nom == 'Dupont'
        assert mobiliser.campagne.nom == 'Campagne Test 1'


def test_appartenir_repr(testapp):
    """Test la représentation string d'une appartenance"""
    with testapp.app_context():
        appartenir = db.session.get(Appartenir, (1, 1))
        assert repr(appartenir) == "<Appartenir campagne=1 plateforme=1>"


def test_appartenir_relationships(testapp):
    """Test les relations d'appartenance"""
    with testapp.app_context():
        appartenir = db.session.get(Appartenir, (1, 1))
        assert appartenir.campagne.nom == 'Campagne Test 1'
        assert appartenir.plateforme.nom == 'Plateforme A'


def test_echantillon_repr(testapp):
    """Test la représentation string d'un échantillon"""
    with testapp.app_context():
        echantillon = db.session.get(Echantillon, 1)
        assert repr(echantillon) == "<Echantillon 1>"


def test_echantillon_relationships(testapp):
    """Test les relations de l'échantillon"""
    with testapp.app_context():
        echantillon = db.session.get(Echantillon, 1)
        assert echantillon.campagne.nom == 'Campagne Test 1'
        assert len(echantillon.obtenir) == 1  # 1 obtention


def test_obtenir_repr(testapp):
    """Test la représentation string d'une obtention"""
    with testapp.app_context():
        obtenir = db.session.get(Obtenir, (1, 1))
        assert repr(obtenir) == "<Obtenir echantillon=1 chercheur=1>"


def test_obtenir_relationships(testapp):
    """Test les relations d'obtention"""
    with testapp.app_context():
        obtenir = db.session.get(Obtenir, (1, 1))
        assert obtenir.echantillon.nom == 'Échantillon A'
        assert obtenir.chercheur.nom == 'Dupont'


def test_materiel_repr(testapp):
    """Test la représentation string d'un matériel"""
    with testapp.app_context():
        materiel = db.session.get(Materiel, 1)
        assert repr(materiel) == "<Materiel Centrifugeuse (1)>"


def test_materiel_relationships(testapp):
    """Test les relations du matériel"""
    with testapp.app_context():
        materiel = db.session.get(Materiel, 1)
        assert len(materiel.utiliser) == 1  # 1 utilisation


def test_utiliser_repr(testapp):
    """Test la représentation string d'une utilisation"""
    with testapp.app_context():
        utiliser = db.session.get(Utiliser, (1, 1))
        assert repr(utiliser) == "<Utiliser materiel=1 campagne=1>"


def test_utiliser_relationships(testapp):
    """Test les relations d'utilisation"""
    with testapp.app_context():
        utiliser = db.session.get(Utiliser, (1, 1))
        assert utiliser.materiel.nomMat == 'Centrifugeuse'
        assert utiliser.campagne.nom == 'Campagne Test 1'


def test_chercheur_query_by_identifiant(testapp):
    """Test la recherche d'un chercheur par identifiant"""
    with testapp.app_context():
        chercheur = Chercheur.query.filter_by(identifiant='user1').first()
        assert chercheur is not None
        assert chercheur.nom == 'Dupont'
        assert chercheur.prenom == 'Marie'


def test_chercheur_query_by_role(testapp):
    """Test la recherche de chercheurs par rôle"""
    with testapp.app_context():
        chercheurs = Chercheur.query.filter_by(role='chercheur').all()
        assert len(chercheurs) == 2  # user1 et user2
        
        techniques = Chercheur.query.filter_by(role='technique').all()
        assert len(techniques) == 1
        
        admins = Chercheur.query.filter_by(role='admin').all()
        assert len(admins) == 1


def test_campagne_query_statut(testapp):
    """Test la recherche de campagnes par statut"""
    with testapp.app_context():
        validees = Campagne.query.filter_by(statut='Validee').all()
        assert len(validees) == 1
        assert validees[0].nom == 'Campagne Test 1'
        
        en_attente = Campagne.query.filter_by(statut='En attente').all()
        assert len(en_attente) == 1
        assert en_attente[0].nom == 'Campagne Test 2'


def test_plateforme_query_by_name(testapp):
    """Test la recherche de plateforme par nom"""
    with testapp.app_context():
        plateforme = Plateforme.query.filter_by(nom='Plateforme A').first()
        assert plateforme is not None
        assert plateforme.minNbPers == 1
        assert plateforme.jour_avant_maintenance == 69