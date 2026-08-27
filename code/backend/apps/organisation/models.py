"""Modeles de l'organisation hierarchique ASECNA : Representation > Agence > Unite."""
from django.conf import settings
from django.db import models


class Representation(models.Model):
    """Une representation ASECNA dans un Etat membre (ex: Cameroun)."""
    code = models.CharField(max_length=10, unique=True)
    nom = models.CharField(max_length=200)
    pays = models.CharField(max_length=100)
    representant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='representations_dirigees',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'representations'
        verbose_name = 'Representation'
        verbose_name_plural = 'Representations'

    def __str__(self):
        return f"{self.code} - {self.nom}"


class Agence(models.Model):
    """Une agence ASECNA (aerodrome ou service central)."""

    class TypeAgence(models.TextChoices):
        AERODROME = 'aerodrome', 'Aerodrome'
        SERVICE_CENTRAL = 'service_central', 'Service central'
        DELEGATION = 'delegation', 'Delegation'

    code = models.CharField(max_length=10)
    nom = models.CharField(max_length=200)
    representation = models.ForeignKey(
        Representation,
        on_delete=models.CASCADE,
        related_name='agences',
    )
    type_agence = models.CharField(max_length=20, choices=TypeAgence.choices)
    ville = models.CharField(max_length=100)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='agences_dirigees',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'agences'
        verbose_name = 'Agence'
        verbose_name_plural = 'Agences'
        unique_together = (('code', 'representation'),)

    def __str__(self):
        return f"{self.code} - {self.nom}"


class Unite(models.Model):
    """Une unite operationnelle au sein d'une agence."""

    class HorairesType(models.TextChoices):
        JOUR = 'jour', 'Jour (8h-17h)'
        QUART_3X8 = 'quart_3x8', 'Quarts 3x8'
        H24_7 = 'h24_7', '24h/24 7j/7'
        ASTREINTE = 'astreinte', 'Astreinte'

    code = models.CharField(max_length=20)
    nom = models.CharField(max_length=200)
    agence = models.ForeignKey(
        Agence,
        on_delete=models.CASCADE,
        related_name='unites',
    )
    chef_unite = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='unites_dirigees',
    )

    effectif_cible = models.PositiveSmallIntegerField(default=0)
    effectif_minimum = models.PositiveSmallIntegerField(
        default=3,
        help_text="Nombre minimum d'agents en service simultanement",
    )

    horaires_type = models.CharField(
        max_length=20,
        choices=HorairesType.choices,
        default=HorairesType.JOUR,
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'unites'
        verbose_name = 'Unite'
        verbose_name_plural = 'Unites'
        unique_together = (('code', 'agence'),)

    def __str__(self):
        return f"{self.code} - {self.nom}"

    def effectif_disponible(self, date_critique):
        """Calcule l'effectif present a une date donnee.
        Soustrait : conges (validee + en_cours), missions (validee + en_cours), maladies en cours."""
        from apps.employees.models import Employee
        from apps.conges.models import LeaveRequest
        from apps.missions.models import Mission

        active_employees = Employee.objects.filter(
            unite=self,
            is_active=True,
        ).count()

        # Tous les conges actifs (validee OU en_cours) couvrant la date
        on_leave = LeaveRequest.objects.filter(
            employee__unite=self,
            statut__in=['validee', 'en_cours'],
            date_debut__lte=date_critique,
            date_fin__gte=date_critique,
        ).count()

        # Toutes les missions actives (validee OU en_cours) couvrant la date
        on_mission = Mission.objects.filter(
            employee__unite=self,
            statut__in=['validee', 'en_cours'],
            date_debut__lte=date_critique,
            date_fin__gte=date_critique,
        ).count()

        # Maladies en cours couvrant la date
        on_maladie = 0
        try:
            from apps.horaires.models import Maladie
            on_maladie = Maladie.objects.filter(
                employee__unite=self,
                statut__in=['declaree', 'en_cours'],
                date_debut__lte=date_critique,
                date_fin_prevue__gte=date_critique,
            ).count()
        except Exception:
            pass

        return active_employees - on_leave - on_mission - on_maladie

    def a_un_conflit_effectif(self, date_critique):
        """Retourne True si l'effectif passerait sous le seuil minimum."""
        return self.effectif_disponible(date_critique) < self.effectif_minimum
