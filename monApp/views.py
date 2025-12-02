from hashlib import sha256
# Disable inconsistent-quotes warnings for this views module where both
# single and double quotes are used intentionally (French strings contain
# apostrophes which are easier to keep with double-quoted literals).
# pylint: disable=inconsistent-quotes

# obliger de mettre ca ca fait gagner +1.5 de coverage car ca permet de modifier les ""
from flask import render_template, request, url_for, redirect, flash
from .app import app, db
from .models import Campagne, Chercheur, Mobiliser, Materiel, Utiliser, Habilitation, Posseder, Requerir, Plateforme, Appartenir, BudgetMensuel, Echantillon, Maintenance, Necessiter, Obtenir
import logging as lg
from .forms import ConnexionForm, CreationPlateformeForm
from flask_login import login_user, logout_user, login_required, current_user
from functools import wraps
from collections import defaultdict
from datetime import datetime
import sys
import os
from decimal import Decimal
from sqlalchemy import or_, func, extract
from sqlalchemy.exc import OperationalError
from .forms import TeleversementForm
from werkzeug.utils import secure_filename

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(__file__)), 'adn'))
from adn import Adn, fichier_to_lst, reconstruire_arbre


def admin_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash("Vous n'avez pas les droits pour accéder à cette page.",
                  "error")
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated_function


def technique_required(f):

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'technique':
            flash("Vous n'avez pas les droits pour accéder à cette page.",
                  "error")
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated_function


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


@app.route('/campagne/')
@app.route('/campagne/<int:id_campagne>', methods=['GET', 'POST'])
def campagne(id_campagne=None):

    if id_campagne:
        campagne_selectionnee = Campagne.query.get_or_404(id_campagne)
    else:
        campagne_selectionnee = Campagne(nom="Nouvelle Campagne")

    chercheurs_mobilises = campagne_selectionnee.mobiliser

    tous_les_chercheurs = Chercheur.query.order_by(Chercheur.nom).all()

    chercheurs_mobilises_ids = [m.idChercheur for m in chercheurs_mobilises]
    chercheurs_disponibles = [
        c for c in tous_les_chercheurs
        if c.idChercheur not in chercheurs_mobilises_ids
    ]

    toutes_les_plateformes = Plateforme.query.all()

    for chercheur in chercheurs_disponibles:
        chercheur.habilitations_ids = ",".join(
            str(p.idH) for p in chercheur.posseder)

    for plateforme in toutes_les_plateformes:
        plateforme.habilitations_requises_ids = ",".join(
            str(r.idH) for r in plateforme.requerir)

    return render_template("campagne.html",
                           campagne_selectionnee=campagne_selectionnee,
                           chercheurs_mobilises=chercheurs_mobilises,
                           tous_les_chercheurs=tous_les_chercheurs,
                           chercheurs_disponibles=chercheurs_disponibles,
                           toutes_les_plateformes=toutes_les_plateformes,
                           chercheur=current_user)


@app.route('/campagne/creer', methods=['POST'])
@login_required
def creer_campagne():
    lg.warning('Entrée dans creer_campagne — méthode appelée')
    lg.warning(f'Request.form keys: {list(request.form.keys())}')
    for key, value in request.form.items():
        lg.warning(f'Form data - {key}: {value}')
    nom_campagne = request.form.get('nom_campagne')
    start_date_str = request.form.get('start_date')
    end_date_str = request.form.get('end_date')
    start_date = datetime.fromisoformat(start_date_str.replace(
        'Z', '+00:00')).date()
    end_date = datetime.fromisoformat(end_date_str.replace('Z',
                                                           '+00:00')).date()
    lg.warning(int((end_date - start_date).days + 1))

    campagne = Campagne(nom=nom_campagne,
                        budget=0.0,
                        date_debut=start_date,
                        duree_jour=int((end_date - start_date).days + 1),
                        statut="En attente",
                        idChercheurPatron=current_user.idChercheur)
    db.session.add(campagne)
    db.session.flush()

    plateforme_id = request.form.get('plateforme_id')
    if not plateforme_id:
        db.session.rollback()
        flash("Aucune plateforme sélectionnée.", "error")
        return redirect(url_for('campagne'))

    try:
        plateforme_obj = Plateforme.query.get(int(plateforme_id))
    except Exception:
        plateforme_obj = None

    if not plateforme_obj:
        db.session.rollback()
        flash("Plateforme introuvable.", "error")
        return redirect(url_for('campagne'))

    appartenance = Appartenir(id_campagne=campagne.id_campagne,
                              idPlate=plateforme_obj.idPlate)
    db.session.add(appartenance)

    chercheurs_a_ajouter_ids = request.form.getlist('chercheurs_a_ajouter')
    if plateforme_obj.minNbPers and len(
            chercheurs_a_ajouter_ids) > plateforme_obj.minNbPers:
        db.session.rollback()
        flash(
            f"Erreur : Le nombre de chercheurs ({len(chercheurs_a_ajouter_ids)}) "
            f"dépasse la capacité de la plateforme '{plateforme_obj.nom}' "
            f"({plateforme_obj.minNbPers}).", "error")
        return redirect(url_for('campagne'))

    for chercheur_id in chercheurs_a_ajouter_ids:
        if not chercheur_id:
            continue
        try:
            cid = int(chercheur_id)
        except ValueError:
            continue
        if Chercheur.query.get(cid):
            mobilisation = Mobiliser(id_campagne=campagne.id_campagne,
                                     idChercheur=cid)
            db.session.add(mobilisation)

    try:
        db.session.commit()
        lg.warning(f"Campagne '{nom_campagne}' créée avec succès par "
                   f"l'utilisateur {current_user.identifiant}.")
        flash("Campagne créée avec succès !", "success")
        return redirect(url_for('home_chercheur'))
    except OperationalError as e:
        db.session.rollback()
        if 'plateforme est déjà mobilisée' in str(e):
            flash(
                "Impossible de créer la campagne : " \
                "la plateforme sélectionnée est déjà utilisée sur ces dates.",
                "error")
        else:
            flash(f"Une erreur de base de données est survenue : {e}", "error")
        return redirect(url_for('campagne'))


