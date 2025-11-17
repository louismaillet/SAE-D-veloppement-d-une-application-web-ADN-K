from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from .app import db

class Chercheur(db.Model):
    __tablename__ = 'CHERCHEUR'

    idChercheur = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    prenom = db.Column(db.String(50), nullable=False)
    salaire_par_jour = db.Column(db.Numeric(10, 2))

    posseder = db.relationship("Posseder", back_populates="chercheur")
    mobiliser = db.relationship("Mobiliser", back_populates="chercheur")
    obtenir = db.relationship("Obtenir", back_populates="chercheur")
    campagnes_dirigees = db.relationship("Campagne", back_populates="chercheur_patron")
    campagnes = db.relationship("Campagne", secondary="MOBILISER", back_populates="chercheurs")

    def __repr__(self):
        return f"<Chercheur {self.nom} {self.prenom} ({self.idChercheur})>"


class Plateforme(db.Model):
    __tablename__ = 'PLATEFORME'

    idPlate = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), unique=True)
    nbPers = db.Column(db.Integer)
    cout_par_jour = db.Column(db.Numeric(15, 2))
    jour_avant_maintenance = db.Column(db.Integer)

    appartenir = db.relationship("Appartenir", back_populates="plateforme")
    requerir = db.relationship("Requerir", back_populates="plateforme")
    necessiter = db.relationship("Necessiter", back_populates="plateforme")

    def __repr__(self):
        return f"<Plateforme {self.nom} ({self.idPlate})>"


class Habilitation(db.Model):
    __tablename__ = 'HABILITATION'

    idH = db.Column(db.Integer, primary_key=True)
    types = db.Column(db.String(100))

    posseder = db.relationship("Posseder", back_populates="habilitation")
    requerir = db.relationship("Requerir", back_populates="habilitation")

    def __repr__(self):
        return f"<Habilitation {self.types} ({self.idH})>"


class Posseder(db.Model):
    __tablename__ = 'POSSEDER'

    idChercheur = db.Column(db.Integer, db.ForeignKey('CHERCHEUR.idChercheur'), primary_key=True)
    idH = db.Column(db.Integer, db.ForeignKey('HABILITATION.idH'), primary_key=True)

    chercheur = db.relationship("Chercheur", back_populates="posseder")
    habilitation = db.relationship("Habilitation", back_populates="posseder")

    def __repr__(self):
        return f"<Posseder chercheur={self.idChercheur} habilitation={self.idH}>"


class Requerir(db.Model):
    __tablename__ = 'REQUERIR'

    idH = db.Column(db.Integer, db.ForeignKey('HABILITATION.idH'), primary_key=True)
    idPlate = db.Column(db.Integer, db.ForeignKey('PLATEFORME.idPlate'), primary_key=True)

    habilitation = db.relationship("Habilitation", back_populates="requerir")
    plateforme = db.relationship("Plateforme", back_populates="requerir")

    def __repr__(self):
        return f"<Requerir habilitation={self.idH} plateforme={self.idPlate}>"


class Campagne(db.Model):
    __tablename__ = 'CAMPAGNE'

    id_campagne = db.Column(db.Integer, primary_key=True)
    date_debut = db.Column(db.Date)
    duree_jour = db.Column(db.Integer)
    budget = db.Column(db.Numeric(15, 2), default=0.0)
    status_ = db.Column(db.String(50))
    lieu = db.Column(db.String(50))
    idChercheurPatron = db.Column(db.Integer, db.ForeignKey('CHERCHEUR.idChercheur'))

    chercheur_patron = db.relationship("Chercheur", back_populates="campagnes_dirigees")
    mobiliser = db.relationship("Mobiliser", back_populates="campagne")
    appartenir = db.relationship("Appartenir", back_populates="campagne")
    echantillons = db.relationship("Echantillon", back_populates="campagne")
    utiliser = db.relationship("Utiliser", back_populates="campagne")
    chercheurs = db.relationship("Chercheur", secondary="MOBILISER", back_populates="campagnes")

    def __repr__(self):
        return f"<Campagne {self.id_campagne} lieu={self.lieu}>"


class Mobiliser(db.Model):
    __tablename__ = 'MOBILISER'

    idChercheur = db.Column(db.Integer, db.ForeignKey('CHERCHEUR.idChercheur'), primary_key=True)
    id_campagne = db.Column(db.Integer, db.ForeignKey('CAMPAGNE.id_campagne'), primary_key=True)

    chercheur = db.relationship("Chercheur", back_populates="mobiliser")
    campagne = db.relationship("Campagne", back_populates="mobiliser")

    def __repr__(self):
        return f"<Mobiliser chercheur={self.idChercheur} campagne={self.id_campagne}>"


