from .app import db
from flask_login import UserMixin
from .app import login_manager

# association table for many-to-many Chercheur <-> Habilitation
posseder_table = db.Table(
    'posseder',
    db.Column('idChercheur', db.Integer, db.ForeignKey('chercheur.idC'), primary_key=True),
    db.Column('idH', db.Integer, db.ForeignKey('habilitation.idH'), primary_key=True)
)


class Chercheur(db.Model):
    __tablename__ = 'chercheur'
    idC = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    prenom = db.Column(db.String(100))
    salaire_par_jour = db.Column(db.Float)
    __table_args__ = (db.UniqueConstraint('nom', 'prenom'),)

    # relation many-to-many vers Habilitation
    habilitations = db.relationship(
        'Habilitation', secondary=posseder_table,
        backref=db.backref('chercheurs', lazy='dynamic')
    )

    def __init__(self, nom, prenom, salaire_par_jour):
        self.nom = nom
        self.prenom = prenom
        self.salaire_par_jour = salaire_par_jour

    def __repr__(self):
        return "<Chercheur (%d) %s %s>" % (self.idC, self.nom, self.prenom)


class Habilitation(db.Model):
    __tablename__ = 'habilitation'
    idH = db.Column(db.Integer, primary_key=True)
    types = db.Column(db.String(100))

    def __init__(self, types):
        self.types = types

    def __repr__(self):
        return "<Habilitation (%d) %s>" % (self.idH, self.types)


class User(db.Model, UserMixin):
    Login = db.Column(db.String(50), primary_key=True)
    Password = db.Column(db.String(64))
    # map the Python attribute `role` to the DB column named 'Role'
    role = db.Column('Role', db.Enum('chercheur', 'directeur', 'technique', 'administratif', name='role'))

    def get_id(self):
        return self.Login


@login_manager.user_loader
def load_user(username):
    return User.query.get(username)