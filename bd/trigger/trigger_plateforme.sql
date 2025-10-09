DELIMITER |
CREATE TRIGGER verif_chevauchement_plateforme_insert BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    DECLARE v_date_debut DATE;
    DECLARE v_date_fin DATE;
    
    -- Récupérer les infos de la nouvelle campagne
    SELECT date_debut, DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
    INTO v_date_debut, v_date_fin
    FROM CAMPAGNE
    WHERE id_campagne = NEW.id_campagne;
    
    -- Vérifier s'il existe un conflit
    IF EXISTS (
        SELECT * FROM APPARTENIR natural join CAMPAGNE 
        WHERE idPlate = new.idPlate AND id_campagne != new.id_campagne AND NOT (
              v_date_fin < date_debut 
              OR 
              v_date_debut > DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
          )
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur : La plateforme est déjà mobilisée sur cette période';
    END IF;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER verif_chevauchement_plateforme_update BEFORE UPDATE ON APPARTENIR FOR EACH ROW
BEGIN
    DECLARE v_date_debut DATE;
    DECLARE v_date_fin DATE;
    
    -- Récupérer les infos de la nouvelle campagne
    SELECT date_debut, DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
    INTO v_date_debut, v_date_fin
    FROM CAMPAGNE
    WHERE id_campagne = NEW.id_campagne;
    
    -- Vérifier s'il existe un conflit
    IF EXISTS (
        SELECT * FROM APPARTENIR natural join CAMPAGNE 
        WHERE idPlate = new.idPlate AND id_campagne != new.id_campagne AND NOT (
              v_date_fin < date_debut 
              OR 
              v_date_debut > DATE_ADD(date_debut, INTERVAL duree_jour - 1 DAY)
          )
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur : La plateforme est déjà mobilisée sur cette période';
    END IF;
END |
DELIMITER ;

