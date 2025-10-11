create table CHERCHEUR(
    idChercheur int,
    nom varchar(50),
    prenom varchar(50),
    salaire_par_jour DECIMAL(10,2),
    primary key (idChercheur),
    UNIQUE(nom, prenom)
);

create table PLATEFORME(
    idPlate int,
    nom varchar(50),
    nbPers int,
    cout_par_jour DECIMAL(15,2),
    jour_avant_maintenance int,
    primary key(idPlate),
    UNIQUE(nom)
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
    budget DECIMAL(15,2) DEFAULT 0.0,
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

create table ECHANTILLON(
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
    dateRealise DATE,
    commentaire varchar(255),
    primary key(idMaintenance)
);

create table NECESSITER(
    idMaintenance int,
    idPlate int,
    primary key(idMaintenance,idPlate)
);

create table MATERIEL(
    idMat int,
    nomMat varchar(100),
    prix decimal(10,2),
    durabilite int, 
    primary key(idMat)
);

create table UTILISER(
    idMat int,
    id_campagne int,
    primary key(idMat,id_campagne)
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
ALTER TABLE ECHANTILLON ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE OBTENIR ADD FOREIGN KEY(idE) REFERENCES ECHANTILLON(idE);
ALTER TABLE OBTENIR ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE POSSEDER ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE POSSEDER ADD FOREIGN KEY(idH) REFERENCES HABILITATION(idH);
ALTER TABLE REQUERIR ADD FOREIGN KEY(idH) REFERENCES HABILITATION(idH);
ALTER TABLE REQUERIR ADD FOREIGN KEY(idPlate) REFERENCES PLATEFORME(idPlate);
ALTER TABLE MOBILISER ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE MOBILISER ADD FOREIGN KEY(idChercheur) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE NECESSITER ADD FOREIGN KEY(idMaintenance) REFERENCES MAINTENANCE(idMaintenance);
ALTER TABLE NECESSITER ADD FOREIGN KEY(idPlate) REFERENCES PLATEFORME(idPlate);
ALTER TABLE CAMPAGNE ADD FOREIGN KEY(idChercheurPatron) REFERENCES CHERCHEUR(idChercheur);
ALTER TABLE APPARTENIR ADD FOREIGN KEY(id_campagne) REFERENCES CAMPAGNE(id_campagne);
ALTER TABLE APPARTENIR ADD FOREIGN KEY(idPlate) REFERENCES PLATEFORME(idPlate);
