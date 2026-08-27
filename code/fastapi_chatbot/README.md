# Service FastAPI — Tour de Contrôle (Chatbot IA ASECNA)

## Architecture du projet

```
ASECNA EFFECTIFS
├── React (port 5174)           ← Interface du chef d'unité
├── Django (port 8000)          ← Couche métier : effectifs, congés, alertes
└── FastAPI (port 8001)         ← Service IA : chatbot Llama 3.3
```

## Pourquoi FastAPI à côté de Django ?

| Aspect | Django | FastAPI |
|---|---|---|
| Cœur métier (ORM, admin, sécurité) | ✅ Excellent | Non utilisé ici |
| Performance asynchrone | Synchrone (par défaut) | ✅ Async natif |
| Documentation OpenAPI | drf-spectacular | ✅ Auto-générée |
| Appels longs au LLM | Bloquant | ✅ Non bloquant |

Cette **séparation des préoccupations** est conforme aux principes
de l'architecture moderne : un crash du service IA ne fait pas tomber
le métier.

## Installation

```powershell
cd code/fastapi_chatbot
pip install -r requirements.txt
```

## Configuration

Modifier `.env` pour ajuster :
- `GROQ_API_KEY` : votre clé API Groq (gratuite sur console.groq.com)
- `GROQ_MODEL` : modèle Llama à utiliser (défaut : llama-3.3-70b-versatile)

## Démarrage

```powershell
python main.py
```

Ou avec uvicorn directement :
```powershell
uvicorn main:app --reload --port 8001
```

## Endpoints

| URL | Méthode | Description |
|---|---|---|
| `http://127.0.0.1:8001/` | GET | Page d'accueil |
| `http://127.0.0.1:8001/docs` | GET | Documentation Swagger interactive |
| `http://127.0.0.1:8001/redoc` | GET | Documentation Redoc |
| `http://127.0.0.1:8001/health` | GET | État du service |
| `http://127.0.0.1:8001/api/chat` | POST | Envoyer une question au chatbot |

## Exemple d'appel

```bash
curl -X POST http://127.0.0.1:8001/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Explique-moi la regle 48h/55h"}'
```

Réponse :
```json
{
  "response": "La règle 48h/55h impose...",
  "moteur": "groq_llama3",
  "model": "llama-3.3-70b-versatile",
  "duration_ms": 850
}
```
