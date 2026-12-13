# =============================================================================
# TP 7 : Persistance des données (MySQL + Flask)
# Programmation Avancée (PRAVAN) - USTHB
# Exercice 16 : Mini-App "Gestion Persons"
# Les données sont stockées dans la table "person" de la base "db_persons"
# =============================================================================

# Importation des modules Flask nécessaires
#   - render_template : générer une page HTML à partir d'une template
#   - request         : récupérer les données envoyées par un formulaire
#   - redirect        : rediriger le navigateur vers une autre route
import json
from flask import Flask, render_template, request, redirect

# Step_1 : importer le connecteur Flask_MySQL
from flaskext.mysql import MySQL

# Création de l'application Flask
app = Flask(__name__)

# Step_2 : créer l'objet MySQL
mysql = MySQL()

# Step_4 : paramètres de connexion au serveur SGBD MySQL
app.config['MYSQL_DATABASE_HOST'] = 'localhost'      # Hôte du serveur MySQL
app.config['MYSQL_DATABASE_PORT'] = 3306             # Port d'écoute de MySQL
app.config['MYSQL_DATABASE_USER'] = 'root'           # Utilisateur
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'  # Mot de passe
app.config['MYSQL_DATABASE_DB'] = 'db_persons'       # Base de données (exo 4)

# Step_3 : initialiser le connecteur avec notre application
mysql.init_app(app)


# -----------------------------------------------------------------------------
# Route "/" : affiche le tableau des personnes (Sélection - Exo 15)
# -----------------------------------------------------------------------------
@app.route('/')
def index():
    # Se connecter à la base de données
    conn = mysql.connect()
    # On crée un curseur pour exécuter les requêtes
    cursor = conn.cursor()
    # Requête SQL SELECT pour lire toutes les lignes de la table person
    cursor.execute('SELECT id, nom, prenom, points FROM person')

    # Récupérer toutes les lignes (tuple de tuples)
    data = cursor.fetchall()
    cursor.close()

    # Calcul du résumé : nombre de lignes et total des points
    lignes = len(data)
    points = 0
    for row in data:
        # row = (id, nom, prenom, points) -> les points sont à l'indice 3
        points = points + row[3]

    # On envoie les données à la template index.html
    return render_template('index.html', data=data, lignes=lignes, points=points)


# -----------------------------------------------------------------------------
# Route "/formAdd" : affiche le formulaire d'insertion (Exo 12)
# -----------------------------------------------------------------------------
@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


# -----------------------------------------------------------------------------
# Route "/addPerson" : insère une personne dans la table person (Exo 12)
# -----------------------------------------------------------------------------
@app.route('/addPerson', methods=["POST"])
def doAddPerson():
    # Récupération des données du formulaire (attribut name des champs)
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # Se connecter à la base de données
    conn = mysql.connect()
    # On crée un curseur
    cursor = conn.cursor()

    # Avant d'insérer une ligne,
    # on doit savoir quelle est la dernière valeur de id dans la table person
    # Ainsi, la prochaine insertion aura un id qui vaut le dernier id (+1)

    # Récupérer le max ID
    # max(id) sert à récupérer la valeur maximale de la colonne id
    cursor.execute("SELECT max(id) FROM person")

    # Le curseur contient un tuple de tuples
    # Pour récupérer le premier élément, on fait comme suit
    max_ID = cursor.fetchall()[0][0]
    # Si la table est vide, max(id) retourne None : on commence alors à 0
    if max_ID is None:
        max_ID = 0
    new_ID = max_ID + 1

    # On exécute une requête SQL INSERT (requête paramétrée)
    cursor.execute("INSERT INTO person VALUES (%s, %s, %s, %s)",
                   (new_ID, nom, prenom, points))
    # On confirme notre requête
    conn.commit()
    cursor.close()

    # Au lieu de retourner une template, on revient à la route "/"
    return redirect('/')


# -----------------------------------------------------------------------------
# Route "/formUpdate" : affiche le formulaire de mise à jour (Exo 13)
# -----------------------------------------------------------------------------
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


# -----------------------------------------------------------------------------
# Route "/updatePerson" : modifie une personne selon son id (Exo 13)
# -----------------------------------------------------------------------------
@app.route('/updatePerson', methods=["POST"])
def doUpdatePerson():
    # Récupération des données du formulaire
    id = request.form["valId"]
    nom = request.form["valNom"]
    prenom = request.form["valPrenom"]
    points = request.form["valPoints"]

    # Connexion à la base et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()

    # Requête SQL UPDATE : modifier la ligne dont l'id est donné
    cursor.execute("UPDATE person set "
                   "nom=%s, prenom=%s, points=%s "
                   "where id=%s", (nom, prenom, points, id))

    # On confirme la requête
    conn.commit()
    cursor.close()

    # Retour à la page d'accueil
    return redirect('/')


# -----------------------------------------------------------------------------
# Route "/formDelete" : affiche le formulaire de suppression (Exo 14)
# -----------------------------------------------------------------------------
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


# -----------------------------------------------------------------------------
# Route "/deletePerson" : supprime une personne selon son id (Exo 14)
# -----------------------------------------------------------------------------
@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    # Récupération de l'id saisi dans le formulaire
    id = request.form["valId"]

    # Connexion à la base et création du curseur
    conn = mysql.connect()
    cursor = conn.cursor()
    # Requête SQL DELETE : supprimer la ligne qui a cet id
    cursor.execute("DELETE FROM person where id=%s", (id,))
    # On confirme la requête
    conn.commit()
    cursor.close()

    # Retour à la page d'accueil
    return redirect('/')


# -----------------------------------------------------------------------------
# Route "/dataJson" : affiche le contenu de la table au format JSON
# -----------------------------------------------------------------------------
@app.route('/dataJson')
def dataJson():
    # Lecture de toutes les personnes dans la base
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute('SELECT id, nom, prenom, points FROM person')
    data = cursor.fetchall()
    cursor.close()

    # Transformer chaque ligne (tuple) en dictionnaire
    persons = []
    for row in data:
        persons.append({"id": row[0], "nom": row[1],
                        "prenom": row[2], "points": row[3]})

    # Construire le JSON avec les 3 variables : persons, lignes et points
    result = {
        "data": persons,
        "lignes": len(persons),
        "points": sum(p["points"] for p in persons)
    }
    # Conversion du dictionnaire Python en chaîne JSON
    data_json = json.dumps(result, ensure_ascii=False)
    # Affichage du JSON dans la console du serveur
    print(data_json)

    # On envoie la chaîne JSON à la template dataJson.html
    return render_template('dataJson.html', data_json=data_json)


# Lancement du serveur Flask sur le port 5000
if __name__ == '__main__':
    app.run(port=5000, debug=True)
