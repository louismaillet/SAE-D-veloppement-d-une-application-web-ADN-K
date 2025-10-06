DELIMITER |
CREATE TRIGGER checkMaintenanceAvantCampagne BEFORE INSERT ON APPARTENIR FOR EACH ROW
BEGIN
    if (select tps_avant_maintenance from PLATEFORME where idPlate=NEW.idPlate) < (select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) then
        -- Vérifier s'il y a une maintenance prévue AVANT le début de la campagne
        if NOT EXISTS (
            select * from MAINTENANCE natural join NECCESITER where idPlate=NEW.idPlate 
            and dateRealise >= CURDATE()  -- Maintenance future ou aujourd'hui
            and dateRealise <= (select date_debut from CAMPAGNE where id_campagne=NEW.id_campagne)  -- Avant ou au début de la campagne
        ) then
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'La plateforme n a pas assez de temps avant la prochaine maintenance pour cette campagne !, Veuillez prévoir une maintenance avant de lancer cette campagne';
        end if;
    end if;
    UPDATE PLATEFORME set tps_avant_maintenance=tps_avant_maintenance-(select duree_jour from CAMPAGNE where id_campagne=NEW.id_campagne) where idPlate=NEW.idPlate;
END |
DELIMITER ;