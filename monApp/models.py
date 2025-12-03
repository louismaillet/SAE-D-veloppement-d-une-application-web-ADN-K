# Disable inconsistent-quotes warnings for this views module where both
# single and double quotes are used intentionally (French strings contain
# apostrophes which are easier to keep with double-quoted literals).
# pylint: disable=inconsistent-quotes
from sqlalchemy import event, DDL
from .app import db, login_manager
from flask_login import UserMixin


class Chercheur(db.Model, UserMixin):
    """ class chercheur"""
    __tablename__ = 'CHERCHEUR'

    idChercheur = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), nullable=False)
    prenom = db.Column(db.String(50), nullable=False)
    salaire_par_jour = db.Column(db.Numeric(10, 2))

    identifiant = db.Column(db.String(15), unique=True)
    mot_de_passe = db.Column(db.String(255))
    role = db.Column(db.String(20), default='user')

    posseder = db.relationship("Posseder", back_populates="chercheur")
    mobiliser = db.relationship("Mobiliser", back_populates="chercheur")
    obtenir = db.relationship("Obtenir", back_populates="chercheur")
    campagnes_dirigees = db.relationship("Campagne",
                                         back_populates="chercheur_patron")

    def get_id(self):
        return self.identifiant

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f"<Chercheur {self.nom} {self.prenom} ({self.idChercheur})>"


@login_manager.user_loader
def load_user(identifiant):
    """Retourne l'utilisateur correspondant à l'identifiant pour Flask-Login."""
    return Chercheur.query.filter_by(identifiant=identifiant).first()


class Plateforme(db.Model):
    """ class plateforme"""
    __tablename__ = 'PLATEFORME'

    idPlate = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(50), unique=True)
    minNbPers = db.Column(db.Integer)
    cout_par_jour = db.Column(db.Numeric(15, 2))
    jour_avant_maintenance = db.Column(db.Integer)

    appartenir = db.relationship("Appartenir", back_populates="plateforme")
    requerir = db.relationship("Requerir", back_populates="plateforme")
    necessiter = db.relationship("Necessiter", back_populates="plateforme")

    def __repr__(self):
        return f"<Plateforme {self.nom} ({self.idPlate})>"


class Habilitation(db.Model):
    """ class habilitation"""
    __tablename__ = 'HABILITATION'

    idH = db.Column(db.Integer, primary_key=True)
    types = db.Column(db.String(100))

    posseder = db.relationship("Posseder", back_populates="habilitation")
    requerir = db.relationship("Requerir", back_populates="habilitation")

    def __repr__(self):
        return f"<Habilitation {self.types} ({self.idH})>"


class Posseder(db.Model):
    """ class posseder"""
    __tablename__ = 'POSSEDER'

    idChercheur = db.Column(db.Integer,
                            db.ForeignKey('CHERCHEUR.idChercheur'),
                            primary_key=True)
    idH = db.Column(db.Integer,
                    db.ForeignKey('HABILITATION.idH'),
                    primary_key=True)

    chercheur = db.relationship("Chercheur", back_populates="posseder")
    habilitation = db.relationship("Habilitation", back_populates="posseder")

    def __repr__(self):
        return f"<Posseder chercheur={self.idChercheur} habilitation={self.idH}>"


class Requerir(db.Model):
    """ class requerir"""
    __tablename__ = 'REQUERIR'

    idH = db.Column(db.Integer,
                    db.ForeignKey('HABILITATION.idH'),
                    primary_key=True)
    idPlate = db.Column(db.Integer,
                        db.ForeignKey('PLATEFORME.idPlate'),
                        primary_key=True)

    habilitation = db.relationship("Habilitation", back_populates="requerir")
    plateforme = db.relationship("Plateforme", back_populates="requerir")

    def __repr__(self):
        return f"<Requerir habilitation={self.idH} plateforme={self.idPlate}>"