class Appartenir(db.Model):
    __tablename__ = 'APPARTENIR'

    id_campagne = db.Column(db.Integer, db.ForeignKey('CAMPAGNE.id_campagne'), primary_key=True)
    idPlate = db.Column(db.Integer, db.ForeignKey('PLATEFORME.idPlate'), primary_key=True)

    campagne = db.relationship("Campagne", back_populates="appartenir")
    plateforme = db.relationship("Plateforme", back_populates="appartenir")

    def __repr__(self):
        return f"<Appartenir campagne={self.id_campagne} plateforme={self.idPlate}>"


class Echantillon(db.Model):
    __tablename__ = 'ECHANTILLON'

    idE = db.Column(db.Integer, primary_key=True)
    fichier_sequence = db.Column(db.String(100))
    id_campagne = db.Column(db.Integer, db.ForeignKey('CAMPAGNE.id_campagne'))

    campagne = db.relationship("Campagne", back_populates="echantillons")
    obtenir = db.relationship("Obtenir", back_populates="echantillon")

    def __repr__(self):
        return f"<Echantillon {self.idE}>"


class Obtenir(db.Model):
    __tablename__ = 'OBTENIR'

    idE = db.Column(db.Integer, db.ForeignKey('ECHANTILLON.idE'), primary_key=True)
    idChercheur = db.Column(db.Integer, db.ForeignKey('CHERCHEUR.idChercheur'), primary_key=True)

    echantillon = db.relationship("Echantillon", back_populates="obtenir")
    chercheur = db.relationship("Chercheur", back_populates="obtenir")

    def __repr__(self):
        return f"<Obtenir echantillon={self.idE} chercheur={self.idChercheur}>"


class Maintenance(db.Model):
    __tablename__ = 'MAINTENANCE'

    idMaintenance = db.Column(db.Integer, primary_key=True)
    dateRealise = db.Column(db.Date)
    commentaire = db.Column(db.String(255))

    necessiter = db.relationship("Necessiter", back_populates="maintenance")

    def __repr__(self):
        return f"<Maintenance {self.idMaintenance}>"


class Necessiter(db.Model):
    __tablename__ = 'NECESSITER'

    idMaintenance = db.Column(db.Integer, db.ForeignKey('MAINTENANCE.idMaintenance'), primary_key=True)
    idPlate = db.Column(db.Integer, db.ForeignKey('PLATEFORME.idPlate'), primary_key=True)

    maintenance = db.relationship("Maintenance", back_populates="necessiter")
    plateforme = db.relationship("Plateforme", back_populates="necessiter")

    def __repr__(self):
        return f"<Necessiter maintenance={self.idMaintenance} plateforme={self.idPlate}>"


class Materiel(db.Model):
    __tablename__ = 'MATERIEL'

    idMat = db.Column(db.Integer, primary_key=True)
    nomMat = db.Column(db.String(100))
    prix = db.Column(db.Numeric(10, 2))
    durabilite = db.Column(db.Integer)

    utiliser = db.relationship("Utiliser", back_populates="materiel")

    def __repr__(self):
        return f"<Materiel {self.nomMat} ({self.idMat})>"


class Utiliser(db.Model):
    __tablename__ = 'UTILISER'

    idMat = db.Column(db.Integer, db.ForeignKey('MATERIEL.idMat'), primary_key=True)
    id_campagne = db.Column(db.Integer, db.ForeignKey('CAMPAGNE.id_campagne'), primary_key=True)

    materiel = db.relationship("Materiel", back_populates="utiliser")
    campagne = db.relationship("Campagne", back_populates="utiliser")

    def __repr__(self):
        return f"<Utiliser materiel={self.idMat} campagne={self.id_campagne}>"


class BudgetMensuel(db.Model):
    __tablename__ = 'BUDGET_MENSUEL'

    id_budget = db.Column(db.Integer, primary_key=True)
    mois = db.Column(db.Integer, db.CheckConstraint('mois BETWEEN 1 AND 12'))
    annee = db.Column(db.Integer)
    montant_budget = db.Column(db.Numeric(15, 2))

    def __repr__(self):
        return f"<BudgetMensuel {self.mois}/{self.annee} montant={self.montant_budget}>"
