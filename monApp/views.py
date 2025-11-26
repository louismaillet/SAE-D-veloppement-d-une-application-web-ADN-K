from .app import app
from flask import render_template, request, url_for, redirect, flash, session
# Import des modèles de la base de données
from .app import db
from .models import Campagne, Chercheur, Mobiliser, Plateforme, Appartenir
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

        # Dictionnaire pour mapper les habilitations à des icônes Font Awesome
        icones_habilitations = {
            'Manipulation génétique niveau 1': 'fa-dna',
            'Manipulation génétique niveau 2': 'fa-dna',
            'Biologie moléculaire': 'fa-atom',
            'Microbiologie': 'fa-bacterium',
            'Chimie organique': 'fa-flask',
            'Bioinformatique': 'fa-laptop-code',
            'Immunologie': 'fa-shield-virus',
            'Virologie': 'fa-virus',
            'Culture cellulaire': 'fa-vial',
            'Spectroscopie': 'fa-wave-square',
            'Chromatographie': 'fa-chart-bar',
            'Microscopie électronique': 'fa-microscope',
            'PCR et séquençage': 'fa-dna',
            'Protéomique': 'fa-project-diagram',
            'Génomique': 'fa-dna'
        }

        # Récupérer la campagne sélectionnée pour l'affichage (partie droite)
        campagne_selectionnee = Campagne.query.get_or_404(id_campagne)
        chercheurs_mobilises = campagne_selectionnee.mobiliser
        
        # Récupérer TOUS les chercheurs pour le formulaire de création (partie gauche)
        tous_les_chercheurs = Chercheur.query.order_by(Chercheur.nom).all()

        # Chercheurs déjà mobilisés pour cette campagne
        chercheurs_mobilises_ids = [m.idChercheur for m in chercheurs_mobilises]
        chercheurs_disponibles = [c for c in tous_les_chercheurs if c.idChercheur not in chercheurs_mobilises_ids]

        # Préparer les données des plateformes pour la carte
        toutes_les_plateformes = Plateforme.query.all()
        plateformes_coords = []
        for p in toutes_les_plateformes:
            # Pour la démo, on assigne des coordonnées aléatoires dans la région de la Sologne
            # Dans une vraie application, ces coordonnées viendraient de la base de données
            plateformes_coords.append({
                "id": p.idPlate,
                "nom": p.nom,
                "latitude": 47.1 + (p.idPlate % 8) * 0.1 + (hash(p.nom) % 100) / 1000.0,
                "longitude": 1.2 + (p.idPlate % 15) * 0.1 + (hash(p.nom) % 100) / 1000.0,
            })

        # Récupérer toutes les campagnes existantes pour vérifier les dates de réservation
        toutes_les_campagnes = Campagne.query.options(db.joinedload(Campagne.appartenir)).all()
        campagnes_existantes = []
        for c in toutes_les_campagnes:
            # On ne prend que les campagnes qui ont une date de début et des plateformes
            if c.date_debut and c.appartenir:
                campagnes_existantes.append({
                    'id_campagne': c.id_campagne,
                    'date_debut': c.date_debut.isoformat(),
                    'duree_jours': c.duree_jour,
                    'plateformes': [{'id_plateforme': a.idPlate} for a in c.appartenir]
                })


        return render_template(
                "campagne.html",
                campagne_selectionnee=campagne_selectionnee,
                chercheurs_mobilises=chercheurs_mobilises,
                tous_les_chercheurs=tous_les_chercheurs,
                chercheurs_disponibles=chercheurs_disponibles,
                plateformes_coords=plateformes_coords,
                icones_habilitations=icones_habilitations,
                campagnes_existantes=campagnes_existantes
        )

@app.route('/campagne/creer', methods=['POST'])
@login_required
def creer_campagne():
    from datetime import datetime
    data = request.get_json()
    campagne_id = data.get('campagne_id')
    start_date_str = data.get('start_date')
    end_date_str = data.get('end_date')
    plateforme_id = data.get('plateforme_id')

    if not all([campagne_id, start_date_str, end_date_str, plateforme_id]):
        return {"success": False, "error": "Données manquantes"}, 400

    try:
        campagne = Campagne.query.get(campagne_id)
        if not campagne:
            return {"success": False, "error": "Campagne non trouvée"}, 404

        start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00')).date()
        end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00')).date()

        campagne.date_debut = start_date
        campagne.duree_jours = (end_date - start_date).days + 1
        campagne.statut = 'Planifiée'
        campagne.idChercheurPatron = current_user.idChercheur

        appartenance = Appartenir(id_campagne=campagne.id_campagne, idPlate=int(plateforme_id))
        db.session.add(appartenance)

        db.session.commit()
        return {"success": True, "redirect_url": url_for('home_chercheur')}
    except Exception as e:
        db.session.rollback()
        return {"success": False, "error": str(e)}, 500

@app.route('/campagne/ajouter_chercheurs/<int:id_campagne>', methods=['POST'])
@login_required
def ajouter_chercheurs_campagne(id_campagne):
    campagne = Campagne.query.get_or_404(id_campagne)
    # Gère l'ajout depuis une liste (getlist) ou un seul ajout (get)
    ids_chercheurs_a_ajouter_list = request.form.getlist('chercheurs_a_ajouter')
    id_chercheur_unique = request.form.get('chercheur_id')

    if not ids_chercheurs_a_ajouter_list and not id_chercheur_unique:
        flash("Veuillez sélectionner au moins un chercheur à ajouter.", "warning")
        return redirect(url_for('campagne', id_campagne=id_campagne))

    try:
        chercheurs_ids = ids_chercheurs_a_ajouter_list + ([id_chercheur_unique] if id_chercheur_unique else [])
        for chercheur_id in chercheurs_ids:
            if chercheur_id: # S'assurer que l'ID n'est pas vide
                mobilisation = Mobiliser(id_campagne=campagne.id_campagne, idChercheur=int(chercheur_id))
                db.session.add(mobilisation)
        db.session.commit()
        flash(f"Chercheur(s) ajouté(s) avec succès à la campagne {campagne.lieu}.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'ajout des chercheurs : {e}", "danger")

    return redirect(url_for('campagne', id_campagne=id_campagne))

@app.route('/page-fouille/')
@app.route('/page-fouille/<int:id_campagne>')
def page_fouille(id_campagne=None):
        if not id_campagne:
            return render_template("page-fouille.html", campagne=None)
        campagne = Campagne.query.get_or_404(id_campagne)
        return render_template("page-fouille.html", campagne=campagne)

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
