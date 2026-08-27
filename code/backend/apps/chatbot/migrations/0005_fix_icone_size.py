"""Corrige la taille de la colonne icone (10 -> 40) pour permettre
d'inserer 'alert-triangle' (14) et 'graduation-cap' (14)."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0004_remove_emojis_from_questions'),
    ]

    operations = [
        migrations.AlterField(
            model_name='predefinedquestion',
            name='icone',
            field=models.CharField(
                blank=True,
                help_text='Nom icone Lucide (frontend)',
                max_length=40,
            ),
        ),
    ]
