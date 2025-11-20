import click
import logging as lg
from .app import app, db

@app.cli.command()
@click.argument('filename')
def loaddb(filename):
    """Creates the tables and populates them with data from a YAML file.

    Expected YAML keys: context, categories, plats, clients,
    commandes, menus, contenir, appartenir_plats, appartenir_menus, avis, definir_stock
    """

    import yaml
    from datetime import datetime

    # création de toutes les tables
    db.drop_all()
    db.create_all()

    # chargement du YAML
    with open(filename, 'r', encoding='utf-8') as file:
        data = yaml.safe_load(file)

    # import des modèles locaux
    from .models import (
        Chercheur,
        Plateforme,
        Habilitation,
        Posseder,
        Requerir,
        Campagne,
        Mobiliser,
        Appartenir,
        Echantillon,
        Obtenir,
        Maintenance,
        Necessiter,
        Materiel,
        Utiliser,
        BudgetMensuel
    )

    # helpers pour parsing date/time
    def parse_date(s):
        if s is None:
            return None
        if isinstance(s, datetime):
            return s.date()
        try:
            return datetime.strptime(s, '%Y-%m-%d').date()
        except Exception:
            return None

    def parse_time(s):
        if s is None:
            return None
        if isinstance(s, datetime):
            return s.time()
        try:
            return datetime.strptime(s, '%H:%M:%S').time()
        except Exception:
            return None
        
    # mapping from YAML keys to model constructor kwargs for each section
    mapping = {
        'HABILITATION': (Habilitation, {'id_habilitation': 'idH', 'nom': 'types'}),
        'CHERCHEUR': (Chercheur, {'id_chercheur': 'idChercheur', 'nom': 'nom', 'prenom': 'prenom', 'salaire_par_jour': 'salaire_par_jour', 'tarif_horaire': 'salaire_par_jour'}),
        'PLATEFORME': (Plateforme, {'id_plateforme': 'idPlate', 'nom': 'nom', 'stock': 'nbPers', 'nbPers': 'nbPers', 'cout_par_jour': 'cout_par_jour', 'jour_avant_maintenance': 'jour_avant_maintenance'}),
        'POSSEDER': (Posseder, {'id_chercheur': 'idChercheur', 'id_habilitation': 'idH'}),
        'REQUERIR': (Requerir, {'id_habilitation': 'idH', 'id_plateforme': 'idPlate'}),
        'CAMPAGNE': (Campagne, {'id_campagne': 'id_campagne', 'date_debut': 'date_debut', 'duree_jour': 'duree_jour', 'budget': 'budget', 'status': 'status_', 'status_': 'status_', 'lieu': 'lieu', 'id_chercheur_responsable': 'idChercheurPatron'}),
        'MOBILISER': (Mobiliser, {'id_chercheur': 'idChercheur', 'id_campagne': 'id_campagne'}),
        'APPARTENIR': (Appartenir, {'id_campagne': 'id_campagne', 'id_plateforme': 'idPlate'}),
        'ECHANTILLON': (Echantillon, {'id_echantillon': 'idE', 'fichier_sequence': 'fichier_sequence', 'id_campagne': 'id_campagne'}),
        'OBTENIR': (Obtenir, {'id_echantillon': 'idE', 'id_chercheur': 'idChercheur'}),
        'MAINTENANCE': (Maintenance, {'id_maintenance': 'idMaintenance', 'dateRealise': 'dateRealise', 'commentaire': 'commentaire'}),
        'NECESSITER': (Necessiter, {'id_maintenance': 'idMaintenance', 'id_plateforme': 'idPlate'}),
        'MATERIEL': (Materiel, {'id_materiel': 'idMat', 'nom': 'nomMat', 'prix': 'prix', 'durabilite': 'durabilite'}),
        'UTILISER': (Utiliser, {'id_materiel': 'idMat', 'id_campagne': 'id_campagne'}),
        'BUDGET_MENSUEL': (BudgetMensuel, {'id_budget': 'id_budget', 'mois': 'mois', 'annee': 'annee', 'montant': 'montant_budget', 'montant_budget': 'montant_budget'}),
    }

    # insert table-by-table (explicit loops) using db.session.merge to upsert
    # HABILITATION
    for entry in data.get('HABILITATION', []) or []:
        obj = Habilitation(
            idH=entry.get('id_habilitation'),
            types=entry.get('nom')
        )
        db.session.merge(obj)
    db.session.commit()

    # CHERCHEUR
    for entry in data.get('CHERCHEUR', []) or []:
        obj = Chercheur(
            idChercheur=entry.get('id_chercheur'),
            nom=entry.get('nom'),
            prenom=entry.get('prenom', ''),
            salaire_par_jour=entry.get('salaire_par_jour', entry.get('tarif_horaire'))
        )
        db.session.merge(obj)
    db.session.commit()

    # PLATEFORME
    for entry in data.get('PLATEFORME', []) or []:
        obj = Plateforme(
            idPlate=entry.get('id_plateforme'),
            nom=entry.get('nom'),
            nbPers=entry.get('nbPers', entry.get('stock')),
            cout_par_jour=entry.get('cout_par_jour'),
            jour_avant_maintenance=entry.get('jour_avant_maintenance')
        )
        db.session.merge(obj)
    db.session.commit()

    # REQUERIR
    for entry in data.get('REQUERIR', []) or []:
        obj = Requerir(
            idH=entry.get('id_habilitation'),
            idPlate=entry.get('id_plateforme')
        )
        db.session.merge(obj)
    db.session.commit()

    # POSSEDER
    for entry in data.get('POSSEDER', []) or []:
        obj = Posseder(
            idChercheur=entry.get('id_chercheur'),
            idH=entry.get('id_habilitation')
        )
        db.session.merge(obj)
    db.session.commit()

    # CAMPAGNE
    for entry in data.get('CAMPAGNE', []) or []:
        obj = Campagne(
            id_campagne=entry.get('id_campagne'),
            date_debut=parse_date(entry.get('date_debut')),
            duree_jour=entry.get('duree_jour'),
            budget=entry.get('budget'),
            status_=entry.get('status', entry.get('status_')),
            lieu=entry.get('lieu'),
            idChercheurPatron=entry.get('id_chercheur_responsable'),
            latitude=entry.get('latitude'), # Ajout de la latitude
            longitude=entry.get('longitude') # Ajout de la longitude
        )
        db.session.merge(obj)
    db.session.commit()
    
    # APPARTENIR
    for entry in data.get('APPARTENIR', []) or []:
        obj = Appartenir(
            id_campagne=entry.get('id_campagne'),
            idPlate=entry.get('id_plateforme')
        )
        db.session.merge(obj)
    db.session.commit()

    # MOBILISER
    for entry in data.get('MOBILISER', []) or []:
        obj = Mobiliser(
            idChercheur=entry.get('id_chercheur'),
            id_campagne=entry.get('id_campagne')
        )
        db.session.merge(obj)
    db.session.commit()

    # ECHANTILLON
    for entry in data.get('ECHANTILLON', []) or []:
        obj = Echantillon(
            idE=entry.get('id_echantillon'),
            fichier_sequence=entry.get('fichier_sequence'),
            id_campagne=entry.get('id_campagne')
        )
        db.session.merge(obj)
    db.session.commit()

    # OBTENIR
    for entry in data.get('OBTENIR', []) or []:
        obj = Obtenir(
            idE=entry.get('id_echantillon'),
            idChercheur=entry.get('id_chercheur')
        )
        db.session.merge(obj)
    db.session.commit()

    # MAINTENANCE
    for entry in data.get('MAINTENANCE', []) or []:
        obj = Maintenance(
            idMaintenance=entry.get('id_maintenance'),
            dateRealise=parse_date(entry.get('dateRealise')),
            commentaire=entry.get('commentaire')
        )
        db.session.merge(obj)
    db.session.commit()

    # NECESSITER
    for entry in data.get('NECESSITER', []) or []:
        obj = Necessiter(
            idMaintenance=entry.get('id_maintenance'),
            idPlate=entry.get('id_plateforme')
        )
        db.session.merge(obj)
    db.session.commit()

    # MATERIEL
    for entry in data.get('MATERIEL', []) or []:
        obj = Materiel(
            idMat=entry.get('id_materiel'),
            nomMat=entry.get('nom'),
            prix=entry.get('prix'),
            durabilite=entry.get('durabilite')
        )
        db.session.merge(obj)
    db.session.commit()

    # UTILISER
    for entry in data.get('UTILISER', []) or []:
        obj = Utiliser(
            idMat=entry.get('id_materiel'),
            id_campagne=entry.get('id_campagne')
        )
        db.session.merge(obj)
    db.session.commit()

    # BUDGET_MENSUEL
    for entry in data.get('BUDGET_MENSUEL', []) or []:
        obj = BudgetMensuel(
            id_budget=entry.get('id_budget'),
            mois=entry.get('mois'),
            annee=entry.get('annee'),
            montant_budget=entry.get('montant', entry.get('montant_budget'))
        )
        db.session.merge(obj)
    db.session.commit()
    

@app.cli.command()
def syncdb():
    '''Creates all missing tables. '''
    db.create_all()
    lg.warning('Database synchronized!')