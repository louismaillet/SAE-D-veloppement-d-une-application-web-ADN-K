-- Insertion des chercheurs
INSERT INTO CHERCHEUR (idChercheur, nom, prenom, salaire_par_jour) VALUES 
(1, 'Dupont', 'Marie', 200.0),
(2, 'Martin', 'Pierre', 420.00),
(3, 'Durand', 'Sophie', 380.00),
(4, 'Bernard', 'Jean', 400.00),
(5, 'Moreau', 'Claire', 360.00);


-- Insertion d'une plateforme qui nécessite cette habilitation
INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, maintenance) VALUES 
(1, 'Plateforme Océanographique Alpha', 8, 2500.00, 30),
(2, 'Plateforme Océanographique Beta', 8, 500.00, 30);

-- Insertion d'une campagne utilisant cette plateforme
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, status_, lieu, idChercheurPatron) VALUES 
(1, '2025-10-15', 14, 'Planifiée', 'Foret Orléans', 2);

select budget,duree_jour from CAMPAGNE;
select cout_par_jour from PLATEFORME;

-- Association plateforme-campagne
INSERT INTO APPARTENIR (id_campagne, idPlate) VALUES 
(1, 1);

select budget,duree_jour from CAMPAGNE;
select salaire_par_jour from CHERCHEUR;

-- Mobilisation des chercheurs pour la campagne
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES 
(1, 1),
(2, 1),
(3, 1),
(4, 1);

select budget from CAMPAGNE;

UPDATE MOBILISER set idChercheur=5 where idChercheur=4;

select budget from CAMPAGNE;
select idPlate,cout_par_jour from PLATEFORME; 

UPDATE APPARTENIR set idPlate=2 where idPlate = 1;

select budget from CAMPAGNE;


-- Insertion de matériaux
INSERT INTO MATERIEL (idMat, nomMat, prix, durabilite) VALUES 
(1, 'Sonde CTD', 15000.00, 5),
(2, 'Carottier sédimentaire', 8500.00, 3),
(3, 'Filet à plancton', 1200.00, 7),
(4, 'Microscope portable', 4500.00, 14),
(5, 'Kit analyse chimique', 2800.00, 10);

-- Utilisation des matériaux dans la campagne
INSERT INTO UTILISER (idMat, id_campagne) VALUES 
(1, 1),
(2, 1),
(3, 1),
(4, 1),
(5, 1);

select duree_jour from CAMPAGNE;
select idMat,durabilite,prix from MATERIEL;

select budget from CAMPAGNE;

DELETE FROM UTILISER
WHERE idMat IN (1, 2, 3, 4, 5);

select budget from CAMPAGNE;

DELETE FROM MOBILISER
WHERE idChercheur IN (1, 2, 3, 4, 5);

select budget from CAMPAGNE;

insert into BUDGET_MENSUEL(id_budget, mois, annee,montant_budget) values
(1,10,2025,10000);

-- Mobilisation des chercheurs pour la campagne
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES 
(1, 1);

select budget from CAMPAGNE;

INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES 
(2, 1);

select budget from CAMPAGNE;




