# Guide d'installation - ASECNA Effectifs

Ce guide t'aide à installer et lancer les deux projets (Django backend + React frontend) sur ton PC Windows.

## Prérequis à installer une seule fois

### 1. Python 3.11+
- Télécharger : https://www.python.org/downloads/
- ⚠️ Lors de l'installation, **coche "Add Python to PATH"**
- Vérifier dans PowerShell : `python --version` → doit afficher `Python 3.11.x` ou plus

### 2. Node.js 20+
- Télécharger : https://nodejs.org/ (version LTS)
- Vérifier : `node --version` et `npm --version`

### 3. MySQL 8 (Wamp / XAMPP / MySQL Community)
- Tu as déjà MySQL → ne touche à rien
- Vérifie que MySQL est démarré (icône verte dans Wamp)

### 4. Git (optionnel)
- https://git-scm.com/download/win

## Étape 1 — Préparer la base de données

Dans PHPMyAdmin (ou ligne de commande MySQL) :

```sql
CREATE DATABASE asecna_effectifs CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Tu peux ensuite exécuter (optionnel, car Django va créer les tables tout seul) :
1. `schema_asecna.sql` pour avoir les tables avec un schéma propre
2. `migration_coulissement.sql` pour ajouter les fonctionnalités coulissement

## Étape 2 — Backend Django

Ouvrir un terminal **PowerShell** dans `code/backend/` :

```powershell
cd code\backend

# Créer un environnement virtuel Python
python -m venv venv

# Activer l'environnement virtuel
venv\Scripts\Activate.ps1
# Si PowerShell refuse : Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# Installer les dépendances
pip install -r requirements.txt

# ⚠️ Si mysqlclient échoue à l'installation :
# pip install pymysql cryptography
# Puis ajouter dans asecna_project/__init__.py :
#   import pymysql
#   pymysql.install_as_MySQLdb()

# Copier le fichier d'environnement
copy .env.example .env

# Éditer .env et mettre les bonnes valeurs (DB_PASSWORD notamment)
notepad .env

# Créer les tables Django (génère les migrations + exécute)
python manage.py makemigrations
python manage.py migrate

# Créer un super-utilisateur pour l'admin Django
python manage.py createsuperuser
# (donne un username, email et mot de passe)

# Lancer le serveur de développement
python manage.py runserver
```

✅ Le backend tourne maintenant sur **http://localhost:8000**

Tu peux visiter :
- **http://localhost:8000/admin/** → administration Django (login avec le superuser)
- **http://localhost:8000/api/docs/** → documentation Swagger de l'API
- **http://localhost:8000/api/auth/login/** → endpoint de connexion

## Étape 3 — Frontend React

Dans un **nouveau terminal** PowerShell (laisse le backend tourner) :

```powershell
cd code\frontend

# Installer les dépendances Node.js
npm install

# Lancer le serveur de développement
npm run dev
```

✅ Le frontend tourne maintenant sur **http://localhost:5173**

Tu peux ouvrir ton navigateur sur **http://localhost:5173** et tu verras la page de connexion.

## Étape 4 — Tester ensemble

1. Crée un utilisateur depuis l'admin Django : http://localhost:8000/admin/
2. Connecte-toi sur le frontend : http://localhost:5173 avec ces identifiants
3. Tu seras redirigée vers le tableau de bord

## Lancer le projet (chaque fois après l'installation)

**Terminal 1 (backend) :**
```powershell
cd code\backend
venv\Scripts\Activate.ps1
python manage.py runserver
```

**Terminal 2 (frontend) :**
```powershell
cd code\frontend
npm run dev
```

## Problèmes fréquents

### "mysqlclient" ne s'installe pas sur Windows
Solution : utiliser PyMySQL à la place.

```powershell
pip install pymysql cryptography
```

Et ajouter dans `code/backend/asecna_project/__init__.py` :
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### "Failed to connect to database"
- Vérifie que MySQL est démarré
- Vérifie les identifiants dans `.env`
- Vérifie que la base `asecna_effectifs` existe

### Le frontend ne se connecte pas au backend
- Vérifie que le backend tourne (http://localhost:8000)
- Vérifie que CORS est configuré dans `settings.py` (déjà fait)

### Erreur "CSRF token missing"
- Tu utilises les bonnes URLs `/api/auth/login/` et JWT (pas Django sessions)
- Pas besoin de CSRF pour les endpoints JWT

## Pour la soutenance — démo live

Tu peux lancer ce démo pendant ta présentation :

1. Lance backend + frontend
2. Ouvre **http://localhost:5173** → écran de connexion
3. Connecte-toi avec un user créé dans Django admin
4. Montre le tableau de bord
5. Ouvre **http://localhost:8000/admin/** dans un autre onglet → montre les 30 tables
6. Ouvre **http://localhost:8000/api/docs/** → montre l'API documentée (Swagger)

## Configuration du chatbot (optionnel)

Pour activer l'assistant IA :
1. Crée un compte sur https://console.groq.com (gratuit)
2. Génère une clé API
3. Mets-la dans `.env` : `GROQ_API_KEY=gsk_...`
4. Redémarre le backend

L'endpoint `/api/chatbot/message/` répondra alors avec Llama 3.

---

**Note** : ce projet est un **scaffolding**, c'est-à-dire la structure de base. Les fonctionnalités métier (CRUD complet sur les congés, missions, planning, etc.) restent à compléter en suivant les patterns déjà en place dans les apps Django.