@app.route('/campagne/ajouter_chercheurs/<int:id_campagne>', methods=['POST'])
@login_required
def ajouter_chercheurs_campagne(id_campagne):
    campagne = Campagne.query.get_or_404(id_campagne)
    ids_chercheurs_a_ajouter_list = request.form.getlist(
        'chercheurs_a_ajouter')
    id_chercheur_unique = request.form.get('chercheur_id')

    if not ids_chercheurs_a_ajouter_list and not id_chercheur_unique:
        flash("Veuillez sélectionner au moins un chercheur à ajouter.",
              "warning")
        return redirect(url_for('campagne', id_campagne=id_campagne))

    try:
        chercheurs_ids = ids_chercheurs_a_ajouter_list + (
            [id_chercheur_unique] if id_chercheur_unique else [])
        for chercheur_id in chercheurs_ids:
            if chercheur_id:
                mobilisation = Mobiliser(id_campagne=campagne.id_campagne,
                                         idChercheur=int(chercheur_id))
                db.session.add(mobilisation)
        db.session.commit()
        flash(
            f"Chercheur(s) ajouté(s) avec succès à la campagne {campagne.nom}.",
            "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'ajout des chercheurs : {e}", "danger")

    return redirect(url_for('campagne', id_campagne=id_campagne))


@app.route('/page-fouille/<int:id_campagne>')
def page_fouille(id_campagne):
    campagne_info = Campagne.query.get(id_campagne)

    if not campagne_info:
        flash(f"Campagne {id_campagne} non trouvée.", "error")
        return redirect(url_for('index'))

    equipe = Chercheur.query.join(Mobiliser).filter(
        Mobiliser.id_campagne == id_campagne).all()

    outils = Materiel.query.join(Utiliser).filter(
        Utiliser.id_campagne == id_campagne).all()

    echantillons = campagne_info.echantillons if campagne_info else []

    calculated_budget = Decimal('0.0')
    duree = campagne_info.duree_jour or 0

    cout_chercheurs = sum(c.salaire_par_jour for c in equipe
                          if c.salaire_par_jour)
    calculated_budget += Decimal(cout_chercheurs) * Decimal(duree)

    cout_materiel = sum(o.prix for o in outils if o.prix)
    calculated_budget += Decimal(cout_materiel)

    plateformes = Plateforme.query.join(Appartenir).filter(
        Appartenir.id_campagne == id_campagne).all()
    cout_plateformes = sum(p.cout_par_jour for p in plateformes
                           if p.cout_par_jour)
    calculated_budget += Decimal(cout_plateformes) * Decimal(duree)

    return render_template("page-fouille.html",
                           campagne=campagne_info,
                           equipe=equipe,
                           outils=outils,
                           echantillons=echantillons,
                           calculated_budget=calculated_budget)


