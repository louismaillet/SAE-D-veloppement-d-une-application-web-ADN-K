create table CHERCHEUR(
    idChercheur int,
    nom varchar(50),
    prenom varchar(50),
    salaire_par_jour DECIMAL(10,2),
    primary key (idChercheur)
);

create table PLATEFORME(
    idPlate int,
    nom varchar(50),
    nbPers int,
    cout_par_jour DECIMAL(15,2),
    maintenance int,
    primary key(idPlate)
);

create table HABILITATION(
    idH int,
    types varchar(100),
    primary key(idH)
);

create table POSSEDER(
    idChercheur int,
    idH int,
    primary key(idChercheur,idH)
);

create table REQUERIR(
    idH int,
    idPlate int,
    primary key(idH,idPlate)
);

create table CAMPAGNE(
    id_campagne int,
    date_debut DATE,
    duree_jour int,
    budget DECIMAL(15,2),
    status_ varchar(50),
    lieu varchar(50),
    idChercheurPatron int,
    primary key(id_campagne)
);

create table MOBILISER(
    idChercheur int,
    id_campagne int,
    primary key(idChercheur,id_campagne)
);

create table APPARTENIR(
    id_campagne int,
    idPlate int,
    primary key(id_campagne,idPlate)
);

create table ECHANTILLION(
    idE int,
    fichier_sequence varchar(100),
    id_campagne int,
    primary key(idE)
);

create table OBTENIR(
    idE int,
    idChercheur int,
    primary key(idE,idChercheur)
);

create table MAINTENANCE(
    idMaintenance int,
    datePlanifie DATE,
    dateRealise DATE,
    commentaire varchar(255),
    primary key(idMaintenance)
);

create table NECCESITER(
    idMaintenance int,
    idPlate int,
    primary key(idMaintenance,idPlate)
);

create table MATERIEL(
    idMat int,
    nomMat varchar(100),
    prix decimal(10,2),
    dureeJoure int, 
    primary key(idMat)
);

create table UTILISER(
    idMat int,
    id_campagne int,
    primary key(idMat,id_campagne)
);

create table DIRIGER(
    id_campagne int,
    idChercheur int,
    primary key(id_campagne,idChercheur)
);

CREATE TABLE BUDGET_MENSUEL(
    id_budget INT,
    mois INT CHECK (mois BETWEEN 1 AND 12),
    annee INT,
    montant_budget DECIMAL(15,2),
    PRIMARY KEY(id_budget),
    UNIQUE(mois, annee)
);

ALTER TABLE UTILISER ADD FOREIGN KEY(idMat) REFERENCES MATERIEL(idMat);
ALTER TABLE UTILISER ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE PLATEFORME ADD FOREIGN KEY(idH) REFERENCES HABILITATION(idH);
ALTER TABLE ECHANTILLION ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE OBTENIR ADD FOREIGN KEY(idE) REFERENCES ECHANTILLION(idE);
ALTER TABLE OBTENIR ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE POSSEDER ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE POSSEDER ADD FOREIGN KEY(idH) REFERENCES HABILITATION(idH);
ALTER TABLE REQUERIR ADD FOREIGN KEY(idH) REFERENCES HABILITATION(idH);
ALTER TABLE REQUERIR ADD FOREIGN KEY(idPlate) REFERENCES PLATEFORME(idPlate);
ALTER TABLE MOBILISER ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE MOBILISER ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE NECCESITER ADD FOREIGN KEY(idMaintenance) REFERENCES MAINTENANCE(idMaintenance);
ALTER TABLE NECCESITER ADD FOREIGN KEY(idPlate) REFERENCES PLATEFORME(idPlate);
ALTER TABLE DIRIGER ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE DIRIGER ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);


DELIMITER |
CREATE FUNCTION total_budget_mois(mois INT, annee INT)
RETURNS DECIMAL(20,2)
DETERMINISTIC
BEGIN
    DECLARE total DECIMAL(20,2);
    SELECT IFNULL(SUM(budget), 0) INTO total
    FROM CAMPAGNE
    WHERE MONTH(date_debut) = mois AND YEAR(date_debut) = annee;
    RETURN total;
END |
DELIMITER ;



delimiter |
CREATE TRIGGER ajoutCampagneArgent BEFORE INSERT ON CAMPAGNE FOR EACH ROW
BEGIN
    DECLARE montant DECIMAL(15,2);
    DECLARE total DECIMAL(20,2);
    declare mes varchar(255);
    SELECT montant_budget INTO montant FROM BUDGET_MENSUEL WHERE mois=MONTH(NEW.date_debut) AND annee=YEAR(NEW.date_debut);
    SELECT total_budget_mois(MONTH(NEW.date_debut), YEAR(NEW.date_debut)) INTO total;
    if total+new.budget>montant then
        set mes = concat ('nouvelle campagne impossible, vous dépassez le budget mensuel de ',(total+new.budget)-montant,'€');
        signal SQLSTATE '45000' set MESSAGE_TEXT = mes;
    end if;
END |
delimiter ;



delimiter |
CREATE TRIGGER updateCampagneArgent BEFORE UPDATE ON CAMPAGNE FOR EACH ROW
BEGIN
    DECLARE montant DECIMAL(15,2);
    DECLARE total DECIMAL(20,2);
    declare mes varchar(255);
    SELECT montant_budget INTO montant FROM BUDGET_MENSUEL WHERE mois=MONTH(NEW.date_debut) AND annee=YEAR(NEW.date_debut);
    SELECT SUM(budget) INTO total FROM CAMPAGNE WHERE MONTH(date_debut)=MONTH(NEW.date_debut) AND YEAR(date_debut)=YEAR(NEW.date_debut);
    if total+new.budget>montant then
        set mes = concat ('nouvelle campagne impossible, vous dépassez le budget mensuel de ',(total+new.budget)-montant,'€');
        signal SQLSTATE '45000' set MESSAGE_TEXT = mes;
    end if;
END |
delimiter ;


DELIMITER |
CREATE TRIGGER ajoutCoutChercheur BEFORE INSERT ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (select salaire_par_jour from CHERCHEUR where idChercheur=new.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=id_campagne;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER ajoutCoutPlate BEFORE INSERT ON CAMPAGNE FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (select cout_par_jour from PLATEFORME where idPlate=new.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER ajoutCoutMateriel BEFORE INSERT ON UTILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (CEIL((select duree_jour from CAMPAGNE where id_campagne=new.id_campagne)/(select dureeJoure from MATERIEL where idMat=new.idMat))
    *
    (select prix from MATERIEL where idMat=new.idMat))
    where id_campagne=new.id_campagne;
END |
DELIMITER ;


DELIMITER |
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
END |
DELIMITER ;






DELIMITER |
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
END |
DELIMITER ;

