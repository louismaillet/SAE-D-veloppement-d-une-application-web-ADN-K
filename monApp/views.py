from .app import app, get_db
from flask import render_template, request, url_for, redirect, flash, session, g
import logging as lg
@app.route('/')
@app.route('/index/')
def index():
        return render_template("index.html")

@app.route('/campagne/')
def campagne():
        return render_template("campagne.html")

@app.route('/page-fouille/<int:id_campagne>')
def page_fouille(id_campagne):
    db = get_db()
    
    # 1. Récupérer les informations de la campagne et du superviseur
    campagne_info = db.execute(
        """
        SELECT c.id_campagne, c.lieu, c.date_debut, ch.nom_chercheur, ch.prenom_chercheur
        FROM CAMPAGNE c
        JOIN CHERCHEUR ch ON c.id_responsable = ch.id_chercheur
        WHERE c.id_campagne = ?
        """,
        (id_campagne,)
    ).fetchone()

    # 2. Récupérer les membres de l'équipe mobilisés sur cette campagne
    equipe = db.execute(
        """
        SELECT ch.nom_chercheur, ch.prenom_chercheur
        FROM CHERCHEUR ch
        JOIN MOBILISER m ON ch.id_chercheur = m.id_chercheur
        WHERE m.id_campagne = ?
        """,
        (id_campagne,)
    ).fetchall()

    # 3. Récupérer les outils (matériel) utilisés pour cette campagne
    outils = db.execute(
        """
        SELECT ma.nom_materiel, ma.durabilite
        FROM MATERIEL ma
        JOIN UTILISER u ON ma.id_materiel = u.id_materiel
        WHERE u.id_campagne = ?
        """,
        (id_campagne,)
    ).fetchall()

    return render_template("page-fouille.html", campagne=campagne_info, equipe=equipe, outils=outils)