@app.route('/page-fouille/<int:id_campagne>/select-chercheur')
def select_chercheur(id_campagne):
    campagne_info = Campagne.query.get(id_campagne)
    equipe = Chercheur.query.join(Mobiliser).filter(
        Mobiliser.id_campagne == id_campagne).all()
    equipe_ids = [chercheur.idChercheur for chercheur in equipe]

    plateformes = Plateforme.query.join(Appartenir).filter(
        Appartenir.id_campagne == id_campagne).all()

    required_habilitations_ids = set()
    for plateforme in plateformes:
        habilitations = Habilitation.query.join(Requerir).filter(
            Requerir.idPlate == plateforme.idPlate).all()
        for h in habilitations:
            required_habilitations_ids.add(h.idH)

    compatible_chercheurs = []
    if required_habilitations_ids:
        all_chercheurs = Chercheur.query.filter(
            Chercheur.idChercheur.notin_(equipe_ids)).all()
        for chercheur in all_chercheurs:
            chercheur_habilitations_ids = {p.idH for p in chercheur.posseder}
            if not required_habilitations_ids.isdisjoint(
                    chercheur_habilitations_ids):
                compatible_chercheurs.append(chercheur)
    else:
        compatible_chercheurs = Chercheur.query.filter(
            Chercheur.idChercheur.notin_(equipe_ids)).all()

    return render_template("add_chercheur.html",
                           campagne=campagne_info,
                           compatible_chercheurs=compatible_chercheurs)


@app.route('/campagne/<int:id_campagne>/retirer-chercheur/<int:id_chercheur>',
           methods=['POST'])
def retirer_chercheur(id_campagne, id_chercheur):
    mobilisation = Mobiliser.query.filter_by(id_campagne=id_campagne,
                                             idChercheur=id_chercheur).first()
    if mobilisation:
        db.session.delete(mobilisation)
        db.session.commit()
        flash("Chercheur retiré de la campagne.", "success")
    else:
        flash("Ce chercheur n'est pas mobilisé sur cette campagne.", "error")
    return redirect(url_for('page_fouille', id_campagne=id_campagne))


@app.route('/ajouter-materiel/<int:id_campagne>', methods=['GET', 'POST'])
def ajouter_materiel(id_campagne):
    campagne = Campagne.query.get_or_404(id_campagne)
    materiels_utilises_ids = [
        u.idMat
        for u in Utiliser.query.filter_by(id_campagne=id_campagne).all()
    ]
    materiels_disponibles = Materiel.query.filter(
        ~Materiel.idMat.in_(materiels_utilises_ids)).all()
    if request.method == 'POST':
        id_mat = request.form.get('idMat')
        if id_mat:
            if Utiliser.query.filter_by(id_campagne=id_campagne,
                                        idMat=id_mat).first():
                flash("Ce matériel est déjà utilisé dans la campagne.",
                      "error")
            else:
                db.session.add(Utiliser(id_campagne=id_campagne, idMat=id_mat))
                db.session.commit()
                flash("Matériel ajouté à la campagne.", "success")
        return redirect(url_for('ajouter_materiel', id_campagne=id_campagne))
    return render_template('ajouter_materiel.html',
                           campagne=campagne,
                           materiels_disponibles=materiels_disponibles)


@app.route('/retirer-materiel/<int:id_campagne>/<int:id_materiel>',
           methods=['POST'])
def retirer_materiel(id_campagne, id_materiel):
    utilisation = Utiliser.query.filter_by(id_campagne=id_campagne,
                                           idMat=id_materiel).first()
    if utilisation:
        db.session.delete(utilisation)
        db.session.commit()
        flash("Matériel retiré de la campagne.", "success")
    else:
        flash("Ce matériel n'est pas associé à la campagne.", "error")
    return redirect(url_for('ajouter_materiel', id_campagne=id_campagne))


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", "success")
    return redirect(url_for('connexion'))


@app.route('/inscription/', methods=['GET', 'POST'])
def inscription():
    if request.method == 'POST':
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        identifiant = request.form.get('identifiant')
        mdp = request.form.get('mdp')
        confirmation_mdp = request.form.get('confirmation_mdp')
        tarif_horaire = request.form.get('tarif_horaire')

        if not all(
            [nom, prenom, identifiant, mdp, confirmation_mdp, tarif_horaire]):
            flash("Tous les champs sont obligatoires.", "error")
            return render_template("inscription.html")

        if mdp != confirmation_mdp:
            flash("Les mots de passe ne correspondent pas.", "error")
            return render_template("inscription.html")

        chercheur_existant = Chercheur.query.filter_by(
            identifiant=identifiant).first()
        if chercheur_existant:
            flash(
                "Cet identifiant est déjà utilisé. Veuillez en choisir un autre.",
                "error")
            return render_template("inscription.html")

        m = sha256()
        m.update(mdp.encode())
        mdp_hash = m.hexdigest()

        try:
            new_client = Chercheur(prenom=prenom,
                                   nom=nom,
                                   identifiant=identifiant,
                                   mot_de_passe=mdp_hash,
                                   salaire_par_jour=Decimal(tarif_horaire),
                                   role='chercheur')
            db.session.add(new_client)
            db.session.commit()
            flash(
                "Votre compte a été créé avec succès ! Vous pouvez maintenant vous connecter.",
                "success")
            return redirect(url_for('connexion'))
        except Exception as e:
            db.session.rollback()
            flash(
                f"Une erreur est survenue lors de la création du compte : {e}",
                "error")
            return render_template("inscription.html")

    return render_template("inscription.html")


