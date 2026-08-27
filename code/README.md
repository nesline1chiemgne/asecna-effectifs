# ASECNA Effectifs - Code source

Progiciel de gestion d'effectifs multi-sites avec assistant intelligent pour les chefs d'unité de l'ASECNA.

**Auteur** : CHIEMGNE FEUKAM Ange Nesline
**Encadreur académique** : M. NGOUMA TIMOTHÉE FREDY
**Encadreur professionnel** : M. NGANTOU NTENKEU GUY JOEL

## Structure du projet

```
code/
├── backend/          Django + DRF + JWT + SimpleJWT (port 8000)
│   ├── apps/
│   │   ├── authentication/    Utilisateurs et rôles
│   │   ├── organisation/      Représentation, Agence, Unité
│   │   ├── employees/         Employés et catégories pro
│   │   ├── conges/            Demandes et soldes de congés
│   │   ├── missions/          Ordres de mission
│   │   ├── competences/       Compétences ICAO, certifications
│   │   ├── coulissement/      ⭐ Détection conflit + proposition coulissement (CU11/12/13)
│   │   ├── notifications/     In-app, email, push
│   │   └── chatbot/           Assistant IA (Groq + Llama 3)
│   ├── asecna_project/        Settings Django + URL config
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/         React 18 + Vite + TypeScript + Tailwind (port 5173)
│   ├── src/
│   │   ├── pages/             LoginPage, DashboardPage
│   │   ├── contexts/          AuthContext, ThemeContext (dark/light)
│   │   ├── services/          API client axios
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── README.md         (ce fichier)
└── SETUP.md          Guide d'installation pas à pas
```

## Démarrage rapide

Voir **SETUP.md** pour les instructions complètes.

En bref :
1. `cd backend && python -m venv venv && venv\Scripts\Activate.ps1`
2. `pip install -r requirements.txt`
3. Copier `.env.example` en `.env` et configurer
4. `python manage.py migrate && python manage.py createsuperuser`
5. `python manage.py runserver`

Puis dans un autre terminal :
1. `cd frontend && npm install`
2. `npm run dev`

→ Ouvrir http://localhost:5173

## Stack technologique

| Composant | Technologie |
|---|---|
| Backend | Django 5 + Django REST Framework + SimpleJWT |
| Base de données | MySQL 8 |
| Cache | Redis |
| Tâches asynchrones | Celery |
| Frontend web | React 18 + TypeScript + Vite + Tailwind CSS |
| Mobile | Flutter (à développer) |
| Assistant IA | Groq API + Llama 3 (function calling) |
| Notifications | Firebase Cloud Messaging + SMTP |

## Fonctionnalités principales

### Authentification
- Connexion par username/password avec JWT
- Refresh token automatique
- Argon2id pour le hash des mots de passe

### Gestion d'effectifs
- Hiérarchie Représentation → Agence → Unité
- Effectif minimum paramétrable par unité (par défaut 3)
- Soldes de congés annuels (30 jours)
- Workflow de validation chef + RH

### ⭐ Coulissement (innovation clé)
- **CU11** Détection automatique de sous-effectif
- **CU12** Proposition de décalage assistée par l'IA
- **CU13** Réponse de l'employé (acceptation, refus, contre-proposition)

### Assistant Tour de Contrôle
- Interface conversationnelle pour les chefs d'unité
- Function calling vers les API métier
- Suggestions proactives de coulissement

## Documentation API

Une fois le backend lancé :
- **Swagger** : http://localhost:8000/api/docs/
- **Redoc** : http://localhost:8000/api/redoc/
- **Admin Django** : http://localhost:8000/admin/

## Tests

Voir `migration_coulissement.sql` et le script `test_suite_v3.py` pour les tests de la base de données.

```bash
cd backend
pytest
```

## Licence

Projet académique - Licence Génie Logiciel KEYCE Informatique - 2026
