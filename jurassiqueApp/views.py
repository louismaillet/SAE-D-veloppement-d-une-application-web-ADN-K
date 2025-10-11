from .app import app
from flask import render_template,request
from flask import url_for , redirect
from jurassiqueApp.forms import LoginForm
from flask_login import login_user,logout_user,login_required
from .app import db
import logging as lg

@app.route ("/chercheur/")
def chercheur_dashboard():
    return render_template ("chercheur.html")

@app.route('/')
@app.route ("/login/", methods =("GET","POST" ,))
def login():
    unForm = LoginForm ()
    unUser=None
    lg.warning('Début de la fonction login')
    if not unForm.is_submitted():
        unForm.next.data = request.args.get('next')
    elif unForm.validate_on_submit():
        unUser = unForm.get_authenticated_user()
        if unUser:
            login_user(unUser)
            # si l'utilisateur est chercheur, rediriger vers le tableau de bord chercheur
            try:
                role = getattr(unUser, 'role', None)
            except Exception:
                role = None
            if role == 'chercheur':
                lg.warning('Redirecting to chercheur dashboard')
                return redirect(url_for('chercheur_dashboard'))
            next = unForm.next.data or url_for("login", name=unUser.Login)
            return redirect(next)
    return render_template ("connexion.html",form=unForm)

@app.route ("/logout/")
def logout():
    logout_user()
    return redirect ( url_for ('login'))
                       
if __name__ == "__main__":
    app.run()