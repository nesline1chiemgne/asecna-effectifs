"""Seed les 15 questions predefinies du chatbot a menu guide.

Cette migration data cree (ou met a jour) les 15 questions organisees
en 6 categories : Effectifs, Conges, Missions, Alertes, Competences,
Planning. Reversible.
"""
# -*- coding: utf-8 -*-
from django.db import migrations


QUESTIONS = [
    # Effectifs -> icone Lucide "users"
    ('EFF_PRESENTS',        'Effectifs',   "Qui est present aujourd'hui dans mon unite ?",           1, 'users'),
    ('EFF_COMPOSITION',     'Effectifs',   "Combien d'agents composent mon unite ?",                 2, 'users'),
    ('EFF_SEUIL',           'Effectifs',   "Quel est l'effectif actuel vs le minimum requis ?",      3, 'users'),
    # Conges -> icone Lucide "palmtree"
    ('CONG_EN_COURS',       'Conges',      "Qui est en conge cette semaine ?",                       1, 'palmtree'),
    ('CONG_EN_ATTENTE',     'Conges',      "Quelles demandes sont en attente de validation ?",       2, 'palmtree'),
    ('CONG_SOLDE_FAIBLE',   'Conges',      "Quel agent va bientot epuiser ses conges ?",             3, 'palmtree'),
    ('CONG_ECHEANCE',       'Conges',      "Quels conges arrivent a echeance dans 7 jours ?",        4, 'palmtree'),
    # Missions -> icone Lucide "plane"
    ('MISS_EN_COURS',       'Missions',    "Quelles missions sont en cours ?",                       1, 'plane'),
    ('MISS_A_VENIR',        'Missions',    "Quelles missions a venir cette semaine ?",               2, 'plane'),
    # Alertes -> icone Lucide "alert-triangle"
    ('ALERT_CONFLITS',      'Alertes',     "Y a-t-il des conflits d'effectif detectes ?",            1, 'alert-triangle'),
    ('ALERT_SOUS_EFFECTIF', 'Alertes',     "Y a-t-il des sous-effectifs sur les prochains jours ?",  2, 'alert-triangle'),
    # Competences -> icone Lucide "graduation-cap"
    ('COMP_EXPIRENT',       'Competences', "Quelles certifications expirent dans les 90 jours ?",    1, 'graduation-cap'),
    ('COMP_PAR_CERTIF',     'Competences', "Quels agents ont la certification ATC_L5 ?",             2, 'graduation-cap'),
    # Planning -> icone Lucide "calendar"
    ('PLAN_QUARTS',         'Planning',    "Qui est de quart cette semaine ?",                       1, 'calendar'),
    ('PLAN_REGIMES',        'Planning',    "Quels agents sont en regime bureau vs quart ?",          2, 'calendar'),
]


def seed_forwards(apps, schema_editor):
    PredefinedQuestion = apps.get_model('chatbot', 'PredefinedQuestion')
    for code, categorie, question, ordre, icone in QUESTIONS:
        PredefinedQuestion.objects.update_or_create(
            code=code,
            defaults={
                'categorie': categorie,
                'question': question,
                'ordre': ordre,
                'icone': icone,
                'is_active': True,
            },
        )


def seed_reverse(apps, schema_editor):
    PredefinedQuestion = apps.get_model('chatbot', 'PredefinedQuestion')
    codes = [q[0] for q in QUESTIONS]
    PredefinedQuestion.objects.filter(code__in=codes).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0002_predefined_question'),
    ]

    operations = [
        migrations.RunPython(seed_forwards, seed_reverse),
    ]
