INSERT INTO CHERCHEUR (idChercheur, nom, prenom) VALUES (1, 'Martin', 'Jean');
INSERT INTO HABILITATION (idH, types) VALUES (1, 'Fouilles');
INSERT INTO PLATEFORME (idPlate, nom, nbPers, coût_par_jour, maintenance, idH) VALUES (1, 'Plateforme A', 3, 1000, 1, 1);

-- 2. Budget mensuel : 5000€ pour janvier 2025
INSERT INTO BUDGET_MENSUEL (id_budget, mois, annee, montant_budget) VALUES (1, 1, 2025, 5000);

-- 3. Test campagne OK : 3 jours × 1000€ = 3000€ (dans le budget)
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idPlate, idChercheur) 
VALUES (1, DATE '2025-01-15', 3, 4000, 'Planifiée', 'Site A', 1, 1);

-- 4. Test campagne KO : 5 jours × 1000€ = 5000€ (dépasse le budget restant de 2000€)
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idPlate, idChercheur) 
VALUES (2, DATE '2025-01-20', 5, 2000, 'Planifiée', 'Site B', 1, 1);

-- Vérification
SELECT * FROM BUDGET_MENSUEL;
SELECT * FROM CAMPAGNE;