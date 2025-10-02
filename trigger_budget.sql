/*
COUT DE LA PLATEFORME
*/
DELIMITER |
CREATE TRIGGER insertCoutPlate BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (select cout_par_jour from PLATEFORME where idPlate=new.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER updateCoutPlate BEFORE UPDATE ON APPARTENIR FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    (select cout_par_jour from PLATEFORME where idPlate=old.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne) 
    where id_campagne=old.id_campagne;
    UPDATE CAMPAGNE set budget=budget+
    (select cout_par_jour from PLATEFORME where idPlate=new.idPlate)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END |
DELIMITER ;

/*
COUT DES CHERCHEURS
Ce trigger est un peu inutile car on peut pas changer une chercheur par un autre.
On peut juste en ajouter à la campagne ou le supprimer de la campagne
*/

DELIMITER |
CREATE TRIGGER insertCoutChercheur BEFORE INSERT ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    (select salaire_par_jour from CHERCHEUR where idChercheur=new.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER updateCoutChercheur BEFORE UPDATE ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    (select salaire_par_jour from CHERCHEUR where idChercheur=old.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne) 
    where id_campagne=old.id_campagne;
    UPDATE CAMPAGNE set budget=budget+
    (select salaire_par_jour from CHERCHEUR where idChercheur=new.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne) 
    where id_campagne=new.id_campagne;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER deleteCoutChercheur BEFORE DELETE ON MOBILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    (select salaire_par_jour from CHERCHEUR where idChercheur=old.idChercheur)
    *
    (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne) 
    where id_campagne=old.id_campagne;
END |
DELIMITER ;

/*
COUT DU MATERIEL UTILISER SUR LA CAMPAGNE
*/

DELIMITER |
CREATE TRIGGER insertCoutMateriel BEFORE INSERT ON UTILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget+
    CEIL(
        (select duree_jour from CAMPAGNE where id_campagne=new.id_campagne)
        /
        (select durabilite from MATERIEL where idMat=new.idMat)
    )
    *
    (select prix from MATERIEL where idMat=new.idMat)
    where id_campagne=new.id_campagne;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER deleteCoutMateriel BEFORE DELETE ON UTILISER FOR EACH ROW
BEGIN
    UPDATE CAMPAGNE set budget=budget-
    CEIL(
        (select duree_jour from CAMPAGNE where id_campagne=old.id_campagne)
        /
        (select durabilite from MATERIEL where idMat=old.idMat)
    )
    *
    (select prix from MATERIEL where idMat=old.idMat)
    where id_campagne=old.id_campagne;
END |
DELIMITER ;

/*
SI LE COUT NE DEPASSE PAS LE BUDGET DU MOIS
*/

delimiter |
CREATE TRIGGER insertCampagneArgent BEFORE UPDATE ON CAMPAGNE FOR EACH ROW
BEGIN
    DECLARE budget_mois DECIMAL(15,2);
    DECLARE total_budget_mois DECIMAL(20,2);
    declare mes varchar(255);
    SELECT montant_budget INTO budget_mois FROM BUDGET_MENSUEL WHERE mois=MONTH(NEW.date_debut) AND annee=YEAR(NEW.date_debut);
    /* cela compte aussi l'ancien cout de la campagne que on regarde donc ca le compte en double après avec la ligne new.budget + total_budget_mois*/
    SELECT IFNULL(SUM(budget), 0) INTO total_budget_mois FROM CAMPAGNE WHERE MONTH(date_debut) = MONTH(NEW.date_debut) AND YEAR(date_debut) = YEAR(NEW.date_debut);
    if new.budget>budget_mois then
        set mes = concat ('Ajout impossbile, vous dépassez le budget mensuel global de ',new.budget-budget_mois,'€');
        signal SQLSTATE '45000' set MESSAGE_TEXT = mes;
    end if;
END |
delimiter ;