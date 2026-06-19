SecureTask Lab : Architecture Distribuée Vulnérable (SQLi, Docker & Celery)
📌 1. Présentation du Projet

Ce projet est un environnement de laboratoire (Lab) pédagogique complet conçu pour étudier l'interconnexion de services conteneurisés et l'impact d'une vulnérabilité critique : l'injection SQL (SQLi) par contournement d'authentification.

L'application simule un portail d'authentification d'entreprise. Lorsqu'un utilisateur réussit à s'y connecter, le serveur Web Flask délègue une tâche d'audit asynchrone à un worker d'arrière-plan via un gestionnaire de file d'attente (Task Queue). Cela permet de relier les concepts de cybersécurité offensive aux architectures modernes de génie logiciel (DevOps).
🏗️ 2. Architecture Technique et Réseau

L'infrastructure est orchestrée avec Docker Compose et isolée dans un réseau virtuel Docker de type bridge. Elle est composée de quatre services principaux :

    lab-web (Flask) : serveur d'application Web frontal (Python 3.9) exposant la page de connexion vulnérable sur le port 5000.
    lab-db (MariaDB) : serveur de base de données relationnelle stockant les comptes utilisateurs.
    lab-redis (Redis) : courtier de messages (Message Broker) servant de tampon de communication pour les tâches asynchrones.
    lab-worker (Celery) : worker d'arrière-plan qui consomme et exécute les tâches de journalisation d'audit.

[ Machine Attaquante (Kali) ] ──( Réseau Local )──> [ Windows Hôte (Port 5000) ]
                                                            │ (Redirection Docker)
                                                            ▼
                                                   [ lab-web (Flask) ]
                                                      │           │
                                             (SQL) ───┘           └───> [ lab-redis (Broker) ]
                                               ▼                                     │
                                       [ lab-db (MariaDB) ]                          ▼
                                                                           [ lab-worker (Celery) ]

🚀 3. Guide de Déploiement Étape par Étape
Étape 3.1 : Compilation et Lancement de l'Infrastructure

Ouvrez une invite de commandes (CMD) à la racine du projet C:\Users\pc\securetask-lab et exécutez la commande suivante afin de construire les images et lancer les conteneurs en arrière-plan :

docker compose up --build -d

Étape 3.2 : Initialisation Propre de la Base de Données (Réinitialisation du Lab)

Afin de garantir que la base de données n'utilise aucune configuration résiduelle ni aucun mot de passe obsolète mis en cache, appliquez la séquence de commandes suivante :

# 1. Arrêter l'infrastructure et supprimer les volumes persistants
docker compose down -v

# 2. Relancer l'environnement à neuf
docker compose up -d

# 3. Se connecter au client MariaDB du conteneur
# (sous Windows CMD, sans apostrophes)
docker exec -it lab-db mariadb -u root -proot_secure_pass cyber_lab

Dès que l'invite de commande affiche MariaDB [cyber_lab]>, injectez le schéma SQL initial :

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    password VARCHAR(50)
);

INSERT INTO users (username, password)
VALUES ('admin', 'SuperSecretPassword123');

EXIT;

🛡️ 4. Phase Offensive & Exploitation de la Faille
Étape 4.1 : Reconnaissance Réseau avec Nmap

Depuis la machine de test Kali Linux (configurée sur le même sous-réseau via un mode d'accès par pont avec l'option Promiscuous Mode: Allow All), effectuez une détection de version sur le port de l'application :

sudo nmap -sV -p 5000 [IP_HOTE_WINDOWS]

Analyse du résultat obtenu :

PORT     STATE SERVICE VERSION
5000/tcp open  http    Werkzeug httpd 3.1.8 (Python 3.9.25)

Étape 4.2 : Interception du Trafic (Burp Suite)

    Activez le proxy de Burp Suite.
    Afin d'éviter les requêtes parasites de Firefox (detectportal.firefox.com), configurez about:config → network.captive-portal-service.enabled sur false.
    Naviguez vers l'adresse du serveur local. Remarque : Firefox contourne le proxy pour l'adresse localhost. Utilisez donc l'adresse IP du réseau ou l'alias suivant : http://localhost.proxylocal.com:5000.

Étape 4.3 : Injection SQL (Contournement de l'Authentification)

La faille réside dans la fonction login() du fichier app/app.py, où la requête SQL est construite par simple concaténation de chaînes :

query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

Pour contourner la vérification du mot de passe, injectez la charge utile (payload) suivante dans le champ de saisie du nom d'utilisateur :

admin' --

Mécanisme interne de l'attaque :

La requête interprétée par MariaDB devient :

SELECT * FROM users WHERE username = 'admin' -- ' AND password = '...'

La séquence -- indique à MariaDB de traiter tout le reste de la ligne comme un commentaire. La condition de vérification du mot de passe est ainsi complètement ignorée. Le serveur retrouve l'utilisateur admin, valide la session et déclenche la tâche d'audit asynchrone.
⚠️ 6. Cadre d'Utilisation et Responsabilités

Ce laboratoire a été conçu exclusivement à des fins pédagogiques, de démonstration et d'apprentissage de la sécurité des applications Web. Les manipulations décrites dans ce document doivent être réalisées uniquement dans un environnement de test contrôlé, sur des systèmes dont l'utilisateur possède l'autorisation explicite d'administration ou d'évaluation.

L'utilisation des techniques présentées sur des systèmes tiers, des réseaux de production ou des infrastructures sans autorisation préalable peut constituer une violation des politiques de sécurité en vigueur ainsi qu'une infraction à la législation applicable.

L'objectif de ce laboratoire est de comprendre le fonctionnement des vulnérabilités de type injection SQL, leurs impacts potentiels sur une architecture distribuée moderne et les mécanismes de sécurisation permettant de les prévenir.
