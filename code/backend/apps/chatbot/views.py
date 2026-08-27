"""Endpoints DRF du chatbot a menu guide.

Deux endpoints :
    GET  /api/chatbot/questions/  -> catalogue des 15 questions (groupees)
    POST /api/chatbot/ask/        -> execute un handler et retourne la reponse
"""
from collections import OrderedDict
from datetime import datetime

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import handlers as chatbot_handlers
from .models import PredefinedQuestion


# Ordre d'affichage des categories dans le frontend.
# La cle est le code stocke en base (ASCII pour compat DB), le label est
# la version affichee (avec accents) et icone est un nom d'icone Lucide
# (rendu par le frontend web) / Material Icon (rendu par l'app mobile).
CATEGORIES_ORDER = [
    ('Effectifs',   'Effectifs',    'users'),
    ('Conges',      'Congés',       'palmtree'),
    ('Missions',    'Missions',     'plane'),
    ('Alertes',     'Alertes',      'alert-triangle'),
    ('Competences', 'Compétences',  'graduation-cap'),
    ('Planning',    'Planning',     'calendar'),
]


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def questions_list(request):
    """GET /api/chatbot/questions/

    Retourne les questions predefinies groupees par categorie, dans
    l'ordre defini par CATEGORIES_ORDER.
    """
    all_q = PredefinedQuestion.objects.filter(is_active=True).order_by('ordre')
    grouped = OrderedDict()

    for key, label, icone in CATEGORIES_ORDER:
        cat_qs = [q for q in all_q if q.categorie == key]
        grouped[label] = {
            'key': key,
            'icone': icone,
            'questions': [
                {
                    'code': q.code,
                    'question': q.question,
                    'ordre': q.ordre,
                }
                for q in cat_qs
            ],
        }
    return Response({
        'categories': grouped,
        'total': all_q.count(),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def ask(request):
    """POST /api/chatbot/ask/

    Body : {"code": "EFF_PRESENTS", "params": {...}}
    Retourne : {"code", "question", "answer", "data", "timestamp"}
    """
    code = (request.data.get('code') or '').strip().upper()
    if not code:
        return Response({'error': "Le champ 'code' est requis."}, status=400)

    params = request.data.get('params') or {}
    if not isinstance(params, dict):
        params = {}

    # Recupere le libelle de la question (best effort)
    q = PredefinedQuestion.objects.filter(code=code).first()
    question_text = q.question if q else code

    # Dispatche vers le handler
    result = chatbot_handlers.execute(code, request.user, **params)

    return Response({
        'code': code,
        'question': question_text,
        'categorie': q.categorie if q else None,
        'answer': result.get('answer', ''),
        'data': result.get('data', []),
        'timestamp': datetime.now().isoformat(),
        **({'error': result['error']} if result.get('error') else {}),
    })
