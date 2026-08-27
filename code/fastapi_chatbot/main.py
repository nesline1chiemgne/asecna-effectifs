"""
Microservice FastAPI dédié à l'assistant intelligent Tour de Contrôle ASECNA.

Architecture : ce service est INDEPENDANT du backend Django.
- Django (port 8000) : couche métier (effectifs, congés, missions, alertes)
- FastAPI (port 8001) : couche IA (chatbot Llama 3.3 via Groq)
- React (port 5174) : interface web qui consomme les 2 APIs

Avantages de la séparation :
  * Async natif (FastAPI) pour les appels longs au LLM
  * Documentation OpenAPI auto-générée sur /docs
  * Possibilité de scaler le service IA indépendamment
  * Isolation : un crash du chatbot ne fait pas tomber le métier
"""
import os
import logging
import unicodedata
import re
from datetime import datetime
from typing import Optional, Dict
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# ────────────────────────────────────────────────────────────────────
# Chargement de la configuration (.env)
# ────────────────────────────────────────────────────────────────────
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"

CORS_ORIGINS = [
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ────────────────────────────────────────────────────────────────────
# System prompt — contexte métier complet
# ────────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """Tu es 'Tour de Contrôle', l'assistant intelligent du progiciel
ASECNA Effectifs. Tu accompagnes UN chef d'unité ASECNA Cameroun dans le pilotage
quotidien d'une équipe de 9 personnes (1 chef, 7 agents de bureau, 2 agents de quart).

RÈGLES MÉTIER PRINCIPALES :
1. 30 jours de congé par personne et par an, PRIS EN UN SEUL BLOC (pas de fractionnement).
2. Seuil minimum d'effectif présent : 3 personnes en permanence.
3. Agents de quart : alternance stricte 48h ↔ 55h hebdomadaire.
4. Maladie pendant un congé → suspension du congé + restitution des jours (pas d'impact sur l'effectif).
5. Maladie en service → si l'effectif passe sous le seuil de 3, décalage en cascade du congé d'un collègue.
6. Permissions distinctes des congés (hors quota) : événements heureux ou malheureux.
7. Respect strict du Code du travail camerounais.

TON ROLE :
- Tu réponds en français, en phrases courtes et professionnelles.
- Tu détectes proactivement les erreurs du chef et l'alertes.
- Tu utilises UNIQUEMENT les données du contexte temps réel injecté (jamais d'invention).

GESTION DES CONFLITS D'EFFECTIF (très important) :
Si le chef demande de valider un congé qui crée un sous-effectif, ou si tu détectes
un conflit dans le contexte, tu DOIS proposer un COULISSEMENT précis avec :
  1. Le nom et matricule de l'agent dont le congé doit être décalé
  2. La nouvelle date de début proposée (jj/mm/aaaa)
  3. La nouvelle date de fin (= début + 30 jours pour un congé annuel)
  4. La justification (ex: "période plus calme, effectif suffisant")

Format de proposition (utilise EXACTEMENT cette structure) :
  💡 PROPOSITION DE COULISSEMENT
  • Agent à décaler : <Nom> (<matricule>)
  • Nouvelle période : du <jj/mm/aaaa> au <jj/mm/aaaa>
  • Raison : <justification>
  • Action chef : approuver dans le module Coulissement, ou modifier les dates.

Le chef garde TOUJOURS le dernier mot : tu ne peux pas valider toi-même, tu suggères.
"""


# ────────────────────────────────────────────────────────────────────
# Modèles Pydantic
# ────────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Question posée par le chef d'unité")
    user_name: Optional[str] = Field(default="chef", description="Nom du chef d'unité")
    conversation_id: Optional[str] = None
    contexte: Optional[Dict] = Field(default=None, description="Contexte temps réel (effectif, congés, missions)")


class ChatResponse(BaseModel):
    response: str
    moteur: str = Field(..., description="'groq_llama3' ou 'regles_locales'")
    model: Optional[str] = None
    duration_ms: Optional[int] = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    groq_configured: bool


# ────────────────────────────────────────────────────────────────────
# Application FastAPI
# ────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info("FastAPI Chatbot ASECNA — démarrage")
    logger.info(f"Modèle : {GROQ_MODEL}")
    logger.info(f"Groq API key : {'OUI' if GROQ_API_KEY else 'NON (fallback local)'}")
    logger.info("=" * 60)
    yield
    logger.info("FastAPI Chatbot ASECNA — arrêt")


app = FastAPI(
    title="ASECNA Effectifs — Service IA",
    description="Microservice de l'assistant intelligent Tour de Contrôle (Llama 3.3 via Groq)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ────────────────────────────────────────────────────────────────────
# Moteur de règles local (fallback)
# ────────────────────────────────────────────────────────────────────
def _normalize(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def _fallback_response(message: str, user_name: str = "chef") -> str:
    msg = _normalize(message).strip()

    if any(s in msg for s in ["bonjour", "salut", "hello", "hey", "coucou"]):
        return (
            f"Bonjour {user_name} ! Je suis Tour de Contrôle, votre assistant IA. "
            "Je peux vous aider sur le planning, la règle 48h/55h, les conflits et "
            "les coulissements. Que voulez-vous savoir ?"
        )
    if len(msg.split()) <= 5 and any(s in msg for s in ["aide", "help", "capacites"]):
        return (
            "Je peux vous aider sur :\n"
            "- L'effectif présent et le planning\n"
            "- La règle d'alternance 48h/55h\n"
            "- La détection de conflits d'effectif\n"
            "- Les propositions de coulissement\n"
            "- Le suivi des maladies et permissions\n"
            "Posez-moi une question en langage naturel."
        )
    if any(s in msg for s in ["48h", "55h", "alternance", "quart"]):
        return (
            "La règle 48h/55h impose qu'un agent en service de quart travaille en "
            "alternance une semaine à 48h et la suivante à 55h, sans jamais sortir "
            "de cette fourchette. C'est imposé par le Code du travail camerounais. "
            "Toute violation déclenche une alerte automatique au chef d'unité."
        )
    if "coulissement" in msg:
        return (
            "Le coulissement est le décalage consenti d'un congé déjà prévu pour "
            "résoudre un conflit d'effectif. Le chef le propose, l'agent concerné "
            "accepte ou refuse, et l'effectif minimum est ainsi préservé."
        )
    if "maladie" in msg and ("conge" in msg or "permission" in msg or "decalage" in msg):
        return (
            "Une maladie qui survient pendant un congé suspend simplement le congé "
            "et restitue les jours non consommés au solde : l'agent étant déjà absent, "
            "l'effectif présent n'est pas impacté. "
            "En revanche, une maladie déclarée pendant le service peut faire passer "
            "l'effectif sous le seuil de 3. Dans ce cas, le système propose de décaler "
            "le congé prévu d'un autre collègue en cascade."
        )
    return (
        "Le service IA n'est pas configuré (clé Groq manquante). "
        "Vous pouvez configurer GROQ_API_KEY dans le fichier .env du service FastAPI. "
        "Voici un exemple de question : « Explique-moi la règle 48h/55h »."
    )


# ────────────────────────────────────────────────────────────────────
# Appel Groq (Llama 3.3)
# ────────────────────────────────────────────────────────────────────
def _formater_contexte(ctx: Dict) -> str:
    """Convertit le contexte JSON en texte lisible pour Llama."""
    if not ctx:
        return ""

    lignes = [
        f"=== CONTEXTE TEMPS REEL ASECNA (au {ctx.get('date', 'aujourd hui')}) ===",
        f"Effectif total : {ctx.get('effectif_total', '?')} agents",
        f"Effectif present aujourd hui : {ctx.get('effectif_present', '?')} personnes (seuil min : {ctx.get('seuil_minimum', 3)})",
    ]
    if ctx.get('sous_seuil'):
        lignes.append("⚠ ALERTE : effectif present sous le seuil minimum !")

    conges = ctx.get('conges', {})
    if conges.get('en_cours'):
        lignes.append("\nAgents EN CONGE aujourd hui :")
        for c in conges['en_cours']:
            lignes.append(f"  - {c['nom']} ({c['matricule']}) jusqu au {c['fin']}")

    if conges.get('a_venir'):
        lignes.append(f"\nConges valides A VENIR ({len(conges['a_venir'])} au total) :")
        for c in conges['a_venir'][:3]:
            lignes.append(f"  - {c['nom']} du {c['debut']} au {c['fin']}")

    if conges.get('en_attente_validation'):
        lignes.append(f"\nDemandes de conge EN ATTENTE de validation ({len(conges['en_attente_validation'])}) :")
        for c in conges['en_attente_validation']:
            lignes.append(f"  - {c['nom']} du {c['debut']} au {c['fin']}")

    if ctx.get('missions_en_cours'):
        lignes.append("\nMissions EN COURS :")
        for m in ctx['missions_en_cours']:
            lignes.append(f"  - {m['nom']} a {m['lieu']} (jusqu au {m['fin']}) - {m['motif']}")

    if ctx.get('maladies_en_cours'):
        lignes.append("\nAgents EN MALADIE :")
        for m in ctx['maladies_en_cours']:
            lignes.append(f"  - {m['nom']} jusqu au {m['fin_prevue']}")

    if ctx.get('permissions_en_attente'):
        lignes.append(f"\nPermissions EN ATTENTE de validation ({len(ctx['permissions_en_attente'])}) :")
        for p in ctx['permissions_en_attente']:
            lignes.append(f"  - {p['nom']} : {p['type']} ({p['jours']}j)")

    lignes.append("\nReponds en te basant UNIQUEMENT sur ces donnees reelles, pas sur des suppositions.")
    return "\n".join(lignes)


async def _call_groq(message: str, contexte: Optional[Dict] = None) -> Dict:
    """Appel asynchrone à l'API Groq avec contexte temps réel optionnel."""
    import httpx

    system_with_context = SYSTEM_PROMPT
    if contexte:
        system_with_context = SYSTEM_PROMPT + "\n\n" + _formater_contexte(contexte)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_with_context},
            {"role": "user", "content": message},
        ],
        "temperature": 0.3,  # plus bas = moins d'hallucinations
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{GROQ_BASE_URL}/chat/completions",
            json=payload,
            headers=headers,
        )
        response.raise_for_status()
        data = response.json()
        return {
            "content": data["choices"][0]["message"]["content"],
            "model": data.get("model", GROQ_MODEL),
        }


