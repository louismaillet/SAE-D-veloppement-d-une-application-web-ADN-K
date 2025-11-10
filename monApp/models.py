from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from .app import db

class CATEGORIE(db.Model):
	__tablename__ = 'categories'
	id_categorie = db.Column(db.Integer, primary_key=True)
	nom_categorie = db.Column(db.String(100))
	image_categorie = db.Column(db.String(255), default='images/default-categorie.jpg')

	