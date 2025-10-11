-- CHERCHEUR
INSERT INTO CHERCHEUR VALUES (1, 'Dupont', 'Jean', 200.00);
INSERT INTO CHERCHEUR VALUES (2, 'Durand', 'Marie', 250.00);
INSERT INTO CHERCHEUR VALUES (3, 'Michel', 'Michel', 300.00);

-- HABILITATION
INSERT INTO HABILITATION VALUES (1, 'Manipulation ADN');
INSERT INTO HABILITATION VALUES (2, 'Microscopie électronique');
INSERT INTO HABILITATION VALUES (3, 'Sécurité niveau 3');

-- POSSEDER (habilitations des chercheurs)
INSERT INTO POSSEDER VALUES (1, 1); -- Jean possède ADN
INSERT INTO POSSEDER VALUES (2, 2); -- Marie possède Microscopie
INSERT INTO POSSEDER VALUES (3, 3); -- Jean possède Sécurité 3

-- PLATEFORME
INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, maintenance) VALUES 
(1, 'Plateforme Océanographique Alpha', 8, 2500.00, 30),
(2, 'Plateforme Océanographique Beta', 8, 500.00, 30);

-- REQUERIR (habilitations requises par les plateformes)
INSERT INTO REQUERIR VALUES (1, 1); -- Plateforme 1 requis habilitation 1 ou 2
INSERT INTO REQUERIR VALUES (2, 1); -- Plateforme 1 requis habilitation 1 ou 2
INSERT INTO REQUERIR VALUES (3, 2); -- Plateforme 2 requis habilitation 3

-- CAMPAGNE
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, status_, lieu, idChercheurPatron) VALUES 
(1, '2025-10-15', 14, 'Planifiée', 'Foret Orléans', 2),
(2, '2025-10-15', 14, 'Planifiée', 'Foret Orléans', 2);

-- APPARTINIR (campagnes utilisent des plateformes)
INSERT INTO APPARTENIR VALUES (1, 1); -- campagne 1 utilise Plateforme Océanographique Alpha
INSERT INTO APPARTENIR VALUES (2, 2); -- campagne 2 utilise Plateforme Océanographique Beta


INSERT INTO MOBILISER VALUES (1, 1);
INSERT INTO MOBILISER VALUES (2, 1);
INSERT INTO MOBILISER VALUES (3, 2);

INSERT INTO MOBILISER VALUES (1,2);
INSERT INTO MOBILISER VALUES (2,2);
INSERT INTO MOBILISER VALUES (3,1);
