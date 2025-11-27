from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from wtforms.fields import StringField, HiddenField, SelectField, PasswordField, DecimalField, FloatField, IntegerField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Optional
from monApp import db

class ConnexionForm(FlaskForm):
    identifiant = StringField('identifiant', validators=[DataRequired()])
    mot_de_passe = PasswordField('mot de passe', validators=[DataRequired()])
    next = HiddenField()

    def get_authenticated_client(self):
        from hashlib import sha256
        from .models import Chercheur 
        unClient = db.session.query(Chercheur).filter_by(identifiant=self.identifiant.data).first()
        if unClient is None:
            return None
        # Hacher le mot de passe fourni par l'utilisateur avec sha256
        m = sha256()
        m.update(self.mot_de_passe.data.encode())
        passwd = m.hexdigest()
        # Comparer le hash avec celui stocké dans la base de données
        return unClient if passwd == unClient.mot_de_passe else None

class TeleversementForm(FlaskForm):
    nom = StringField('Nom de l\'échantillon', validators=[DataRequired()])
    fichier_adn = FileField('Fichier ADN (*.adn)', validators=[FileRequired()])
    id_campagne = SelectField('Campagne associée', coerce=int, validators=[DataRequired()])
    
    def __init__(self, *args, **kwargs):
        super(TeleversementForm, self).__init__(*args, **kwargs)
        from .models import Campagne
        self.id_campagne.choices = [(c.id_campagne, f"{c.lieu} - {c.date_debut}") for c in Campagne.query.order_by(Campagne.date_debut.desc()).all()]
        
class MaterielForm(FlaskForm):
    nomMat = StringField('Nom du matériel', validators=[DataRequired()])
    prix = FloatField('Prix', validators=[DataRequired()])
    durabilite = IntegerField('Durabilité', validators=[DataRequired()])
    submit = SubmitField('Ajouter')
    
