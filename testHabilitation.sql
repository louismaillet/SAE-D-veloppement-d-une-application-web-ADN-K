-- CHERCHEUR
INSERT INTO CHERCHEUR VALUES (1, 'Dupont', 'Jean', 200.00);
INSERT INTO CHERCHEUR VALUES (2, 'Durand', 'Marie', 250.00);

-- HABILITATION
INSERT INTO HABILITATION VALUES (1, 'Manipulation ADN');
INSERT INTO HABILITATION VALUES (2, 'Microscopie électronique');
INSERT INTO HABILITATION VALUES (3, 'Sécurité niveau 3');

-- POSSEDER (habilitations des chercheurs)
INSERT INTO POSSEDER VALUES (1, 1); -- Jean possède ADN
INSERT INTO POSSEDER VALUES (1, 3); -- Jean possède Sécurité 3
INSERT INTO POSSEDER VALUES (2, 2); -- Marie possède Microscopie

-- PLATEFORME
INSERT INTO PLATEFORME VALUES (10, 'Plateforme Génomique', 5, 1000.00, 0, 1); -- exige hab. 1
INSERT INTO PLATEFORME VALUES (20, 'Plateforme Microscopie', 3, 1500.00, 0, 2); -- exige hab. 2

-- REQUERIR (habilitations requises par les plateformes)
INSERT INTO REQUERIR VALUES (1, 10); -- ADN requis pour plateforme 10
INSERT INTO REQUERIR VALUES (2, 20); -- Microscopie requis pour plateforme 20

-- CAMPAGNE
INSERT INTO CAMPAGNE VALUES (100, '2025-01-01', 30, 10000.00, 'ouverte', 'Paris', 10, 1);
INSERT INTO CAMPAGNE VALUES (200, '2025-02-01', 20, 8000.00, 'ouverte', 'Lyon', 20, 2);

-- APPARTINIR (campagnes utilisent des plateformes)
INSERT INTO APPARTINIR VALUES (100, 10); -- campagne 100 utilise plateforme ADN
INSERT INTO APPARTINIR VALUES (200, 20); -- campagne 200 utilise plateforme Microscopie

INSERT INTO MOBILISER VALUES (1, 100);

INSERT INTO MOBILISER VALUES (2, 200);

INSERT INTO MOBILISER VALUES (2, 100);
