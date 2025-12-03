# SAE-Développement d'une application web ADN-K

Bienvenue dans Le parc du Jurassique (en Sologne), une application web développée en Python avec le framework Flask et une base de données MySQL/MariaDB.

## Table des matières

1. Prérequis

2. Installation

3. Configuration de la base de données

4. Lancement de l'application

5. Formatage du code 

6. À propos

## 1. Prérequis
- Python 3.10+ (ou 3.8+ compatible avec les dépendances)
- MySQL / MariaDB accessible depuis la machine qui exécute l'application
- Git et un shell (bash)
- pip pour installer les dépendances

Le fichier de dépendances est requirements.txt.

## 2. Installer l'environnement

1. Créer et activer un environnement virtuel (recommandé) :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Installer les dépendances :

```bash
pip install -r requirements.txt
```

## 3. Configuration de la base de données

L'application lit la variable `SQLALCHEMY_DATABASE_URI` depuis `config.py`, qui par défaut pointe vers :

```
mysql+pymysql://maillet:maillet@servinfo-maria:3306/DBmaillet?charset=utf8mb4
```

Il faut changer cette ligne selon vos login et votre base de donné, comme ceci : 

```bash
'mysql+pymysql://user:password@host:3306/nom_de_la_base?charset=utf8mb4'
```

### Préparer la base (création + données de test)

L'application fournit une commande pour charger les fixtures YAML :

```bash
flask loaddb monApp/data/data.yml
```

Attention : `flask loaddb` fait `drop_all()` puis `create_all()` — il **efface** la base existante avant de la recréer.

## 5. Lancer l'application

En développement :

```bash
flask run
```

puis ouvrir [http://localhost:5000](http://localhost:5000)


## 6. Formatage du code 
Le code source de ce projet utilise `yapf` pour le formatage automatique.

Pour l'analyse statique et la vérification de la qualité du code, nous utilisons pylint.
vous pouvez exécuter pylint sur le répertoire `monApp` avec la commande suivante :

```bash
pylint --rcfile=./monApp/tests/pylintrc.google monApp/
```

et vous aurez un manifique 10/10 !!!


## 7. À propos de ce projet

Ce projet a été réalisé par Louis Maillet, Nathan Joubert, Antonin Lubin et Mehdi Akhenkham dans le cadre d'un projet en 2ème année de BUT Informatique à l'IUT d'Orléans.