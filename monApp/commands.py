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

@app.cli.command()
def syncdb():
    '''Creates all missing tables. '''
    db.create_all()
    lg.warning('Database synchronized!')