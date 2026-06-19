from celery import Celery
import time

app = Celery('tasks', broker='redis://redis:6379/0')

@app.task(name='worker.log_login_activity')
def log_login_activity(username):
    time.sleep(2) # Simule un traitement lourd
    print(f"[AUDIT LOG] Connexion détectée et enregistrée pour l'utilisateur : {username}")
    return f"Log enregistré pour {username}"