class Campagne(db.Model):
    """ class campagne"""
    __tablename__ = 'CAMPAGNE'

    id_campagne = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    date_debut = db.Column(db.Date)
    duree_jour = db.Column(db.Integer)
    budget = db.Column(db.Numeric(15, 2), default=0.0)
    statut = db.Column(db.String(50))
    idChercheurPatron = db.Column(db.Integer,
                                  db.ForeignKey('CHERCHEUR.idChercheur'))

    __table_args__ = (db.CheckConstraint("statut IN ('En attente', 'Validee')",
                                         name='chk_statut_valide'), )

    chercheur_patron = db.relationship("Chercheur",
                                       back_populates="campagnes_dirigees")
    appartenir = db.relationship("Appartenir", back_populates="campagne")
    echantillons = db.relationship("Echantillon", back_populates="campagne")
    utiliser = db.relationship("Utiliser", back_populates="campagne")
    mobiliser = db.relationship("Mobiliser", back_populates="campagne")

    def __repr__(self):
        return f"<Campagne {self.id_campagne} nom={self.nom}>"


class Mobiliser(db.Model):
    """ class mobiliser"""
    __tablename__ = 'MOBILISER'

    idChercheur = db.Column(db.Integer,
                            db.ForeignKey('CHERCHEUR.idChercheur'),
                            primary_key=True)
    id_campagne = db.Column(db.Integer,
                            db.ForeignKey('CAMPAGNE.id_campagne'),
                            primary_key=True)

    chercheur = db.relationship("Chercheur",
                                back_populates="mobiliser",
                                overlaps="campagnes,chercheurs")
    campagne = db.relationship("Campagne",
                               back_populates="mobiliser",
                               overlaps="campagnes,chercheurs")

    def __repr__(self):
        return f"<Mobiliser chercheur={self.idChercheur} campagne={self.id_campagne}>"


class Appartenir(db.Model):
    """ class appartenir"""
    __tablename__ = 'APPARTENIR'

    id_campagne = db.Column(db.Integer,
                            db.ForeignKey('CAMPAGNE.id_campagne'),
                            primary_key=True)
    idPlate = db.Column(db.Integer,
                        db.ForeignKey('PLATEFORME.idPlate'),
                        primary_key=True)

    campagne = db.relationship("Campagne", back_populates="appartenir")
    plateforme = db.relationship("Plateforme", back_populates="appartenir")

    def __repr__(self):
        return f"<Appartenir campagne={self.id_campagne} plateforme={self.idPlate}>"


class Echantillon(db.Model):
    """ class echantillon"""
    __tablename__ = 'ECHANTILLON'

    idE = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    nom_fichier_sequence = db.Column(db.String(100))
    id_campagne = db.Column(db.Integer, db.ForeignKey('CAMPAGNE.id_campagne'))

    campagne = db.relationship("Campagne", back_populates="echantillons")
    obtenir = db.relationship("Obtenir", back_populates="echantillon")

    def __repr__(self):
        return f"<Echantillon {self.idE}>"


class Obtenir(db.Model):
    """ class obtenir"""
    __tablename__ = 'OBTENIR'

    idE = db.Column(db.Integer,
                    db.ForeignKey('ECHANTILLON.idE'),
                    primary_key=True)
    idChercheur = db.Column(db.Integer,
                            db.ForeignKey('CHERCHEUR.idChercheur'),
                            primary_key=True)

    echantillon = db.relationship("Echantillon", back_populates="obtenir")
    chercheur = db.relationship("Chercheur", back_populates="obtenir")

    def __repr__(self):
        return f"<Obtenir echantillon={self.idE} chercheur={self.idChercheur}>"


class Maintenance(db.Model):
    """ class maintenance"""
    __tablename__ = 'MAINTENANCE'

    idMaintenance = db.Column(db.Integer, primary_key=True)
    dateRealise = db.Column(db.Date)
    commentaire = db.Column(db.String(255))

    necessiter = db.relationship("Necessiter", back_populates="maintenance")

    def __repr__(self):
        return f"<Maintenance {self.idMaintenance}>"


class Necessiter(db.Model):
    """ class necessiter"""
    __tablename__ = 'NECESSITER'

    idMaintenance = db.Column(db.Integer,
                              db.ForeignKey('MAINTENANCE.idMaintenance'),
                              primary_key=True)
    idPlate = db.Column(db.Integer,
                        db.ForeignKey('PLATEFORME.idPlate'),
                        primary_key=True)

    maintenance = db.relationship("Maintenance", back_populates="necessiter")
    plateforme = db.relationship("Plateforme", back_populates="necessiter")

    def __repr__(self):
        return f"<Necessiter maintenance={self.idMaintenance} plateforme={self.idPlate}>"


