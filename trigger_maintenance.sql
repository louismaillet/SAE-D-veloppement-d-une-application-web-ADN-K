DELIMITER |
CREATE TRIGGER checkMaintenanceAvantCampagne
BEFORE INSERT ON APPARTENIR
FOR EACH ROW
BEGIN
    DECLARE dateDebut DATE;
    DECLARE duree INT;
    DECLARE intervalle INT;
    DECLARE dateDerniereMaintenance DATE;
    DECLARE nbMaintenance INT;

    SELECT date_debut, duree_jour INTO dateDebut, duree FROM CAMPAGNE WHERE id_campagne = NEW.id_campagne;

    SELECT maintenance INTO intervalle FROM PLATEFORME WHERE idPlate = NEW.idPlate;

    SELECT MAX(M.dateRealise) INTO dateDerniereMaintenance
    FROM MAINTENANCE M
    JOIN NECCESITER N ON N.idMaintenance = M.idMaintenance
    WHERE N.idPlate = NEW.idPlate AND M.dateRealise IS NOT NULL AND M.dateRealise < dateDebut;

    IF dateDerniereMaintenance IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Aucune maintenance réalisée avant la campagne pour cette plateforme !';
    END IF;

    IF DATEDIFF(dateDebut, dateDerniereMaintenance) + duree > intervalle THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Maintenance requise avant la campagne : la durée de la campagne fait dépasser l’intervalle de maintenance !';
    END IF;
END |
DELIMITER ;
