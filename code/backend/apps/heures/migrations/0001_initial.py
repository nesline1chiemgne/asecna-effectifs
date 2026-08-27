from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('employees', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='HeuresManuelles',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('annee', models.PositiveIntegerField()),
                ('semaine', models.PositiveSmallIntegerField(help_text='Numero ISO 1-53')),
                ('heures_effectuees', models.DecimalField(decimal_places=2, help_text='Heures reellement effectuees (override)', max_digits=6)),
                ('commentaire', models.TextField(blank=True)),
                ('date_modification', models.DateTimeField(auto_now=True)),
                ('employee', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='heures_manuelles', to='employees.employee')),
                ('modifie_par', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='heures_modifiees', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Heures manuelles',
                'verbose_name_plural': 'Heures manuelles',
                'db_table': 'heures_manuelles',
                'ordering': ['-annee', '-semaine'],
                'unique_together': {('employee', 'annee', 'semaine')},
            },
        ),
    ]