@app.route('/home_chercheur/')
def home_chercheur():
    return render_template("home_chercheur.html", chercheur=current_user)


@app.route('/home_admin/')
def home_admin():
    campagnes_en_planifie = Campagne.query.filter_by(
        statut="Planifiée").limit(5).all()

    return render_template("home_admin.html",
                           campagnes_en_planifie=campagnes_en_planifie)


@app.route('/budget_mensuel/', methods=['GET', 'POST'])
@admin_required
def budget_mensuel():
    if request.method == 'POST':
        mois = request.form.get('mois')
        annee = request.form.get('annee')
        montant_budget = request.form.get('montant_budget')

        budget_utilise = db.session.query(func.sum(Campagne.budget)).filter(
            extract('month', Campagne.date_debut) == int(mois),
            extract('year', Campagne.date_debut) == int(annee), Campagne.statut
            != 'En attente').scalar()
        budget_utilise = float(budget_utilise) if budget_utilise else 0.0

        budget_existant = BudgetMensuel.query.filter_by(
            mois=int(mois), annee=int(annee)).first()

        if budget_existant:
            if float(montant_budget) < budget_utilise:
                flash(
                    f"Erreur : Impossible de modifier le budget à {montant_budget}€."
                    f"Le budget déjà utilisé pour ce mois est de {budget_utilise:.2f}€."
                    f"Vous devez définir un budget supérieur ou égal au budget utilisé.",
                    "danger")
                return redirect(url_for('budget_mensuel'))

            budget_existant.montant_budget = float(montant_budget)
            flash(f"Budget pour {mois}/{annee} mis à jour avec succès !",
                  "success")
        else:
            if float(montant_budget) < budget_utilise:
                flash(
                    f"Erreur : Impossible de créer un budget de {montant_budget}€."
                    f"Le budget déjà utilisé pour ce mois est de {budget_utilise:.2f}€."
                    f"Vous devez définir un budget supérieur ou égal au budget utilisé.",
                    "danger")
                return redirect(url_for('budget_mensuel'))

            nouveau_budget = BudgetMensuel(
                mois=int(mois),
                annee=int(annee),
                montant_budget=float(montant_budget))
            db.session.add(nouveau_budget)
            flash(f"Budget pour {mois}/{annee} créé avec succès !", "success")

        db.session.commit()
        return redirect(url_for('budget_mensuel'))

    annee_selectionnee = request.args.get('annee_filtre', type=int)
    query = BudgetMensuel.query
    if annee_selectionnee:
        query = query.filter_by(annee=annee_selectionnee)
    budgets = query.order_by(BudgetMensuel.annee.desc(),
                             BudgetMensuel.mois.desc()).all()
    annees_disponibles = db.session.query(
        BudgetMensuel.annee).distinct().order_by(
            BudgetMensuel.annee.desc()).all()
    annees_disponibles = [a[0] for a in annees_disponibles]

    for budget in budgets:
        somme = db.session.query(func.sum(Campagne.budget)).filter(
            extract('month', Campagne.date_debut) == budget.mois,
            extract('year', Campagne.date_debut) == budget.annee,
            Campagne.statut != 'En attente').scalar()
        budget.utilise = float(somme) if somme else 0.0

    current_year = datetime.now().year
    return render_template("budget_mensuel.html",
                           budgets=budgets,
                           current_year=current_year,
                           annees_disponibles=annees_disponibles,
                           annee_selectionnee=annee_selectionnee)


@app.route('/home_technique/')
def home_technique():
    return render_template("home_technique.html")


@app.route('/recherche-campagne/')
def recherche_campagne():
    search_term = request.args.get('rech')
    if search_term:
        lst_campagnes = db.session.query(Campagne).filter(
            or_(Campagne.nom.like(f'%{search_term}%'))).all()

    else:
        lst_campagnes = db.session.query(Campagne).all()
    filtre = request.args.get('tri')
    if filtre == 'recent':
        lst_campagnes.sort(key=lambda x: x.date_debut, reverse=False)
    elif filtre == 'ancien':
        lst_campagnes.sort(key=lambda x: x.date_debut, reverse=True)
    return render_template("recherche_campagne.html",
                           lst_campagnes=lst_campagnes,
                           filtre=filtre)


