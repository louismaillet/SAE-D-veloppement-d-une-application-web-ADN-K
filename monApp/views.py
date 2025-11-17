from .app import app
from flask import render_template, request, url_for, redirect, flash, session
import logging as lg
@app.route('/')
@app.route('/index/')
def index():
        return render_template("index.html")
@app.route('/deconnexion/')
def deconnexion():
        return render_template("deconnexion.html")
@app.route('/parametres/')
def parametres():
        return render_template("parametres.html")