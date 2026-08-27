"""Ajout du conge maternite (femme enceinte : 3 mois = 90 jours) et
precision du libelle 'naissance' pour le pere.

Reversible.
"""
from decimal import Decimal
from django.db import migrations


def forwards(apps, schema_editor):
    PT = apps.get_model('horaires', 'PermissionType')
    # Nouveau : conge maternite (mere) - 90 jours (3 mois)
    PT.objects.update_or_create(
        code='PERM_MATERNITE',
        defaults={
            'libelle': 'Conge maternite (mere)',
            'categorie': 'HEUREUX',
            'duree_jours_max': Decimal('90'),
            'justificatif_requis': True,
            'validation_chef': True,
            'couleur': '',
        },
    )
    # Preciser le libelle de PERM_NAISSANCE (permission pere)
    PT.objects.filter(code='PERM_NAISSANCE').update(
        libelle="Naissance d'un enfant (pere)",
    )


def backwards(apps, schema_editor):
    PT = apps.get_model('horaires', 'PermissionType')
    PT.objects.filter(code='PERM_MATERNITE').delete()
    PT.objects.filter(code='PERM_NAISSANCE').update(
        libelle="Naissance d'un enfant",
    )


class Migration(migrations.Migration):
    dependencies = [
        ('horaires', '0002_seed_permission_types'),
    ]
    operations = [
        migrations.RunPython(forwards, backwards),
    ]