@app.route('/detail-campagne/<int:id_campagne>')
def detail_campagne(id_campagne):
    campagne = Campagne.query.get_or_404(id_campagne)
    return render_template('detail_campagne.html', campagne=campagne)


@app.route('/televersement/', methods=['GET', 'POST'])
@login_required
def televersement():
    form = TeleversementForm()

    if form.validate_on_submit():
        fichier = form.fichier_adn.data
        filename = secure_filename(fichier.filename)

        if not filename.endswith('.adn'):
            flash("Le fichier doit avoir l'extension .adn", "error")
            return redirect(url_for('televersement'))

        upload_folder = os.path.join(app.root_path, 'static', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, filename)
        fichier.save(filepath)

        nouvel_echantillon = Echantillon(nom=form.nom.data,
                                         nom_fichier_sequence=filename,
                                         id_campagne=form.id_campagne.data)
        db.session.add(nouvel_echantillon)
        db.session.commit()
        obtenir = Obtenir(idE=nouvel_echantillon.idE,
                          idChercheur=current_user.idChercheur)
        db.session.add(obtenir)
        db.session.commit()

        flash(f"L'échantillon '{form.nom.data}' a été téléversé avec succès !",
              "success")
        return redirect(url_for('televersement'))

    return render_template("televersement.html", form=form)


@app.route('/gestion-habilitations/', methods=['GET', 'POST'])
@technique_required
def gestion_habilitations():
    q = request.args.get('q', '').strip()
    selected_id = request.args.get('id')
    lst_chercheurs = []
    if q:
        lst_chercheurs = Chercheur.query.filter(
            or_(Chercheur.nom.ilike(f"%{q}%"),
                Chercheur.prenom.ilike(f"%{q}%"),
                Chercheur.identifiant.ilike(f"%{q}%"))).order_by(
                    Chercheur.nom).all()
    chercheur = None
    toutes_habilitations = Habilitation.query.order_by(
        Habilitation.types).all()
    habilitations_possedees_ids = []
    if request.method == 'POST':
        chercheur_id = request.form.get('chercheur_id')
        if not chercheur_id:
            flash("Aucun chercheur sélectionné.", 'error')
            return redirect(url_for('gestion_habilitations'))
        chercheur = Chercheur.query.get(int(chercheur_id))
        if not chercheur:
            flash("Chercheur introuvable.", 'error')
            return redirect(url_for('gestion_habilitations'))
        selected_h = request.form.getlist('habilitations')
        db.session.query(Posseder).filter_by(
            idChercheur=chercheur.idChercheur).delete()
        for hid in selected_h:
            try:
                h_id = int(hid)
            except ValueError:
                continue
            newp = Posseder(idChercheur=chercheur.idChercheur, idH=h_id)
            db.session.add(newp)
        db.session.commit()
        flash(
            f"Habilitations mises à jour pour {chercheur.prenom} {chercheur.nom}.",
            'success')
        return redirect(
            url_for('gestion_habilitations', id=chercheur.idChercheur))
    if selected_id:
        chercheur = Chercheur.query.get(int(selected_id))
        if chercheur:
            habilitations_possedees_ids = [p.idH for p in chercheur.posseder]
    return render_template(
        'gestion_habilitations.html',
        lst_chercheurs=lst_chercheurs,
        chercheur=chercheur,
        toutes_habilitations=toutes_habilitations,
        habilitations_possedees_ids=habilitations_possedees_ids,
        q=q)


@app.route('/campagne-a-validee/')
def campagne_validee():
    mois_trad = {
        1: "Janvier",
        2: "Février",
        3: "Mars",
        4: "Avril",
        5: "Mai",
        6: "Juin",
        7: "Juillet",
        8: "Août",
        9: "Septembre",
        10: "Octobre",
        11: "Novembre",
        12: "Décembre"
    }

    campagnes = Campagne.query.filter_by(statut="En attente").all()

    campagnes_par_mois = defaultdict(list)
    budget_utilise_par_mois = defaultdict(float)

    for campagne in campagnes:
        if campagne.date_debut:
            mois_int = campagne.date_debut.month
            annee = campagne.date_debut.year

            # Trad
            mois_en_francais = mois_trad.get(mois_int, "Mois Inconnu")
            mois_annee = f"{mois_en_francais} {annee}"

            campagnes_par_mois[mois_annee].append(campagne)

            mois = campagne.date_debut.month
            annee = campagne.date_debut.year

            budget_utilise = db.session.query(func.sum(
                Campagne.budget)).filter(
                    extract('month', Campagne.date_debut) == mois,
                    extract('year', Campagne.date_debut) == annee,
                    Campagne.statut == "Validee").scalar() or 0

            budget_utilise_par_mois[mois_annee] = float(budget_utilise)

    budgets_mensuels = {}
    for mois_annee, campagnes_list in campagnes_par_mois.items():
        if campagnes_list:
            mois = campagnes_list[0].date_debut.month
            annee = campagnes_list[0].date_debut.year

            budget_mensuel = BudgetMensuel.query.filter_by(
                mois=mois, annee=annee).first()
            if budget_mensuel:
                budgets_mensuels[mois_annee] = float(
                    budget_mensuel.montant_budget)
            else:
                budgets_mensuels[mois_annee] = 0

    return render_template("campagne_a_validee.html",
                           campagnes_par_mois=campagnes_par_mois,
                           budget_utilise_par_mois=budget_utilise_par_mois,
                           budgets_mensuels=budgets_mensuels)


