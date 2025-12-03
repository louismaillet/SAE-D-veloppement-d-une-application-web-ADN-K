from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from wtforms.fields import StringField, HiddenField, SelectField, PasswordField, IntegerField, DecimalField
from wtforms.validators import DataRequired, NumberRange, Optional
from monApp import db
from monApp.models import Campagne, Chercheur
from hashlib import sha256


class ConnexionForm(FlaskForm):
    """connexion"""
    identifiant = StringField('identifiant', validators=[DataRequired()])
    mot_de_passe = PasswordField('mot de passe', validators=[DataRequired()])
    next = HiddenField()

    def get_authenticated_client(self):
        unClient = db.session.query(Chercheur).filter_by(
            identifiant=self.identifiant.data).first()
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
    id_campagne = SelectField('Campagne associée',
                              coerce=int,
                              validators=[DataRequired()])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.id_campagne.choices = [
            (c.id_campagne, f"{c.nom} - {c.date_debut}")
            for c in Campagne.query.order_by(Campagne.date_debut.desc()).all()
        ]


class CreationPlateformeForm(FlaskForm):
    nom = StringField('Nom de la plateforme', validators=[DataRequired()])
    minNbPers = IntegerField('Nombre minimum de personnes',
                             validators=[
                                 DataRequired(),
                                 NumberRange(min=1,
                                             message='Minimum 1 personne')
                             ])
    cout_par_jour = DecimalField('Coût par jour (€)',
                                 validators=[
                                     DataRequired(),
                                     NumberRange(
                                         min=0,
                                         message='Le coût doit être positif')
                                 ],
                                 places=2)
