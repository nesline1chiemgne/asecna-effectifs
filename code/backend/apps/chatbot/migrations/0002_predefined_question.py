"""Ajoute le modele PredefinedQuestion et le champ question_code sur
ChatMessage. Migration ecrite a la main (menu guide V2, juillet 2026).
"""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='PredefinedQuestion',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('code', models.CharField(max_length=40, unique=True)),
                (
                    'categorie',
                    models.CharField(
                        choices=[
                            ('Effectifs', 'Effectifs'),
                            ('Conges', 'Conges'),
                            ('Missions', 'Missions'),
                            ('Alertes', 'Alertes'),
                            ('Competences', 'Competences'),
                            ('Planning', 'Planning'),
                        ],
                        max_length=20,
                    ),
                ),
                ('question', models.CharField(max_length=255)),
                ('ordre', models.PositiveSmallIntegerField(default=0)),
                (
                    'icone',
                    models.CharField(
                        blank=True,
                        help_text='Nom icone Lucide (frontend)',
                        max_length=40,  # Fix: 10 -> 40 pour accommoder "alert-triangle" (14) etc.
                    ),
                ),
                ('is_active', models.BooleanField(default=True)),
            ],
            options={
                'verbose_name': 'Question predefinie',
                'verbose_name_plural': 'Questions predefinies',
                'db_table': 'chatbot_predefined_questions',
                'ordering': ['categorie', 'ordre'],
            },
        ),
        migrations.AddField(
            model_name='chatmessage',
            name='question_code',
            field=models.CharField(
                blank=True,
                help_text='Code de la question predefinie',
                max_length=40,
            ),
        ),
    ]
