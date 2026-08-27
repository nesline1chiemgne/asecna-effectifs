from django.conf import settings
from django.db import models


class Mission(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = 'brouillon', 'Brouillon'
        EN_ATTENTE = 'en_attente', 'En attente'
        VALIDEE = 'validee', 'Validee'
        REFUSEE = 'refusee', 'Refusee'
        EN_COURS = 'en_cours', 'En cours'
        TERMINEE = 'terminee', 'Terminee'
        ANNULEE = 'annulee', 'Annulee'

    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='missions',
    )
    unite = models.ForeignKey('organisation.Unite', on_delete=models.CASCADE)
    motif = models.CharField(max_length=500)
    lieu = models.CharField(max_length=200)
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.EN_ATTENTE)
    demande_par = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    cout_estime = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'missions'
        verbose_name = 'Mission'
        verbose_name_plural = 'Missions'
        ordering = ['-date_debut']

    def __str__(self):
        return f"Mission {self.employee} - {self.lieu} ({self.date_debut})"
