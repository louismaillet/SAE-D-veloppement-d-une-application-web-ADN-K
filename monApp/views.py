from .app import app
from flask import render_template, request, url_for, redirect, flash, session
# Import des modèles de la base de données
from .app import db
from .models import Campagne, Chercheur, Mobiliser
import logging as lg
from .forms import InscriptionForm, ConnexionForm
from flask_login import login_user, logout_user, login_required, current_user
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash("Vous n'avez pas les droits pour accéder à cette page.", "error")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def technique_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'technique':
            flash("Vous n'avez pas les droits pour accéder à cette page.", "error")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/deconnexion/')
def deconnexion():
        return render_template("deconnexion.html")
@app.route('/parametres/')
def parametres():
        return render_template("parametres.html")

@app.route('/campagne/')
@app.route('/campagne/<int:id_campagne>')
def campagne(id_campagne=2):
        # Coordonnées approximatives pour les villes françaises
        # Dans une vraie application, cela viendrait de la BDD ou d'une API de géocodage
        lieux_coords = {
            "Paris": [48.8566, 2.3522], "Lyon": [45.7640, 4.8357], "Marseille": [43.2965, 5.3698],
            "Toulouse": [43.6047, 1.4442], "Nice": [43.7102, 7.2620], "Nantes": [47.2184, -1.5536],
            "Strasbourg": [48.5734, 7.7521], "Montpellier": [43.6108, 3.8767], "Bordeaux": [44.8378, -0.5792],
            "Lille": [50.6292, 3.0573], "Rennes": [48.1173, -1.6778], "Reims": [49.2583, 4.0317],
            "Le Havre": [49.4944, 0.1079], "Saint-Étienne": [45.4397, 4.3872], "Toulon": [43.1242, 5.9280],
            "Grenoble": [45.1885, 5.7245], "Dijon": [47.3220, 5.0415], "Angers": [47.4784, -0.5632],
            "Nîmes": [43.8367, 4.3601], "Villeurbanne": [45.7719, 4.8902], "Le Mans": [48.0061, 0.1996],
            "Aix-en-Provence": [43.5297, 5.4474], "Clermont-Ferrand": [45.7772, 3.0870], "Brest": [48.3904, -4.4861],
            "Limoges": [45.8336, 1.2611], "Tours": [47.3941, 0.6848], "Amiens": [49.8941, 2.2958],
            "Metz": [49.1193, 6.1757], "Besançon": [47.2378, 6.0241], "Perpignan": [42.6887, 2.8948]
        }

        # Récupérer la campagne sélectionnée pour l'affichage (partie droite)
        campagne_selectionnee = Campagne.query.get_or_404(id_campagne)
        chercheurs_mobilises = campagne_selectionnee.mobiliser
        
        # Récupérer TOUS les chercheurs pour le formulaire de création (partie gauche)
        tous_les_chercheurs = Chercheur.query.order_by(Chercheur.nom).all()
        
        # Préparer les données pour la carte
        toutes_les_campagnes = Campagne.query.all()
        campagnes_coords = [{"id": c.id_campagne, "lieu": c.lieu, "coords": lieux_coords.get(c.lieu)} for c in toutes_les_campagnes]

        return render_template(
                "campagne.html",
                campagne_selectionnee=campagne_selectionnee,
                chercheurs_mobilises=chercheurs_mobilises,
                tous_les_chercheurs=tous_les_chercheurs,
                campagnes_coords=campagnes_coords
        )

@app.route('/campagne/creer', methods=['POST'])
def creer_campagne():
    # 1. Récupérer les données du formulaire
    lieu = request.form.get('lieu')
    date_debut = request.form.get('date_debut')
    duree_jours = request.form.get('duree_jours')
    id_responsable = request.form.get('responsable')
    ids_chercheurs_mobilises = request.form.getlist('chercheurs')

    # 2. Créer la nouvelle campagne
    nouvelle_campagne = Campagne(
        lieu=lieu,
        date_debut=date_debut,
        duree_jour=int(duree_jours) if duree_jours else 0,
        idChercheurPatron=int(id_responsable),
        status_="Planifiée" # Statut par défaut
    )
    db.session.add(nouvelle_campagne)
    # On doit commit ici pour que nouvelle_campagne.id_campagne soit généré
    db.session.commit()

    # 3. Mobiliser les chercheurs sélectionnés (y compris le responsable)
    for chercheur_id in set(ids_chercheurs_mobilises + [id_responsable]):
        mobilisation = Mobiliser(id_campagne=nouvelle_campagne.id_campagne, idChercheur=int(chercheur_id))
        db.session.add(mobilisation)
    
    db.session.commit()
    flash(f"La campagne à {lieu} a été créée avec succès !", "success")
    return redirect(url_for('campagne', id_campagne=nouvelle_campagne.id_campagne))

