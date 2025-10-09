INSERT INTO CHERCHEUR VALUES (1, 'Dupont', 'Jean', 200.00);

INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, jour_avant_maintenance) VALUES (1, 'Plateforme A', 3, 80.00, 10);

-- Test 1 : Campagnes qui se chevauchent (doit échouer)
INSERT INTO CAMPAGNE VALUES (1, '2024-10-01', 10,5000, 'planifiée', 'Forêt Orléans', 1);
INSERT INTO CAMPAGNE VALUES (2, '2024-10-05', 10,20, 'planifiée', 'Sologne', 1);

INSERT INTO APPARTENIR VALUES (1, 1); -- OK
INSERT INTO APPARTENIR VALUES (2, 1); -- ERREUR : chevauchement !

-- Test 2 : Campagnes séparées (doit réussir)
INSERT INTO CAMPAGNE VALUES (3, '2024-10-15', 5, 3000, 'planifiée', 'Sologne', 1);
INSERT INTO APPARTENIR VALUES (3, 1); -- OK : pas de chevauchement