@app.route('/campagne/<int:id_campagne>/changer-statut', methods=['POST'])
def changer_statut_campagne(id_campagne):
    campagne = Campagne.query.get(id_campagne)

    mois = campagne.date_debut.month
    annee = campagne.date_debut.year

    budget_utilise = db.session.query(func.sum(Campagne.budget)).filter(
        extract('month', Campagne.date_debut) == mois,
        extract('year', Campagne.date_debut) == annee, Campagne.statut
        == "Validee").scalar() or 0

    budget_mensuel = db.session.query(BudgetMensuel).filter_by(
        mois=mois, annee=annee).first()

    if not budget_mensuel:
        return redirect(url_for('.campagne_validee'))

    if budget_utilise + campagne.budget > budget_mensuel.montant_budget:
        return redirect(url_for('.campagne_validee'))

    campagne.statut = "Validee"
    db.session.commit()
    return redirect(url_for('.campagne_validee'))


@app.route('/comparaison_adn/', methods=['GET', 'POST'])
@login_required
def comparaison_adn():
    echantillons = Echantillon.query.all()

    resultat = None
    echantillon1 = None
    echantillon2 = None

    if request.method == 'POST':
        id_ech1 = request.form.get('echantillon1')
        id_ech2 = request.form.get('echantillon2')

        if not id_ech1 or not id_ech2:
            flash("Veuillez sélectionner deux échantillons.", "danger")
            return redirect(url_for('comparaison_adn'))

        if id_ech1 == id_ech2:
            flash("Veuillez sélectionner deux échantillons différents.",
                  "danger")
            return redirect(url_for('comparaison_adn'))

        echantillon1 = Echantillon.query.get_or_404(int(id_ech1))
        echantillon2 = Echantillon.query.get_or_404(int(id_ech2))

        try:
            upload_folder = os.path.join(app.root_path, 'static', 'uploads')
            fichier1 = os.path.join(upload_folder,
                                    echantillon1.nom_fichier_sequence)
            fichier2 = os.path.join(upload_folder,
                                    echantillon2.nom_fichier_sequence)

            if not os.path.exists(fichier1):
                flash(
                    f"Fichier ADN introuvable pour l'échantillon {echantillon1.nom}",
                    "danger")
                return redirect(url_for('comparaison_adn'))

            if not os.path.exists(fichier2):
                flash(
                    f"Fichier ADN introuvable pour l'échantillon {echantillon2.nom}",
                    "danger")
                return redirect(url_for('comparaison_adn'))

            sequence1 = fichier_to_lst(fichier1)
            sequence2 = fichier_to_lst(fichier2)
            MAX_LENGTH = 10000
            taille_complete1 = len(sequence1)
            taille_complete2 = len(sequence2)

            if len(sequence1) > MAX_LENGTH or len(sequence2) > MAX_LENGTH:
                adn1 = Adn(len(sequence1))
                adn1.sequence = sequence1
                adn2 = Adn(len(sequence2))
                adn2.sequence = sequence2
                distance_lev = Adn.distance_naif(adn1, adn2)
                methode_calcul = "naïve (alignement direct)"
            else:
                adn1 = Adn(len(sequence1))
                adn1.sequence = sequence1
                adn2 = Adn(len(sequence2))
                adn2.sequence = sequence2
                distance_lev = Adn.distance_levenshtein(adn1, adn2)
                methode_calcul = "Levenshtein (édition)"

            max_len = max(taille_complete1, taille_complete2)
            similarite = ((max_len - distance_lev) / max_len *
                          100) if max_len > 0 else 0
            resultat = {
                'distance_levenshtein': distance_lev,
                'similarite': similarite,
                'taille1': taille_complete1,
                'taille2': taille_complete2,
                'diff_taille': abs(taille_complete1 - taille_complete2),
                'sequence1_preview': ''.join(sequence1[:100]),
                'sequence2_preview': ''.join(sequence2[:100]),
                'methode': methode_calcul
            }

        except Exception as e:
            flash(f"Erreur lors de la comparaison : {str(e)}", "danger")
            return redirect(url_for('comparaison_adn'))

    return render_template("comparaison_adn.html",
                           echantillons=echantillons,
                           resultat=resultat,
                           echantillon1=echantillon1,
                           echantillon2=echantillon2)


