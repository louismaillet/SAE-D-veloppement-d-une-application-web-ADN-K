from .app import app
from flask import render_template, request, url_for, redirect, flash, session
import logging as lg
@app.route('/')
@app.route('/index/')
def index():
        return render_template("index.html")

@app.route('/campagne/')
def campagne():
        return render_template("campagne.html")

@app.route('/page-fouille/')
def page_fouille():
        return render_template("page-fouille.html")
