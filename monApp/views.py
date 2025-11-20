from .app import app, db
from flask import render_template, request, url_for, redirect, flash, session, g
import logging as lg
from .models import Campagne, Chercheur, Mobiliser, Materiel, Utiliser, Habilitation, Posseder, Requerir, Plateforme, Appartenir

@app.route('/')
@app.route('/index/')
def index():
        return render_template("index.html")

@app.route('/campagne/')
def campagne():
        return render_template("campagne.html")

@app.route('/page-fouille/<int:id_campagne>')
def page_fouille(id_campagne):
    # 1. Récupérer les informations de la campagne et son superviseur via les relations SQLAlchemy
    campagne_info = Campagne.query.get(id_campagne)

    # 2. Récupérer les membres de l'équipe mobilisés sur cette campagne
    equipe = Chercheur.query.join(Mobiliser).filter(Mobiliser.id_campagne == id_campagne).all()

    # 3. Récupérer les outils (matériel) utilisés pour cette campagne
    outils = Materiel.query.join(Utiliser).filter(Utiliser.id_campagne == id_campagne).all()

    # 4. Récupérer les échantillons de la campagne
    echantillons = campagne_info.echantillons if campagne_info else []

    return render_template("page-fouille.html", campagne=campagne_info, equipe=equipe, outils=outils, echantillons=echantillons)

@app.route('/page-fouille/<int:id_campagne>/select-chercheur')
def select_chercheur(id_campagne):
    campagne_info = Campagne.query.get(id_campagne)
    equipe = Chercheur.query.join(Mobiliser).filter(Mobiliser.id_campagne == id_campagne).all()
    equipe_ids = [chercheur.idChercheur for chercheur in equipe]

    plateformes = Plateforme.query.join(Appartenir).filter(Appartenir.id_campagne == id_campagne).all()
    
    required_habilitations_ids = set()
    for plateforme in plateformes:
        habilitations = Habilitation.query.join(Requerir).filter(Requerir.idPlate == plateforme.idPlate).all()
        for h in habilitations:
            required_habilitations_ids.add(h.idH)
            
    compatible_chercheurs = []
    if required_habilitations_ids:
        all_chercheurs = Chercheur.query.filter(Chercheur.idChercheur.notin_(equipe_ids)).all()
        for chercheur in all_chercheurs:
            chercheur_habilitations_ids = {p.idH for p in chercheur.posseder}
            if not required_habilitations_ids.isdisjoint(chercheur_habilitations_ids):
                compatible_chercheurs.append(chercheur)
    else:
        compatible_chercheurs = Chercheur.query.filter(Chercheur.idChercheur.notin_(equipe_ids)).all()

    return render_template("add_chercheur.html", campagne=campagne_info, compatible_chercheurs=compatible_chercheurs)


@app.route('/campagne/<int:id_campagne>/retirer-chercheur/<int:id_chercheur>', methods=['POST'])
def retirer_chercheur(id_campagne, id_chercheur):
    # On cherche l'entrée dans la table d'association Mobiliser
    mobilisation = Mobiliser.query.filter_by(id_campagne=id_campagne, idChercheur=id_chercheur).first()

    if mobilisation:
        db.session.delete(mobilisation)
        db.session.commit()
        flash(f"Le chercheur a été retiré de la campagne.", "success")
    else:
        flash("Impossible de trouver le chercheur dans cette campagne.", "error")
    
    return redirect(url_for('page_fouille', id_campagne=id_campagne))

@app.route('/page-fouille/<int:id_campagne>/add-chercheur/<int:id_chercheur>', methods=['POST'])
def add_chercheur(id_campagne, id_chercheur):
    mobilisation_existante = Mobiliser.query.filter_by(id_campagne=id_campagne, idChercheur=id_chercheur).first()
    if mobilisation_existante:
        flash("Ce chercheur est déjà dans la campagne.", "warning")
        return redirect(url_for('page_fouille', id_campagne=id_campagne))

    nouvelle_mobilisation = Mobiliser(id_campagne=id_campagne, idChercheur=id_chercheur)
    db.session.add(nouvelle_mobilisation)
    db.session.commit()
    flash("Le chercheur a été ajouté à la campagne.", "success")
    return redirect(url_for('page_fouille', id_campagne=id_campagne))
