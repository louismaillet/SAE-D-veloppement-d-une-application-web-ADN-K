DELIMITER |
CREATE TRIGGER checkMobilisationUnique
BEFORE INSERT ON MOBILISER
FOR EACH ROW
BEGIN
    DECLARE dateDebutNew DATE;
    DECLARE dureeNew INT;
    DECLARE dateFinNew DATE;                                                               
    DECLARE conflit INT DEFAULT 0;

    SELECT date_debut, duree_jour INTO dateDebutNew, dureeNew FROM CAMPAGNE 
    WHERE id_campagne = NEW.id_campagne;

    SET dateFinNew = DATE_ADD(dateDebutNew, INTERVAL (dureeNew-1) DAY);
    
    SELECT COUNT(*) INTO conflit FROM MOBILISER M JOIN CAMPAGNE C ON M.id_campagne = C.id_campagne
    WHERE M.idChercheur = NEW.idChercheur
      AND (
            dateDebutNew <= DATE_ADD(C.date_debut, INTERVAL (C.duree_jour-1) DAY)
            AND dateFinNew >= C.date_debut
          );

    IF conflit > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ce chercheur est déjà mobilisé sur une autre campagne pendant cette période !';
    END IF;
END |
DELIMITER ;