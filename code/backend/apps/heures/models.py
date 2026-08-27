"""Modele pour override manuel des heures hebdo par le chef d'unite.

Le calcul automatique (services.py) reste la reference. Le chef peut
toutefois ajuster les heures reellement effectuees d'un agent sur une
semaine donnee (annee ISO + numero de semaine) — par exemple pour prendre
en compte des heures supplementaires ou une reduction ponctuelle.
"""
from django.db import models
from django.conf import settings


class HeuresManuelles(models.Model):
    """Override des heures hebdomadaires effectuees pour un agent."""

    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='heures_manuelles',
    )
    annee = models.PositiveIntegerField()
    semaine = models.PositiveSmallIntegerField(help_text='Numero ISO 1-53')
    heures_effectuees = models.DecimalField(
        max_digits=6, decimal_places=2,
        help_text='Heures reellement effectuees (override)'
    )
    commentaire = models.TextField(blank=True)
    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='heures_modifiees',
    )
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'heures_manuelles'
        verbose_name = 'Heures manuelles'
        verbose_name_plural = 'Heures manuelles'
        unique_together = [('employee', 'annee', 'semaine')]
        ordering = ['-annee', '-semaine']

    def __str__(self):
        return f'{self.employee} S{self.semaine}/{self.annee} = {self.heures_effectuees}h'