@app.route('/ajoute-technique', methods=['GET', 'POST'])
@admin_required
def ajoute_technique():
    if request.method == 'POST':
        identifiant = request.form.get('identifiant')
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        mdp = request.form.get('mdp')
        tarif_horaire = request.form.get('tarif_horaire')

        try:
            m = sha256()
            m.update(mdp.encode())
            hashed = m.hexdigest()
            nouveau_technique = Chercheur(
                nom=nom,
                prenom=prenom,
                identifiant=identifiant,
                mot_de_passe=hashed,
                role='technique',
                salaire_par_jour=float(tarif_horaire))

            db.session.add(nouveau_technique)
            db.session.commit()

            return redirect(url_for('home_admin'))

        except Exception:
            db.session.rollback()
            flash(
                f"Erreur lors de l'ajout du personnel technique.{ Exception }",
                "danger")

    return render_template('ajoute_technique.html')


@app.route('/parametres/')
@login_required
def parametres():
    return render_template('parametres.html')


@app.route(
    "/page-fouille/<int:id_campagne>/ajouter-chercheur/<int:id_chercheur>",
    methods=['POST'])
def ajouter_chercheur_fouille(id_campagne, id_chercheur):
    deja_mobilise = Mobiliser.query.filter_by(
        id_campagne=id_campagne, idChercheur=id_chercheur).first()
    if deja_mobilise:
        flash("Ce chercheur est déjà mobilisé sur cette campagne.", "warning")
        return redirect(url_for('page_fouille', id_campagne=id_campagne))
    try:
        mobilisation = Mobiliser(id_campagne=id_campagne,
                                 idChercheur=id_chercheur)
        db.session.add(mobilisation)
        db.session.commit(
        )  #  Ici le Trigger SQL peut bloquer si le chercheur est occupé ailleurs
        flash("Chercheur ajouté avec succès !", "success")
    except OperationalError as e:
        db.session.rollback()
        if '1644' in str(e):
            flash(
                "Impossible : Ce chercheur est déjà occupé sur une autre campagne !",
                "danger")
        else:
            raise e
    return redirect(url_for('page_fouille', id_campagne=id_campagne))


@app.route('/reconstruction_arbre/', methods=['GET', 'POST'])
@login_required
def reconstruction_arbre():
    echantillons = Echantillon.query.order_by(Echantillon.nom).all()
    arbre_resultat = None
    echantillons_selectionnes = []

    if request.method == 'POST':
        ids_echantillons = request.form.getlist('echantillons')
        echantillons_selectionnes = [int(id) for id in ids_echantillons]

        if len(ids_echantillons) < 2:
            flash(
                "Veuillez sélectionner au moins deux échantillons pour construire un arbre.",
                "danger")
            return render_template(
                "reconstruction_arbre.html",
                echantillons=echantillons,
                arbre_resultat=None,
                echantillons_selectionnes=echantillons_selectionnes)

        echantillons_a_traiter = Echantillon.query.filter(
            Echantillon.idE.in_(ids_echantillons)).all()

        sequences_adn = []
        upload_folder = os.path.join(app.root_path, 'static', 'uploads')

        try:
            for ech in echantillons_a_traiter:
                filepath = os.path.join(upload_folder,
                                        ech.nom_fichier_sequence)
                if not os.path.exists(filepath):
                    flash(
                        f"Fichier ADN introuvable pour l'échantillon '{ech.nom}'",
                        "danger")
                    return redirect(url_for('reconstruction_arbre'))

                sequence_lst = fichier_to_lst(filepath)
                adn_obj = Adn(len(sequence_lst))
                adn_obj.sequence = sequence_lst
                adn_obj.nom_espece = ech.nom
                sequences_adn.append(adn_obj)

            methode_distance = request.form.get('distance_func', 'naif')
            if methode_distance == 'levenshtein':
                fonction_distance = Adn.distance_levenshtein
            else:
                fonction_distance = Adn.distance_naif

            racine_arbre = reconstruire_arbre(sequences_adn, fonction_distance)
            arbre_resultat = repr(racine_arbre)

        except Exception as e:
            flash(
                f"Une erreur est survenue lors de la reconstruction de l'arbre : {str(e)}",
                "danger")
            lg.error(f"Erreur reconstruction arbre: {e}")

    return render_template("reconstruction_arbre.html",
                           echantillons=echantillons,
                           arbre_resultat=arbre_resultat,
                           echantillons_selectionnes=echantillons_selectionnes)


