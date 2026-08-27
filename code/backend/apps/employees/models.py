"""Modeles pour les employes ASECNA."""
from django.conf import settings
from django.db import models


class CategoriePro(models.Model):
    """Categorie professionnelle (CTA, technicien meteo, etc.)."""
    code = models.CharField(max_length=20, unique=True)
    libelle = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'categories_pro'
        verbose_name = 'Categorie professionnelle'
        verbose_name_plural = 'Categories professionnelles'

    def __str__(self):
        return f"{self.code} - {self.libelle}"


class Employee(models.Model):
    """Employe ASECNA."""

    class RegimeTravail(models.TextChoices):
        BUREAU = 'BUREAU', 'Service de bureau (8h/j L-V)'
        QUART = 'QUART', 'Service de quart (jour/nuit, alternance 48h-55h)'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='employee',
    )
    unite = models.ForeignKey(
        'organisation.Unite',
        on_delete=models.PROTECT,
        related_name='employees',
    )
    categorie = models.ForeignKey(
        CategoriePro,
        on_delete=models.PROTECT,
        related_name='employees',
    )
    matricule = models.CharField(max_length=20, unique=True)
    poste = models.CharField(max_length=150, blank=True, verbose_name='Poste / Fonction')
    regime_travail = models.CharField(
        max_length=10,
        choices=RegimeTravail.choices,
        default=RegimeTravail.BUREAU,
        verbose_name='Regime de travail',
        help_text="BUREAU = 8h/j L-V. QUART = service alterne jour/nuit avec alternance 48h-55h.",
    )
    date_embauche = models.DateField()
    date_naissance = models.DateField(null=True, blank=True)
    adresse = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'employees'
        verbose_name = 'Employe'
        verbose_name_plural = 'Employes'
        ordering = ['user__nom', 'user__prenom']
        indexes = [
            models.Index(fields=['regime_travail', 'is_active'], name='IDX_emp_regime_active'),
        ]

    def __str__(self):
        return f"{self.matricule} - {self.user.nom_complet}"

    @property
    def est_agent_quart(self):
        """Retourne True si l'agent est en service de quart (soumis aux règles 48h/55h)."""
        return self.regime_travail == self.RegimeTravail.QUART
