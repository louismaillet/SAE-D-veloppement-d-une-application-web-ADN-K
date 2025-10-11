-- CHERCHEUR
INSERT INTO CHERCHEUR VALUES (1, 'Dupont', 'Jean', 200.00);

-- CAMPAGNE
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, status_, lieu, idChercheurPatron) VALUES 
(1, '2025-10-15', 14, 'Planifiée', 'Foret Orléans', 2),
(2, '2025-10-15', 14, 'Planifiée', 'Foret Orléans', 2),
(3, '2025-10-30', 14, 'Planifiée', 'Foret Orléans', 2),
(4, '2025-10-29', 14, 'Planifiée', 'Foret Orléans', 2);


INSERT INTO MOBILISER VALUES (1, 1);
INSERT INTO MOBILISER VALUES (1, 2);

INSERT INTO MOBILISER VALUES (1, 3);
INSERT INTO MOBILISER VALUES (1, 4);