@app.route('/maintenance/')
@technique_required
def maintenance():
    plateformes = Plateforme.query.order_by(
        Plateforme.jour_avant_maintenance).all()
    return render_template('maintenance.html', plateformes=plateformes)


@app.route('/maintenance/planifier/<int:idPlate>', methods=['POST'])
@technique_required
def planifier_maintenance(idPlate):
    try:
        nouvelle = Maintenance(dateRealise=datetime.now().date(),
                               commentaire=request.form.get(
                                   'commentaire', 'Planifiée via interface'))
        db.session.add(nouvelle)
        db.session.commit()

        assoc = Necessiter(idMaintenance=nouvelle.idMaintenance,
                           idPlate=idPlate)
        db.session.add(assoc)
        db.session.commit()

        flash("Maintenance planifiée avec succès.", "success")
    except Exception as e:
        db.session.rollback()
        lg.error(f"Erreur lors de la planification de la maintenance: {e}")
        flash(f"Erreur lors de la planification de la maintenance : {e}",
              "danger")

    return redirect(url_for('maintenance'))

@app.route('/creation-plateforme/', methods=['GET', 'POST'])
@technique_required
def creation_plateforme():
    form = CreationPlateformeForm()
    
    if form.validate_on_submit():
        plateforme_existante = Plateforme.query.filter_by(nom=form.nom.data).first()
        if plateforme_existante:
            return render_template("creation_plateforme.html", form=form)
        
        nouvelle_plateforme = Plateforme(
            nom=form.nom.data,
            minNbPers=form.minNbPers.data,
            cout_par_jour=form.cout_par_jour.data,
            jour_avant_maintenance=100
        )
        
        try:
            db.session.add(nouvelle_plateforme)
            db.session.commit()
            return redirect(url_for('creation_plateforme'))
        except Exception as e:
            db.session.rollback()
    
    return render_template("creation_plateforme.html", form=form)


@app.route('/gestion-habilitations-plateforme/', methods=['GET'])
@technique_required
def gestion_habilitations_plateforme():
    plateformes = Plateforme.query.order_by(Plateforme.nom).all()
    return render_template("gestion_habilitations_plateforme.html", plateformes=plateformes)

@app.route('/menu-gestion-habilitations/')
@technique_required
def menu_gestion_habilitations():
    return render_template("gestion_habilitations_menu.html")


@app.route('/gestion-habilitations-plateforme/<int:id_plateforme>/', methods=['GET'])
@technique_required
def gestion_habilitations_plateforme_detail(id_plateforme):
    plateforme = Plateforme.query.get_or_404(id_plateforme)
    
    habilitations_requises = [req.habilitation for req in plateforme.requerir]
    ids_requises = [hab.idH for hab in habilitations_requises]
    
    habilitations_disponibles = Habilitation.query.filter(
        ~Habilitation.idH.in_(ids_requises) if ids_requises else True
    ).order_by(Habilitation.types).all()
    
    return render_template(
        "gestion_habilitations_plateforme_detail.html",
        plateforme=plateforme,
        habilitations_requises=habilitations_requises,
        habilitations_disponibles=habilitations_disponibles
    )


@app.route('/ajouter-habilitation-plateforme/<int:id_plateforme>/<int:id_habilitation>/')
@technique_required
def ajouter_habilitation_plateforme(id_plateforme, id_habilitation):
    plateforme = Plateforme.query.get_or_404(id_plateforme)
    habilitation = Habilitation.query.get_or_404(id_habilitation)
    
    requerir_existant = Requerir.query.filter_by(
        idH=id_habilitation,
        idPlate=id_plateforme
    ).first()
    
    if not requerir_existant:
        try:
            nouveau_requerir = Requerir(idH=id_habilitation, idPlate=id_plateforme)
            db.session.add(nouveau_requerir)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
    
    return redirect(url_for('gestion_habilitations_plateforme_detail', id_plateforme=id_plateforme))


@app.route('/supprimer-habilitation-plateforme/<int:id_plateforme>/<int:id_habilitation>/')
@technique_required
def supprimer_habilitation_plateforme(id_plateforme, id_habilitation):
    plateforme = Plateforme.query.get_or_404(id_plateforme)
    
    try:
        requerir = Requerir.query.filter_by(
            idH=id_habilitation,
            idPlate=id_plateforme
        ).first()
        
        if requerir:
            db.session.delete(requerir)
            db.session.commit()
    except Exception as e:
        db.session.rollback()
    
    return redirect(url_for('gestion_habilitations_plateforme_detail', id_plateforme=id_plateforme))