@app.route('/page-fouille/')
def page_fouille():
        return render_template("page-fouille.html")

@app.route('/')
@app.route('/connexion/', methods=['GET', 'POST'])
def connexion():
    lg.warning('connexion à la page de connexion')
    form = ConnexionForm()
    client = None
    if not form.is_submitted():
        form.next.data = request.args.get('next')
    elif form.validate_on_submit():
        client = form.get_authenticated_client()
        if client:
            login_user(client)
            match client.role:
                case 'admin':
                    home_url = "home_admin"
                case 'chercheur':
                    home_url = "home_chercheur"
                case 'technique':
                    home_url = "home_technique"
            next = url_for(home_url)
            return redirect(next)
    return render_template("connexion.html", form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", "success")
    return redirect(url_for('connexion'))

@app.route('/inscription/', methods=['GET', 'POST'])
def inscription():
    form = InscriptionForm()
    if form.validate_on_submit():
        if not db.session.query(Chercheur).filter_by(identifiant=form.identifiant.data).first() and form.mot_de_passe.data == form.confirmation_mot_de_passe.data:
            from hashlib import sha256
            m = sha256()
            m.update(form.mot_de_passe.data.encode())
            new_client = Chercheur(
                prenom=form.prenom.data,
                nom=form.nom.data,
                identifiant=form.identifiant.data,
                mot_de_passe=m.hexdigest()
            )
            db.session.add(new_client)
            db.session.commit()
        return redirect(url_for('connexion'))
    return render_template("inscription.html", form=form)

@app.route('/home_chercheur/')
def home_chercheur():
    return render_template("home_chercheur.html",chercheur=current_user)

@app.route('/home_admin/')
def home_admin():
    return render_template("home_admin.html")

@app.route('/home_technique/')
def home_technique():
    return render_template("home_technique.html")

@app.route('/campagnes/')
def campagnes():
        return render_template("campagnes.html")

@app.route('/adn/')
def adn():
    return render_template("adn.html")

@app.route('/televersement/', methods=['GET', 'POST'])
@login_required
def televersement():
    from .forms import TeleversementForm
    from .models import Echantillon, Obtenir
    import os
    from werkzeug.utils import secure_filename
    
    form = TeleversementForm()
    
    if form.validate_on_submit():
        fichier = form.fichier_adn.data
        filename = secure_filename(fichier.filename)
        
        # Vérifier l'extension .adn
        if not filename.endswith('.adn'):
            flash("Le fichier doit avoir l'extension .adn", "error")
            return redirect(url_for('televersement'))
        
        # Créer le dossier uploads s'il n'existe pas
        upload_folder = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)
        
        # Sauvegarder le fichier
        filepath = os.path.join(upload_folder, filename)
        fichier.save(filepath)
        
        # Créer l'échantillon en base de données
        nouvel_echantillon = Echantillon(
            nom=form.nom.data,
            nom_fichier_sequence=filename,
            id_campagne=form.id_campagne.data
        )
        db.session.add(nouvel_echantillon)
        db.session.commit()
        
        # Créer la relation OBTENIR avec le chercheur actuel
        obtenir = Obtenir(
            idE=nouvel_echantillon.idE,
            idChercheur=current_user.idChercheur
        )
        db.session.add(obtenir)
        db.session.commit()
        
        flash(f"L'échantillon '{form.nom.data}' a été téléversé avec succès !", "success")
        return redirect(url_for('televersement'))
    
    return render_template("televersement.html", form=form)