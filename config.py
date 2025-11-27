import os

SECRET_KEY = "730c3469-5303-432e-ad06-d0de212a7d9"

SQLALCHEMY_DATABASE_URI = os.environ.get(
	'DATABASE_URL',
	'mysql+pymysql://mehdi:mehdi41500@localhost/sae_adn?charset=utf8mb4'
)
