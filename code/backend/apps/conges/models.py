"""Modeles pour la gestion des conges ASECNA."""
from django.conf import settings
from django.db import models


class LeaveType(models.Model):
    """Type de conge (annuel, maladie, exceptionnel...)."""
    code = models.CharField(max_length=20, unique=True)
    libelle = models.CharField(max_length=200)
    max_jours_annee = models.PositiveSmallIntegerField()
    decompte_jours_ouvres = models.BooleanField(default=True)

    class Meta:
        db_table = 'leave_types'
        verbose_name = 'Type de conge'
        verbose_name_plural = 'Types de conges'

    def __str__(self):
        return f"{self.libelle} ({self.max_jours_annee}j/an)"


class LeaveBalance(models.Model):
    """Solde de conges par employe, type et annee."""
    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leave_balances',
    )
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    annee = models.PositiveSmallIntegerField()
    solde_acquis = models.DecimalField(max_digits=5, decimal_places=2)
    solde_pris = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    solde_restant = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        db_table = 'leave_balances'
        verbose_name = 'Solde de conge'
        verbose_name_plural = 'Soldes de conges'
        unique_together = (('employee', 'leave_type', 'annee'),)


class LeaveRequest(models.Model):
    """Demande de conge."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente chef'
        EN_ATTENTE_RH = 'en_attente_rh', 'En attente RH'
        PROPOSITION_COULISSEMENT = 'proposition_coulissement', 'Proposition de coulissement'
        VALIDEE = 'validee', 'Validee'
        REFUSEE = 'refusee', 'Refusee'
        EN_COURS = 'en_cours', 'En cours'
        TERMINEE = 'terminee', 'Terminee'
        ANNULEE = 'annulee', 'Annulee'

    employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.CASCADE,
        related_name='leave_requests',
    )
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT)
    date_debut = models.DateField()
    date_fin = models.DateField()
    jours_decomptes = models.DecimalField(max_digits=5, decimal_places=2)
    motif = models.TextField(blank=True)
    justificatif_url = models.URLField(blank=True)
    statut = models.CharField(
        max_length=30,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE,
    )
    motif_refus = models.TextField(blank=True)
    valide_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='conges_valides',
    )
    date_validation = models.DateTimeField(null=True, blank=True)
    commentaire_chef = models.TextField(blank=True)
    remplacant = models.ForeignKey(
        'employees.Employee',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='remplacements',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'leave_requests'
        verbose_name = 'Demande de conge'
        verbose_name_plural = 'Demandes de conges'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['date_debut', 'date_fin']),
            models.Index(fields=['employee', 'statut']),
        ]

    def __str__(self):
        return f"{self.employee} - {self.date_debut} a {self.date_fin} ({self.get_statut_display()})"

    def calculer_jours(self):
        """Calcule le nombre de jours du conge (jours ouvres si applicable)."""
        from datetime import timedelta
        if not self.date_debut or not self.date_fin:
            return 0
        delta = (self.date_fin - self.date_debut).days + 1
        if self.leave_type.decompte_jours_ouvres:
            jours = 0
            d = self.date_debut
            while d <= self.date_fin:
                if d.weekday() < 5:  # 0=lundi, 6=dimanche
                    jours += 1
                d += timedelta(days=1)
            return jours
        return delta

    def save(self, *args, **kwargs):
        if not self.jours_decomptes:
            self.jours_decomptes = self.calculer_jours()
        super().save(*args, **kwargs)

    @property
    def statut_effectif(self):
        """Statut reel du conge calcule dynamiquement selon la date du jour.

        Resout le probleme des conges valides dont la date de fin est
        passee mais qui restent en base au statut 'validee' ou 'en_cours'.
        La verite est toujours cote calcul : le statut expose au frontend
        doit refleter l'etat reel au jour J.
        """
        from datetime import date
        today = date.today()
        if self.statut in ('validee', 'en_cours'):
            if self.date_fin < today:
                return 'terminee'
            if self.date_debut <= today <= self.date_fin:
                return 'en_cours'
            return 'validee'
        return self.statut
