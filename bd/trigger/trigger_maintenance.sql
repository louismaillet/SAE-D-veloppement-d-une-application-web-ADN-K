DELIMITER |
CREATE TRIGGER checkMaintenanceAvantCampagne BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    if (select jour_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate) < (select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) then
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La plateforme n a pas assez de temps avant la prochaine maintenance pour cette campagne !, Veuillez prévoir une maintenance avant de lancer cette campagne';
    end if;
    UPDATE PLATEFORME set jour_avant_maintenance=jour_avant_maintenance-(select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) where idPlate=NEW.idPlate;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER ajoutMaintenance AFTER INSERT ON NECESSITER FOR EACH ROW
BEGIN
    UPDATE PLATEFORME set jour_avant_maintenance=(select jour_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate)+FLOOR(75 + (RAND() * (100 - 75 + 1))) where idPlate=NEW.idPlate;
END |
DELIMITER ;