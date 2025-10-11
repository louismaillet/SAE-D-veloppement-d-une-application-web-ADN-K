-- A faire une seul fois
INSERT INTO CHERCHEUR (idChercheur, nom, prenom, salaire_par_jour) VALUES (1, 'Dupont', 'Jean', 150.00);
INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, jour_avant_maintenance) VALUES (2, 'Plateforme B', 3, 80.00, 10);
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, status_, lieu, idChercheurPatron) VALUES (2, '2025-10-20', 15, 'prévue', 'Lyon', 1);


-- DOIT déclencher l'erreur
INSERT INTO APPARTENIR (id_campagne, idPlate) VALUES (2, 2);

INSERT INTO MAINTENANCE (idMaintenance, dateRealise, commentaire) VALUES (1, '2025-10-18', 'Maintenance avant campagne');
INSERT INTO NECESSITER (idMaintenance, idPlate) VALUES (1, 2);

select * from PLATEFORME;

-- DOIT réussir
INSERT INTO APPARTENIR (id_campagne, idPlate) VALUES (2, 2);

select * from PLATEFORME;