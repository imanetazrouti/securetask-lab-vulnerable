from flask import Flask, request, render_template_string
import mysql.connector
from celery import Celery

app = Flask(__name__)

# Configuration Celery
celery_app = Celery('tasks', broker='redis://redis:6379/0')

def get_db_connection():
    return mysql.connector.connect(
        host="db",
        user="root",
        password="root_secure_pass",
        database="cyber_lab"
    )

# Interface d'accueil minimaliste
LOGIN_HTML = """
<h2>Connexion au Portail Sécurisé</h2>
<form method="POST" action="/login">
    Username: <input type="text" name="username"><br><br>
    Password: <input type="text" name="password"><br><br>
    <input type="submit" value="Se connecter">
</form>
"""

@app.route('/')
def home():
    return LOGIN_HTML

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # ❌ VULNÉRABILITÉ MAJEURE : Injection SQL par concaténation de chaînes
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    
    try:
        cursor.execute(query)
        user = cursor.fetchone()
        
        if user:
            # On déclenche une tâche asynchrone Celery pour simuler un log d'activité
            celery_app.send_task('worker.log_login_activity', args=[username])
            return f"<h1>Bienvenue Admin ! Connexion réussie.</h1><p>Requête exécutée : {query}</p>"
        else:
            return f"<h1>Identifiants incorrects.</h1><p>Requête exécutée : {query}</p>"
    except Exception as e:
        return f"<h3>Erreur SQL provoquée :</h3><code>{str(e)}</code>"
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)