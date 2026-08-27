"""Seed les types de permission exceptionnelle accessibles par l'agent.

L'agent peut demander une permission pour :
  - Mariage
  - Naissance d'un enfant
  - Deces d'un proche (conjoint / parent / grand-parent)
  - Maladie courte (< 3 jours, sans certificat medical formel)

Reversible.
"""
from decimal import Decimal
from django.db import migrations


TYPES = [
    # (code, libelle, categorie, duree_jours_max, justificatif_requis)
    ('PERM_MARIAGE',        'Mariage',                    'HEUREUX',    4,  True),
    ('PERM_NAISSANCE',      'Naissance d\'un enfant (pere)', 'HEUREUX', 3,  True),
    ('PERM_MATERNITE',      'Conge maternite (mere)',     'HEUREUX',    90, True),
    ('PERM_DECES_CONJOINT', 'Deces conjoint / enfant',    'MALHEUREUX', 5,  True),
    ('PERM_DECES_PARENT',   'Deces parent / frere / soeur','MALHEUREUX', 3, True),
    ('PERM_DECES_GP',       'Deces grand-parent',         'MALHEUREUX', 2,  True),
    ('PERM_MALADIE',        'Maladie courte',             'MALHEUREUX', 3,  False),
]


def seed_forwards(apps, schema_editor):
    PermissionType = apps.get_model('horaires', 'PermissionType')
    for code, libelle, categorie, duree, just in TYPES:
        PermissionType.objects.update_or_create(
            code=code,
            defaults={
                'libelle': libelle,
                'categorie': categorie,
                'duree_jours_max': Decimal(str(duree)),
                'justificatif_requis': just,
                'validation_chef': True,
                'couleur': '',
            },
        )


def seed_reverse(apps, schema_editor):
    PermissionType = apps.get_model('horaires', 'PermissionType')
    PermissionType.objects.filter(
        code__in=[t[0] for t in TYPES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('horaires', '0001_initial'),
    ]
    operations = [
        migrations.RunPython(seed_forwards, seed_reverse),
    ]
