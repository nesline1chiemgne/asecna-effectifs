"""Ajout d'un type generique 'Permission exceptionnelle'.

L'agent decrit son motif librement, le chef d'unite attribue le nombre
de jours effectivement accordes en fonction de la nature de la
permission (mariage, naissance, deces, maladie, autre...).
"""
from decimal import Decimal
from django.db import migrations


def forwards(apps, schema_editor):
    PT = apps.get_model('horaires', 'PermissionType')
    PT.objects.update_or_create(
        code='PERM_GENERIQUE',
        defaults={
            'libelle': 'Permission exceptionnelle',
            'categorie': 'HEUREUX',
            # 90 jours = borne haute (couvre le conge maternite)
            'duree_jours_max': Decimal('90'),
            'justificatif_requis': True,
            'validation_chef': True,
            'couleur': '',
        },
    )


def backwards(apps, schema_editor):
    apps.get_model('horaires', 'PermissionType').objects.filter(
        code='PERM_GENERIQUE').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('horaires', '0003_add_conge_maternite'),
    ]
    operations = [
        migrations.RunPython(forwards, backwards),
    ]
