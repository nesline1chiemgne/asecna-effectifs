"""Modeles pour la detection de conflit d'effectif et le coulissement (CU11, CU12, CU13)."""
from django.conf import settings
from django.db import models


class ConflitEffectif(models.Model):
    """Detection automatique de sous-effectif (CU11)."""

    class TypeEvenement(models.TextChoices):
        LEAVE_REQUEST = 'leave_request', 'Demande de conge'
        MISSION = 'mission', 'Mission'
        FORMATION = 'formation', 'Formation'
        ABSENCE = 'absence', 'Absence'

    class Statut(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        RESOLU_COULISSEMENT = 'resolu_coulissement', 'Resolu par coulissement'
        RESOLU_REFUS = 'resolu_refus', 'Resolu par refus'
        RESOLU_ANNULATION = 'resolu_annulation', 'Resolu par annulation'
        ESCALADE_RH = 'escalade_rh', 'Escalade RH'

    unite = models.ForeignKey('organisation.Unite', on_delete=models.CASCADE)
    date_critique = models.DateField()
    effectif_prevu = models.PositiveSmallIntegerField()
    seuil_minimum = models.PositiveSmallIntegerField()

    evenement_declencheur = models.CharField(max_length=30, choices=TypeEvenement.choices)
    evenement_id = models.PositiveBigIntegerField()
    evenements_conflictuels = models.JSONField(default=list, blank=True)

    statut = models.CharField(max_length=30, choices=Statut.choices, default=Statut.ACTIF)
    chef_unite = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conflits_geres',
    )

    date_detection = models.DateTimeField(auto_now_add=True)
    date_resolution = models.DateTimeField(null=True, blank=True)
    proposition = models.ForeignKey(
        'PropositionCoulissement',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='conflit_resolu',
    )

    class Meta:
        db_table = 'conflits_effectif'
        verbose_name = "Conflit d'effectif"
        verbose_name_plural = "Conflits d'effectif"
        ordering = ['-date_detection']
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['date_critique']),
            models.Index(fields=['unite']),
        ]

    def __str__(self):
        return f"Conflit {self.unite.code} le {self.date_critique} - {self.get_statut_display()}"


class PropositionCoulissement(models.Model):
    """Proposition de decalage de conge par le chef d'unite (CU12 + CU13)."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', "En attente de l'employe"
        ACCEPTEE = 'acceptee', 'Acceptee'
        REFUSEE = 'refusee', 'Refusee'
        CONTRE_PROPOSITION = 'contre_proposition', 'Contre-proposition'
        EXPIREE = 'expiree', 'Expiree'
        ANNULEE_CHEF = 'annulee_chef', 'Annulee par le chef'

    leave_request = models.ForeignKey(
        'conges.LeaveRequest',
        on_delete=models.CASCADE,
        related_name='propositions',
    )
    conflit = models.ForeignKey(
        ConflitEffectif,
        on_delete=models.CASCADE,
        related_name='propositions_emises',
    )

    date_debut_initiale = models.DateField()
    date_fin_initiale = models.DateField()

    date_debut_proposee = models.DateField()
    date_fin_proposee = models.DateField()
    decalage_jours = models.IntegerField()

    propose_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='propositions_envoyees',
    )
    message_chef = models.TextField(blank=True)
    suggere_par_ia = models.BooleanField(default=False)

    statut = models.CharField(max_length=30, choices=Statut.choices, default=Statut.EN_ATTENTE)
    motif_refus = models.TextField(blank=True)
    contre_proposition_dates = models.JSONField(null=True, blank=True)
    date_reponse = models.DateTimeField(null=True, blank=True)

    date_envoi = models.DateTimeField(auto_now_add=True)
    date_relance = models.DateTimeField(null=True, blank=True)
    nombre_relances = models.PositiveSmallIntegerField(default=0)
    date_expiration = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'propositions_coulissement'
        verbose_name = 'Proposition de coulissement'
        verbose_name_plural = 'Propositions de coulissement'
        ordering = ['-date_envoi']

    def __str__(self):
        return f"Proposition conge #{self.leave_request_id} - {self.get_statut_display()}"
