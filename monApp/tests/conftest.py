import pytest
from monApp import app,db
from monApp.models import *

@pytest.fixture(scope='session')
def testapp():
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI":'mysql+pymysql://joubert:joubert@servinfo-maria:3306/DBjoubert?charset=utf8mb4',
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.drop_all()
        db.create_all()
        #cats = [
        #    CATEGORIE(id_categorie=1, nom_categorie='Entrées', description='Entrées froides et chaudes'),
        #    CATEGORIE(id_categorie=2, nom_categorie='Plats principaux', description='Plats mijotés et sautés'),
        #    CATEGORIE(id_categorie=3, nom_categorie='Accompagnements', description='Riz, légumes, sauces'),
        #    CATEGORIE(id_categorie=4, nom_categorie='Desserts', description='Douceurs et pâtisseries'),
        #    CATEGORIE(id_categorie=5, nom_categorie='Boissons', description='Boissons chaudes et froides'),
        #]
        #db.session.add_all(cats)
        #db.session.commit()
    yield app

@pytest.fixture
def client(testapp):
    return testapp.test_client()    