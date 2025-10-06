DELIMITER |
CREATE TRIGGER checkMaintenanceAvantCampagne BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    if (select tps_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate) < (select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) then
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La plateforme n a pas assez de temps avant la prochaine maintenance pour cette campagne !, Veuillez prévoir une maintenance avant de lancer cette campagne';
    end if;
    UPDATE PLATEFORME set tps_avant_maintenance=tps_avant_maintenance-(select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) where idPlate=NEW.idPlate;
END |
DELIMITER ;

DELIMITER |
CREATE TRIGGER ajoutMaintenance AFTER INSERT ON NECCESITER FOR EACH ROW
BEGIN
    UPDATE PLATEFORME set tps_avant_maintenance=(select tps_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate)+(select duree_jour from CAMPAGNE where id_campagne=(select id_campagne from APPARTENIR where idPlate=NEW.idPlate order by id_campagne desc limit 1)) where idPlate=NEW.idPlate;
END |
DELIMITER ;