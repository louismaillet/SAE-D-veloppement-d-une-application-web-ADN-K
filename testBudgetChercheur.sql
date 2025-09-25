-- Insertion de données de test pour tester le trigger

-- 1. Insérer des habilitations
INSERT INTO HABILITATION (idH, types) VALUES 
(1, 'Plongée sous-marine'),
(2, 'Navigation maritime'),
(3, 'Analyse biologique');

-- 2. Insérer des chercheurs
INSERT INTO CHERCHEUR (idChercheur, nom, prenom, salaire_par_jour) VALUES 
(1, 'Dupont', 'Marie', 150.00),
(2, 'Martin', 'Pierre', 180.50),
(3, 'Durand', 'Sophie', 200.75);

-- 3. Insérer des plateformes
INSERT INTO PLATEFORME (idPlate, nom, nbPers, coût_par_jour, maintenance, idH) VALUES 
(1, 'Plateforme Océanique Alpha', 8, 2500.00, 30, 1),
(2, 'Navire de Recherche Beta', 12, 3200.00, 45, 2);

-- 4. Insérer des campagnes avec budget initial
INSERT INTO CAMPAGNE (id_campagne, date_debut, duree_jour, budget, status_, lieu, idPlate, idChercheurPatron) VALUES 
(1, '2024-03-15', 10, 5000.00, 'Planifiée', 'Méditerranée', 1, 1),
(2, '2024-04-20', 15, 7500.00, 'En préparation', 'Atlantique Nord', 2, 2),
(3, '2024-05-10', 7, 3000.00, 'Planifiée', 'Manche', 1, 3);

-- 5. Vérifier les budgets AVANT mobilisation
SELECT id_campagne, budget, duree_jour, lieu 
FROM CAMPAGNE 
ORDER BY id_campagne;

-- 6. TEST du trigger : Mobiliser des chercheurs
-- Test 1: Chercheur 1 (150€/jour) sur campagne 1 (10 jours) = +1500€
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES (1, 1);

-- Test 2: Chercheur 2 (180.50€/jour) sur campagne 1 (10 jours) = +1805€
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES (2, 1);

-- Test 3: Chercheur 3 (200.75€/jour) sur campagne 2 (15 jours) = +3011.25€
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES (3, 2);

-- Test 4: Chercheur 1 (150€/jour) sur campagne 3 (7 jours) = +1050€
INSERT INTO MOBILISER (idChercheur, id_campagne) VALUES (1, 3);

-- 7. Vérifier les budgets APRÈS mobilisation
SELECT 
    c.id_campagne,
    c.budget AS budget_final,
    c.duree_jour,
    c.lieu,
    COUNT(m.idChercheur) AS nb_chercheurs_mobilises
FROM CAMPAGNE c
LEFT JOIN MOBILISER m ON c.id_campagne = m.id_campagne
GROUP BY c.id_campagne, c.budget, c.duree_jour, c.lieu
ORDER BY c.id_campagne;

-- 8. Détail des coûts par campagne
SELECT 
    c.id_campagne,
    c.lieu,
    ch.nom,
    ch.prenom,
    ch.salaire_par_jour,
    c.duree_jour,
    (ch.salaire_par_jour * c.duree_jour) AS cout_chercheur_total
FROM CAMPAGNE c
JOIN MOBILISER m ON c.id_campagne = m.id_campagne
JOIN CHERCHEUR ch ON m.idChercheur = ch.idChercheur
ORDER BY c.id_campagne, ch.nom;

-- 9. Résumé des budgets par campagne
SELECT 
    id_campagne,
    lieu,
    5000.00 AS budget_initial_campagne_1,
    budget AS budget_avec_chercheurs,
    (budget - 5000.00) AS cout_total_chercheurs
FROM CAMPAGNE 
WHERE id_campagne = 1

UNION ALL

SELECT 
    id_campagne,
    lieu,
    7500.00 AS budget_initial_campagne_2,
    budget AS budget_avec_chercheurs,
    (budget - 7500.00) AS cout_total_chercheurs
FROM CAMPAGNE 
WHERE id_campagne = 2

UNION ALL

SELECT 
    id_campagne,
    lieu,
    3000.00 AS budget_initial_campagne_3,
    budget AS budget_avec_chercheurs,
    (budget - 3000.00) AS cout_total_chercheurs
FROM CAMPAGNE 
WHERE id_campagne = 3;