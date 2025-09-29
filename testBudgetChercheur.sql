-- Insertion d'une habilitation commune
INSERT INTO HABILITATION (idH, types) VALUES 
(1, 'Biologiste');

-- Insertion des chercheurs
INSERT INTO CHERCHEUR (idChercheur, nom, prenom, salaire_par_jour) VALUES 
(1, 'Dupont', 'Marie', 350.00),
(2, 'Martin', 'Pierre', 420.00),
(3, 'Durand', 'Sophie', 380.00),
(4, 'Bernard', 'Jean', 400.00),
(5, 'Moreau', 'Claire', 360.00);

-- Attribution de l'habilitation à tous les chercheurs
INSERT INTO POSSEDER (idChercheur, idH) VALUES 
(1, 1),
(2, 1),
(3, 1),
(4, 1),
(5, 1);

-- Insertion d'une plateforme qui nécessite cette habilitation
INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, maintenance, idH) VALUES 
(1, 'Plateforme Océanographique Alpha', 8, 2500.00, 30);

-- Liaison habilitation-plateforme
INSERT INTO REQUERIR (idH, idPlate) VALUES 
(1, 1);

-- Insertion d'une campagne utilisant cette plateforme
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idPlate, idChercheurPatron) VALUES 
(1, '2025-10-15', 14, 75000.00, 'Planifiée', 'Océan Atlantique Nord', 1, 2);

-- Association plateforme-campagne
INSERT INTO APPARTENIR (id_campagne, idPlate) VALUES 
(1, 1);

-- Mobilisation des chercheurs pour la campagne
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES 
(1, 1),
(2, 1),
(3, 1),
(4, 1);

-- Insertion de matériaux
INSERT INTO MATERIEL (idMat, nomMat, prix, dureeJoure) VALUES 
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

-- Insertion d'échantillons obtenus lors de la campagne
INSERT INTO ECHANTILLION (idE, fichier_sequence, id_campagne) VALUES 
(1, 'SEQ_001_plancton.fasta', 1),
(2, 'SEQ_002_sediment.fasta', 1),
(3, 'SEQ_003_bacteries.fasta', 1);

-- Attribution des échantillons aux chercheurs
INSERT INTO OBTENIR (idE, idChercheur) VALUES 
(1, 1),
(2, 3),
(3, 4),
(1, 2), -- Un échantillon peut être étudié par plusieurs chercheurs
(3, 1);

-- Insertion de maintenance planifiée
INSERT INTO MAINTENANCE (idMaintenance, datePlanifie, dateRealise, commentaire) VALUES 
(1, '2025-11-01', NULL, 'Maintenance préventive mensuelle'),
(2, '2025-09-15', '2025-09-16', 'Réparation système navigation - Terminée');

-- Association maintenance-plateforme
INSERT INTO NECCESITER (idMaintenance, idPlate) VALUES 
(1, 1),
(2, 1);

-- Insertion de budget mensuel
INSERT INTO BUDGET_MENSUEL (id_budget, mois, annee, montant_budget) VALUES 
(1, 10, 2025, 150000.00),
(2, 11, 2025, 120000.00),
(3, 12, 2025, 180000.00);