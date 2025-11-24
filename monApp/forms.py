from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from wtforms.fields import StringField, HiddenField, SelectField, PasswordField
from wtforms.validators import DataRequired, EqualTo, Optional
from monApp import db

class InscriptionForm(FlaskForm):
    id_client = HiddenField('id_client')
    prenom = StringField('Prénom', validators=[DataRequired()])
    nom = StringField('Nom', validators=[DataRequired()])
    identifiant = StringField('identifiant', validators=[DataRequired()])
    mot_de_passe = PasswordField('mot_de_passe', validators=[DataRequired()])
    confirmation_mot_de_passe = PasswordField('Confirmer le mot de passe', validators=[DataRequired()])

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
        m = sha256()
        m.update(self.mot_de_passe.data.encode())
        passwd = m.hexdigest()
        return unClient if passwd == unClient.mot_de_passe else None

class TeleversementForm(FlaskForm):
    nom = StringField('Nom de l\'échantillon', validators=[DataRequired()])
    fichier_adn = FileField('Fichier ADN (*.adn)', validators=[FileRequired()])
    id_campagne = SelectField('Campagne associée', coerce=int, validators=[DataRequired()])
    
    def __init__(self, *args, **kwargs):
        super(TeleversementForm, self).__init__(*args, **kwargs)
        from .models import Campagne
        self.id_campagne.choices = [(c.id_campagne, f"{c.lieu} - {c.date_debut}") for c in Campagne.query.order_by(Campagne.date_debut.desc()).all()]
    