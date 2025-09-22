-- =========================
-- HABILITATION
-- =========================
INSERT INTO HABILITATION (idH, types) VALUES
(1, 'Génomique'),
(2, 'Bioinformatique'),
(3, 'Chimie analytique'),
(4, 'Microscopie');

-- =========================
-- CHERCHEUR
-- =========================
INSERT INTO CHERCHEUR (idChercheur, nom, prenom) VALUES
(1, 'Dupont', 'Alice'),
(2, 'Martin', 'Jean'),
(3, 'Nguyen', 'Sophie'),
(4, 'Bernard', 'Luc');

-- =========================
-- PLATEFORME
-- =========================
INSERT INTO PLATEFORME (idPlate, nom, nbPers, coût_par_jour, maintenance, idH) VALUES
(1, 'Plateforme Séquençage', 10, 500, 1000, 1),
(2, 'Plateforme Bioinfo', 5, 300, 500, 2),
(3, 'Plateforme Chimie', 8, 400, 800, 3),
(4, 'Plateforme Microscopie', 6, 350, 600, 4);

-- =========================
-- POSSEDER (chercheur ↔ habilitation)
-- =========================
INSERT INTO POSSEDER (idChercheur, idH) VALUES
(1, 1),
(1, 2), -- Alice a aussi des compétences en bioinfo
(2, 2),
(3, 3),
(4, 4);

-- =========================
-- REQUERIR (plateforme ↔ habilitation)
-- =========================
INSERT INTO REQUERIR (idH, idPlate) VALUES
(1, 1), -- séquençage nécessite génomique
(2, 2), -- bioinfo nécessite bioinformatique
(3, 3), -- chimie nécessite chimie analytique
(4, 4), -- microscopie nécessite microscopie
(2, 1); -- séquençage nécessite aussi bioinfo

-- =========================
-- CAMPAGNE
-- =========================
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idPlate, idChercheur) VALUES
(1, '2025-01-10', 30, 20000, 'En cours', 'Paris', 1, 1),
(2, '2025-03-01', 15, 12000, 'Planifiée', 'Lyon', 2, 2),
(3, '2025-05-20', 45, 35000, 'Terminée', 'Marseille', 3, 3),
(4, '2025-07-05', 20, 15000, 'En cours', 'Toulouse', 4, 4);

-- =========================
-- MOBILISER (chercheur ↔ campagne)
-- =========================
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES
(1, 1),
(2, 1), -- Jean aide Alice
(2, 2),
(3, 3),
(4, 4),
(1, 4); -- Alice participe aussi à la campagne 4

-- =========================
-- APPARTINIR (campagne ↔ plateforme)
-- =========================
INSERT INTO APPARTINIR (id_campagne, idPlate) VALUES
(1, 1),
(1, 2), -- campagne 1 utilise séquençage + bioinfo
(2, 2),
(3, 3),
(4, 4);

-- =========================
-- ECHANTILLON
-- =========================
INSERT INTO ECHANTILLION (idE, fichier_sequence, id_campagne) VALUES
(1, 'seq001.fasta', 1),
(2, 'seq002.fasta', 1),
(3, 'seq010.fasta', 2),
(4, 'seq020.fasta', 3),
(5, 'img050.tif', 4);

-- =========================
-- OBTENIR (échantillon ↔ chercheur)
-- =========================
INSERT INTO OBTENIR (idE, idChercheur) VALUES
(1, 1),
(2, 2),
(3, 2),
(4, 3),
(5, 4);

-- =========================
-- MAINTENANCE
-- =========================
INSERT INTO MAINTENANCE (idMaintenance, datePlanifie, dateRealise, commentaire) VALUES
(1, '2025-02-01', '2025-02-05', 'Changement filtres séquenceur'),
(2, '2025-04-10', NULL, 'Maintenance préventive bioinfo'),
(3, '2025-06-15', '2025-06-18', 'Révision spectromètre'),
(4, '2025-08-01', NULL, 'Calibration microscope');

-- =========================
-- NECCESITER (maintenance ↔ plateforme)
-- =========================
INSERT INTO NECCESITER (idMaintenance, idPlate) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4);

