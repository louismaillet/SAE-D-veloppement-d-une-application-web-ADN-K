import os

SECRET_KEY = "730c3469-5303-432e-ad06-d0de212a7d9"

SQLALCHEMY_DATABASE_URI = os.environ.get(
	'DATABASE_URL',
	'mysql+pymysql://antonin:votre_mot_de_passe_fort@localhost:3306/sae?charset=utf8mb4'
)