class Materiel(db.Model):
    """ class materiel"""
    __tablename__ = 'MATERIEL'

    idMat = db.Column(db.Integer, primary_key=True)
    nomMat = db.Column(db.String(100))
    prix = db.Column(db.Numeric(10, 2))
    durabilite = db.Column(db.Integer)

    utiliser = db.relationship("Utiliser", back_populates="materiel")

    def __repr__(self):
        return f"<Materiel {self.nomMat} ({self.idMat})>"


class Utiliser(db.Model):
    """ class utiliser"""
    __tablename__ = 'UTILISER'

    idMat = db.Column(db.Integer,
                      db.ForeignKey('MATERIEL.idMat'),
                      primary_key=True)
    id_campagne = db.Column(db.Integer,
                            db.ForeignKey('CAMPAGNE.id_campagne'),
                            primary_key=True)

    materiel = db.relationship("Materiel", back_populates="utiliser")
    campagne = db.relationship("Campagne", back_populates="utiliser")

    def __repr__(self):
        return f"<Utiliser materiel={self.idMat} campagne={self.id_campagne}>"


class BudgetMensuel(db.Model):
    """ class budget mensuel"""
    __tablename__ = 'BUDGET_MENSUEL'

    id_budget = db.Column(db.Integer, primary_key=True)
    mois = db.Column(db.Integer, db.CheckConstraint('mois BETWEEN 1 AND 12'))
    annee = db.Column(db.Integer)
    montant_budget = db.Column(db.Numeric(15, 2))

    def __repr__(self):
        return f"<BudgetMensuel {self.mois}/{self.annee} montant={self.montant_budget}>"


# DDL trigger creation for MySQL/MariaDB: create trigger after table creation
# * triggers gestion stock plats
trigger_insert_cout_plate = DDL('''
CREATE TRIGGER insertCoutPlate BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (select cout_par_jour from PLATEFORME where idPlate=new.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END ;''')

event.listen(Appartenir.__table__, 'after_create', trigger_insert_cout_plate)

trigger_update_cout_plate = DDL('''
CREATE TRIGGER updateCoutPlate BEFORE UPDATE ON APPARTENIR FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    (select cout_par_jour from PLATEFORME where idPlate=old.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne) 
    where id_campagne=old.id_campagne;
    UPDATE CAMPAGNE set budget=budget+
    (select cout_par_jour from PLATEFORME where idPlate=new.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END ;''')

event.listen(Appartenir.__table__, 'after_create', trigger_update_cout_plate)

trigger_insert_cout_chercheur = DDL('''
CREATE TRIGGER insertCoutChercheur BEFORE INSERT ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (select salaire_par_jour from CHERCHEUR where idChercheur=new.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END ;''')

event.listen(Mobiliser.__table__, 'after_create',
             trigger_insert_cout_chercheur)

trigger_update_cout_chercheur = DDL('''
CREATE TRIGGER updateCoutChercheur BEFORE UPDATE ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    (select salaire_par_jour from CHERCHEUR where idChercheur=old.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne) 
    where id_campagne=old.id_campagne;
    UPDATE CAMPAGNE set budget=budget+
    (select salaire_par_jour from CHERCHEUR where idChercheur=new.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END ;''')

event.listen(Mobiliser.__table__, 'after_create',
             trigger_update_cout_chercheur)

trigger_delete_cout_chercheur = DDL('''
CREATE TRIGGER deleteCoutChercheur BEFORE DELETE ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    (select salaire_par_jour from CHERCHEUR where idChercheur=old.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne) 
    where id_campagne=old.id_campagne;
END ;''')

event.listen(Mobiliser.__table__, 'after_create',
             trigger_delete_cout_chercheur)

trigger_insert_cout_materiel = DDL('''
CREATE TRIGGER insertCoutMateriel BEFORE INSERT ON UTILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    CEIL(
        (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne)
        /
        (select durabilite from MATERIEL where idMat=new.idMat)
    )
    *
    (select prix from MATERIEL where idMat=new.idMat)
    where id_campagne=new.id_campagne;
END ;''')

