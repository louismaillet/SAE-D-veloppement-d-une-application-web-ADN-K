import click
import logging as lg
from .app import app, db


@app.cli.command()
@click.argument('filename')
def loaddb(filename):
    """Creates the tables and populates them with data (Habilitation + Chercheur).

    Expected YAML format:
    - nom: Dupont
      prenom: Marie
      salaire_par_jour: 450.0
      habilitations:
        - "Manipulation génétique niveau 1"
        - "PCR et séquençage"
    """
    # création de toutes les tables
    db.drop_all()
    db.create_all()

    # chargement de notre jeu de données
    import yaml
    with open(filename, 'r') as file:
        data = yaml.safe_load(file)

    # import des modèles
    from .models import Chercheur, Habilitation

    # première passe : création des habilitations uniques
    habilitations_map = {}
    for item in data:
        for h in item.get('habilitations', []):
            if h not in habilitations_map:
                obj = Habilitation(types=h)
                db.session.add(obj)
                habilitations_map[h] = obj
    db.session.commit()

    # deuxième passe : création des chercheurs et liaison à toutes les habilitations listées
    for item in data:
        nom = item.get('nom')
        prenom = item.get('prenom')
        salaire = item.get('salaire_par_jour', 0.0)

        chercheur = Chercheur(nom=nom, prenom=prenom, salaire_par_jour=salaire)
        db.session.add(chercheur)
        db.session.flush()  # pour obtenir l'id si nécessaire

        # lier toutes les habilitations listées
        habil_list = item.get('habilitations', [])
        for h_name in habil_list:
            h_obj = Habilitation.query.filter_by(types=h_name).first()
            if h_obj and h_obj not in chercheur.habilitations:
                chercheur.habilitations.append(h_obj)

    db.session.commit()
    lg.warning('Database initialized with Habilitation and Chercheur!')

@app.cli.command()
@click.argument('login')
@click.argument('pwd')
@click.argument('role')
def newuser (login, pwd, role):
    '''Adds a new User (default role: chercheur)'''
    from . models import User
    from hashlib import sha256
    m = sha256()
    m.update(pwd.encode())
    unUser = User(Login=login, Password=m.hexdigest(), role=role)
    db.session.add(unUser)
    db.session.commit()
    lg.warning('User ' + login + ' created with role ' + role + '!')

@app.cli.command()
@click.argument('login')
@click.argument('pwd')
def newpassword (login, pwd):
    '''Change the password of an existing User'''
    from . models import User
    from hashlib import sha256
    m = sha256()
    m.update(pwd.encode())
    user = User.query.get(login)
    if user is None:
        lg.warning('User ' + login + ' does not exist!')
        return
    user.Password = m.hexdigest()
    db.session.commit()
    lg.warning('User ' + login + ' password updated!')