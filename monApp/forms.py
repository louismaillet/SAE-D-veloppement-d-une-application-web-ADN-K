from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, IntegerField, SubmitField
from wtforms.validators import DataRequired

class MaterielForm(FlaskForm):
    nomMat = StringField('Nom du matériel', validators=[DataRequired()])
    prix = FloatField('Prix', validators=[DataRequired()])
    durabilite = IntegerField('Durabilité', validators=[DataRequired()])
    submit = SubmitField('Ajouter')
