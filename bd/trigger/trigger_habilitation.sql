DELIMITER |
CREATE TRIGGER verif_habilitation_mobiliser BEFORE INSERT ON MOBILISER FOR EACH ROW
BEGIN
    IF NOT EXISTS (
        SELECT *
        FROM APPARTENIR natural join REQUERIR natural join POSSEDER 
        WHERE id_campagne = new.id_campagne
          AND idChercheur = new.idChercheur
    ) THEN SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Erreur : le chercheur doit avoir au moins une habilitation requise pour travailler sur cette campagne.';
    END IF;
END |
DELIMITER ;