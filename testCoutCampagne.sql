-- INSERTS pour tester le script de création

-- 1. Habilitations
INSERT INTO HABILITATION (idH, types) VALUES 
(1, 'Plongée sous-marine'),
(2, 'Navigation maritime'),
(3, 'Analyse biologique'),
(4, 'Forage profond');

-- 2. Chercheurs
INSERT INTO CHERCHEUR (idChercheur, nom, prenom, salaire_par_jour) VALUES 
(1, 'Dupont', 'Marie', 150.00),
(2, 'Martin', 'Pierre', 200.00),
(3, 'Durand', 'Sophie', 180.00),
(4, 'Bernard', 'Paul', 220.00);

-- 3. Plateformes
INSERT INTO PLATEFORME (idPlate, nom, nbPers, cout_par_jour, maintenance, idH) VALUES 
(1, 'Navire Alpha', 8, 1500.00, 30, 1),
(2, 'Plateforme Beta', 12, 2200.00, 45, 2),
(3, 'Station Gamma', 6, 800.00, 20, 3);

-- 4. Relations chercheurs-habilitations
INSERT INTO POSSEDER (idChercheur, idH) VALUES 
(1, 1), -- Marie a plongée
(1, 3), -- Marie a analyse
(2, 2), -- Pierre a navigation
(2, 4), -- Pierre a forage
(3, 1), -- Sophie a plongée
(3, 3), -- Sophie a analyse
(4, 2), -- Paul a navigation
(4, 4); -- Paul a forage

-- 5. Relations plateformes-habilitations requises
INSERT INTO REQUERIR (idH, idPlate) VALUES 
(1, 1), -- Navire Alpha requiert plongée
(2, 2), -- Plateforme Beta requiert navigation
(3, 3); -- Station Gamma requiert analyse

-- 6. Matériel
INSERT INTO MATERIEL (idMat, nomMat, prix, dureeJoure) VALUES 
(1, 'Pelle marine', 25.00, 10),
(2, 'Seau étanche', 15.00, 20),
(3, 'Corde spécialisée', 80.00, 30),
(4, 'Équipement plongée', 120.00, 15);

-- 7. Budget mensuel
INSERT INTO BUDGET_MENSUEL (id_budget, mois, annee, montant_budget) VALUES 
(1, 3, 2024, 50000.00),
(2, 4, 2024, 60000.00),
(3, 5, 2024, 45000.00);

-- 8. Campagnes (budget initial minimal car les coûts seront ajoutés par triggers)
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idPlate, idChercheurPatron) VALUES 
(1, '2024-03-15', 10, 1000.00, 'Planifiée', 'Méditerranée', 1, 1),
(2, '2024-04-10', 15, 2000.00, 'En préparation', 'Atlantique', 2, 2),
(3, '2024-05-05', 20, 1500.00, 'Planifiée', 'Manche', 3, 3);

-- 9. Relations campagnes-plateformes
INSERT INTO APPARTENIR (id_campagne, idPlate) VALUES 
(1, 1),
(2, 2),
(3, 3);

-- 10. Mobilisation des chercheurs (teste les triggers)
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES 
(1, 1), -- Marie sur campagne 1
(2, 2), -- Pierre sur campagne 2
(3, 3); -- Sophie sur campagne 3

-- 11. Utilisation du matériel (teste le trigger de coût matériel)
INSERT INTO UTILISER (idMat, id_campagne) VALUES 
(1, 1), -- Pelle sur campagne 1
(2, 1), -- Seau sur campagne 1
(3, 2), -- Corde sur campagne 2
(4, 3); -- Équipement plongée sur campagne 3

-- 12. Échantillons
INSERT INTO ECHANTILLION (idE, fichier_sequence, id_campagne) VALUES 
(1, 'sample_001.fasta', 1),
(2, 'sample_002.fasta', 2),
(3, 'sample_003.fasta', 3);

-- 13. Relations chercheurs-échantillons
INSERT INTO OBTENIR (idE, idChercheur) VALUES 
(1, 1),
(2, 2),
(3, 3);

-- 14. Maintenances
INSERT INTO MAINTENANCE (idMaintenance, datePlanifie, dateRealise, commentaire) VALUES 
(1, '2024-03-01', '2024-03-01', 'Maintenance préventive navire Alpha'),
(2, '2024-04-01', NULL, 'Maintenance prévue plateforme Beta'),
(3, '2024-05-01', '2024-04-30', 'Révision station Gamma');

-- 15. Relations maintenances-plateformes
INSERT INTO NECCESITER (idMaintenance, idPlate) VALUES 
(1, 1),
(2, 2),
(3, 3);