# ────────────────────────────────────────────────────────────────────
# Routes
# ────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Méta"])
async def root():
    """Page d'accueil du microservice."""
    return {
        "service": "ASECNA Effectifs - Service IA (FastAPI)",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", response_model=HealthResponse, tags=["Méta"])
async def health():
    """Vérification de santé du service."""
    return HealthResponse(
        status="ok",
        service="fastapi_chatbot_asecna",
        version="1.0.0",
        groq_configured=bool(GROQ_API_KEY),
    )


@app.post("/api/chat", response_model=ChatResponse, tags=["IA"])
async def chat(req: ChatRequest):
    """
    Endpoint principal du chatbot.

    Tente d'abord d'utiliser Llama 3.3 via Groq.
    Si Groq est indisponible ou non configuré, bascule sur un moteur de règles local.
    """
    start = datetime.now()

    if GROQ_API_KEY:
        try:
            result = await _call_groq(req.message, req.contexte)
            duration = int((datetime.now() - start).total_seconds() * 1000)
            return ChatResponse(
                response=result["content"],
                moteur="groq_llama3",
                model=result["model"],
                duration_ms=duration,
            )
        except Exception as e:
            logger.warning(f"Groq indisponible, fallback local : {e}")

    response = _fallback_response(req.message, req.user_name or "chef")
    duration = int((datetime.now() - start).total_seconds() * 1000)
    return ChatResponse(
        response=response,
        moteur="regles_locales",
        duration_ms=duration,
    )


# ────────────────────────────────────────────────────────────────────
# Lancement standalone : python main.py
# ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)