event.listen(Utiliser.__table__, 'after_create', trigger_insert_cout_materiel)

trigger_update_cout_materiel = DDL('''
CREATE TRIGGER deleteCoutMateriel BEFORE DELETE ON UTILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    CEIL(
        (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne)
        /
        (select durabilite from MATERIEL where idMat=old.idMat)
    )
    *
    (select prix from MATERIEL where idMat=old.idMat)
    where id_campagne=old.id_campagne;
END ;''')

event.listen(Utiliser.__table__, 'after_create', trigger_update_cout_materiel)

trigger_insert_cout_campagne = DDL('''
CREATE TRIGGER insertCampagneArgent BEFORE UPDATE ON CAMPAGNE FOR EACH ROW
BEGIN
    DECLARE budget_mois DECIMAL(15,2);
    DECLARE budget_utilise DECIMAL(15,2);
    DECLARE budget_total DECIMAL(15,2);
    DECLARE mes VARCHAR(255);
    
    SELECT montant_budget INTO budget_mois FROM BUDGET_MENSUEL 
    WHERE mois=MONTH(NEW.date_debut) AND annee=YEAR(NEW.date_debut);
    
    SELECT COALESCE(SUM(budget), 0) INTO budget_utilise 
    FROM CAMPAGNE 
    WHERE MONTH(date_debut) = MONTH(NEW.date_debut) 
    AND YEAR(date_debut) = YEAR(NEW.date_debut)
    AND id_campagne != NEW.id_campagne
    AND statut != 'En attente';
    
    IF NEW.statut != 'En attente' THEN
        SET budget_total = budget_utilise + NEW.budget;
    ELSE
        SET budget_total = budget_utilise;
    END IF;
    
    IF budget_total > budget_mois THEN
        SET mes = CONCAT('Ajout impossible, vous dépassez le budget mensuel global de ', 
                        budget_total - budget_mois, '€ (budget utilisé: ', budget_utilise, 
                        '€ + cette campagne: ', NEW.budget, '€ = ', budget_total, 
                        '€ > budget alloué: ', budget_mois, '€)');
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = mes;
    END IF;
END ;''')

event.listen(Campagne.__table__, 'after_create', trigger_insert_cout_campagne)

trigger_check_mobilisation_unique = DDL('''
CREATE TRIGGER checkMobilisationUnique
BEFORE INSERT ON MOBILISER
FOR EACH ROW
BEGIN
    DECLARE dateDebutNew DATE;
    DECLARE dureeNew INT;
    DECLARE dateFinNew DATE;                                                               
    DECLARE conflit INT DEFAULT 0;

    SELECT date_debut, duree_jour INTO dateDebutNew, dureeNew FROM CAMPAGNE 
    WHERE id_campagne = NEW.id_campagne;

    SET dateFinNew = DATE_ADD(dateDebutNew, INTERVAL (dureeNew-1) DAY);
    
    SELECT COUNT(*) INTO conflit FROM MOBILISER M JOIN CAMPAGNE C ON M.id_campagne = C.id_campagne
    WHERE M.idChercheur = NEW.idChercheur
      AND (
            dateDebutNew <= DATE_ADD(C.date_debut, INTERVAL (C.duree_jour-1) DAY)
            AND dateFinNew >= C.date_debut
          );

    IF conflit > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ce chercheur est déjà mobilisé sur une autre campagne pendant cette période !';
    END IF;
END ;''')

event.listen(Mobiliser.__table__, 'after_create',
             trigger_check_mobilisation_unique)

trigger_habilitation_mobiliser = DDL('''
CREATE TRIGGER verif_habilitation_mobiliser BEFORE INSERT ON MOBILISER FOR EACH ROW
BEGIN
    IF NOT EXISTS (
        SELECT *
        FROM APPARTENIR natural join REQUERIR natural join POSSEDER 
        WHERE id_campagne = new.id_campagne
          AND idChercheur = new.idChercheur
    ) THEN SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur : le chercheur doit avoir au moins une habilitation requise pour travailler sur cette campagne.';
    END IF;
END ;''')

