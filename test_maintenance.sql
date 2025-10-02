-- A faire une seul fois

INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, maintenance) VALUES (2, 'Plateforme B', 3, 80.00, 10);
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idChercheurPatron) VALUES (2, '2025-10-20', 5, 500.00, 'prévue', 'Lyon', 1);


-- DOIT déclencher l'erreur
INSERT INTO APPARTENIR (id_campagne, idPlate) VALUES (2, 2);