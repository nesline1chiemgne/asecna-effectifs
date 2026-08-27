# -*- coding: utf-8 -*-
"""Retire tous les emojis stockes dans le champ 'icone' des questions
predefinies et les remplace par un nom d'icone Lucide (utilise cote
frontend web + Material Icons cote mobile).

Cette migration est purement data : elle met a jour la base existante
pour rester coherente avec la nouvelle charte graphique "corporate"
(sans emojis, style AdminLTE).
"""
from django.db import migrations, models


# Mapping code question -> nouveau nom d'icone
ICONE_MAP = {
    # Effectifs
    'EFF_PRESENTS':        'users',
    'EFF_COMPOSITION':     'users',
    'EFF_SEUIL':           'users',
    # Conges
    'CONG_EN_COURS':       'palmtree',
    'CONG_EN_ATTENTE':     'palmtree',
    'CONG_SOLDE_FAIBLE':   'palmtree',
    'CONG_ECHEANCE':       'palmtree',
    # Missions
    'MISS_EN_COURS':       'plane',
    'MISS_A_VENIR':        'plane',
    # Alertes
    'ALERT_CONFLITS':      'alert-triangle',
    'ALERT_SOUS_EFFECTIF': 'alert-triangle',
    # Competences
    'COMP_EXPIRENT':       'graduation-cap',
    'COMP_PAR_CERTIF':     'graduation-cap',
    # Planning
    'PLAN_QUARTS':         'calendar',
    'PLAN_REGIMES':        'calendar',
}


def remove_emojis(apps, schema_editor):
    PredefinedQuestion = apps.get_model('chatbot', 'PredefinedQuestion')
    for code, icone in ICONE_MAP.items():
        PredefinedQuestion.objects.filter(code=code).update(icone=icone)


def restore_emojis(apps, schema_editor):
    """Retour arriere : re-injecte les emojis historiques."""
    PredefinedQuestion = apps.get_model('chatbot', 'PredefinedQuestion')
    legacy = {
        'EFF_PRESENTS':        '\U0001F4CA',
        'EFF_COMPOSITION':     '\U0001F4CA',
        'EFF_SEUIL':           '\U0001F4CA',
        'CONG_EN_COURS':       '\U0001F334',
        'CONG_EN_ATTENTE':     '\U0001F334',
        'CONG_SOLDE_FAIBLE':   '\U0001F334',
        'CONG_ECHEANCE':       '\U0001F334',
        'MISS_EN_COURS':       '✈️',
        'MISS_A_VENIR':        '✈️',
        'ALERT_CONFLITS':      '⚠️',
        'ALERT_SOUS_EFFECTIF': '⚠️',
        'COMP_EXPIRENT':       '\U0001F393',
        'COMP_PAR_CERTIF':     '\U0001F393',
        'PLAN_QUARTS':         '\U0001F4C5',
        'PLAN_REGIMES':        '\U0001F4C5',
    }
    for code, icone in legacy.items():
        PredefinedQuestion.objects.filter(code=code).update(icone=icone)


class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0003_seed_predefined_questions'),
    ]

    operations = [
        # 1. Elargir la colonne icone (10 -> 40) pour accueillir noms Lucide
        migrations.AlterField(
            model_name='predefinedquestion',
            name='icone',
            field=models.CharField(
                max_length=40,
                blank=True,
                help_text='Nom icone Lucide (frontend)',
            ),
        ),
        # 2. Remplacer les emojis par les noms d'icones Lucide
        migrations.RunPython(remove_emojis, restore_emojis),
    ]
