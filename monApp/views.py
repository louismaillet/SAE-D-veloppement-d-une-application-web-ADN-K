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

from decimal import Decimal
@app.route('/page-fouille/<int:id_campagne>')
def page_fouille(id_campagne):
    campagne_info = Campagne.query.get(id_campagne)

    if not campagne_info:
        flash(f"Campagne {id_campagne} non trouvée.", "error")
        return redirect(url_for('index'))

    equipe = Chercheur.query.join(Mobiliser).filter(Mobiliser.id_campagne == id_campagne).all()

    outils = Materiel.query.join(Utiliser).filter(Utiliser.id_campagne == id_campagne).all()

    echantillons = campagne_info.echantillons if campagne_info else []

    calculated_budget = Decimal('0.0')
    duree = campagne_info.duree_jour or 0

    cout_chercheurs = sum(c.salaire_par_jour for c in equipe if c.salaire_par_jour)
    calculated_budget += Decimal(cout_chercheurs) * Decimal(duree)

    cout_materiel = sum(o.prix for o in outils if o.prix)
    calculated_budget += Decimal(cout_materiel)
    
    plateformes = Plateforme.query.join(Appartenir).filter(Appartenir.id_campagne == id_campagne).all()
    cout_plateformes = sum(p.cout_par_jour for p in plateformes if p.cout_par_jour)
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

from .forms import MaterielForm

@app.route('/campagne/<int:id_campagne>/ajouter-materiel', methods=['GET', 'POST'])
def ajouter_materiel(id_campagne):
    campagne_info = Campagne.query.get(id_campagne)
    if not campagne_info:
        flash("Campagne non trouvée.", "error")
        return redirect(url_for('index'))

    form = MaterielForm()
    if form.validate_on_submit():
        nom_materiel = form.nomMat.data
        prix_materiel = form.prix.data
        durabilite_materiel = form.durabilite.data

        # Crée un nouveau matériel
        nouveau_materiel = Materiel(nomMat=nom_materiel, prix=prix_materiel, durabilite=durabilite_materiel)
        db.session.add(nouveau_materiel)
        db.session.flush()  # Pour obtenir l'ID du nouveau matériel

        # Associe le nouveau matériel à la campagne
        utilisation = Utiliser(id_campagne=id_campagne, idMat=nouveau_materiel.idMat)
        db.session.add(utilisation)
        
        db.session.commit()
        
        flash("Le matériel a été ajouté et associé à la campagne.", "success")
        return redirect(url_for('page_fouille', id_campagne=id_campagne))

    return render_template('ajouter_materiel.html', campagne=campagne_info, form=form)

@app.route('/campagne/<int:id_campagne>/retirer-materiel/<int:id_materiel>', methods=['POST'])
def retirer_materiel(id_campagne, id_materiel):
    utilisation = Utiliser.query.filter_by(id_campagne=id_campagne, idMat=id_materiel).first()
    if utilisation:
        db.session.delete(utilisation)
        db.session.commit()
        flash("Matériel retiré de la campagne.", "success")
    else:
        flash("Ce matériel n'est pas associé à la campagne.", "error")
    return redirect(url_for('page_fouille', id_campagne=id_campagne))
