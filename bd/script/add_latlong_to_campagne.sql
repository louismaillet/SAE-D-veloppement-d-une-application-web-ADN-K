-- Ajoute les colonnes latitude et longitude à la table CAMPAGNE (MySQL)
ALTER TABLE CAMPAGNE
  ADD COLUMN latitude DOUBLE NULL,
  ADD COLUMN longitude DOUBLE NULL;

-- Note: exécuter ce script sur la base de données (ex: mysql -u user -p DBname < add_latlong_to_campagne.sql)