event.listen(Mobiliser.__table__, 'after_create',
             trigger_habilitation_mobiliser)

trigger_check_maintenance_before_campagne = DDL('''
CREATE TRIGGER checkMaintenanceAvantCampagne BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    if (select jour_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate) < (select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) then
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La plateforme n a pas assez de temps avant la prochaine maintenance pour cette campagne !, Veuillez prévoir une maintenance avant de lancer cette campagne';
    end if;
    UPDATE PLATEFORME set jour_avant_maintenance=jour_avant_maintenance-(select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) where idPlate=NEW.idPlate;
END ;''')

event.listen(Appartenir.__table__, 'after_create',
             trigger_check_maintenance_before_campagne)

trigger_ajout_maintenance = DDL('''
CREATE TRIGGER ajoutMaintenance AFTER INSERT ON NECESSITER FOR EACH ROW
BEGIN
    UPDATE PLATEFORME set jour_avant_maintenance=(select jour_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate)+FLOOR(75 + (RAND() * (100 - 75 + 1))) where idPlate=NEW.idPlate;
END ;''')

event.listen(Necessiter.__table__, 'after_create', trigger_ajout_maintenance)

trigger_verif_chevauchement_plateforme_insert = DDL('''
CREATE TRIGGER verif_chevauchement_plateforme_insert BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    DECLARE v_date_debut DATE;
    DECLARE v_date_fin DATE;
    
    -- Récupérer les infos de la nouvelle campagne
    SELECT date_debut, DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
    INTO v_date_debut, v_date_fin
    FROM CAMPAGNE
    WHERE id_campagne = NEW.id_campagne;
    
    -- Vérifier s'il existe un conflit
    IF EXISTS (
        SELECT * FROM APPARTENIR natural join CAMPAGNE 
        WHERE idPlate = new.idPlate AND id_campagne != new.id_campagne AND NOT (
              v_date_fin < date_debut 
              OR 
              v_date_debut > DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
          )
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur : La plateforme est déjà mobilisée sur cette période';
    END IF;
END ;''')

event.listen(Appartenir.__table__, 'after_create',
             trigger_verif_chevauchement_plateforme_insert)

trigger_verif_chevauchement_plateforme_update = DDL('''
CREATE TRIGGER verif_chevauchement_plateforme_update BEFORE UPDATE ON APPARTENIR FOR EACH ROW
BEGIN
    DECLARE v_date_debut DATE;
    DECLARE v_date_fin DATE;
    
    -- Récupérer les infos de la nouvelle campagne
    SELECT date_debut, DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
    INTO v_date_debut, v_date_fin
    FROM CAMPAGNE
    WHERE id_campagne = NEW.id_campagne;
    
    -- Vérifier s'il existe un conflit
    IF EXISTS (
        SELECT * FROM APPARTENIR natural join CAMPAGNE 
        WHERE idPlate = new.idPlate AND id_campagne != new.id_campagne AND NOT (
              v_date_fin < date_debut 
              OR 
              v_date_debut > DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
          )
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur : La plateforme est déjà mobilisée sur cette période';
    END IF;
END ;''')

event.listen(Appartenir.__table__, 'after_create',
             trigger_verif_chevauchement_plateforme_update)

trigger_verif_minNbPers_campagne_update = DDL('''
CREATE TRIGGER verif_minNbPers_campagne_update BEFORE UPDATE ON CAMPAGNE FOR EACH ROW
BEGIN
    IF (SELECT STATUT FROM CAMPAGNE WHERE id_campagne = NEW.id_campagne) = 'Validee' THEN
        IF (SELECT COUNT(*) FROM MOBILISER WHERE id_campagne = NEW.id_campagne) < (SELECT minNbPers FROM PLATEFORME WHERE idPlate = (SELECT idPlate FROM APPARTENIR WHERE id_campagne = NEW.id_campagne)) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Erreur : Le nombre de chercheurs mobilisés à la campagne ne respecte pas le minimum requis de personnel pour travailler sur la plateforme.';
        END IF;
    END IF;
END ;''')

event.listen(Campagne.__table__, 'after_create',
             trigger_verif_minNbPers_campagne_update)
