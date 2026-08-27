"""Modeles d'authentification pour ASECNA Effectifs."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Utilisateur etendu pour ASECNA."""

    class Role(models.TextChoices):
        EMPLOYE = 'EMPLOYE', 'Employe'
        CHEF_UNITE = 'CHEF_UNITE', "Chef d'unite"
        RH_AGENCE = 'RH_AGENCE', 'RH agence'
        ADMIN = 'ADMIN', 'Administrateur'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYE,
        verbose_name='Role',
    )
    nom = models.CharField(max_length=100, verbose_name='Nom')
    prenom = models.CharField(max_length=100, verbose_name='Prenom')
    matricule = models.CharField(max_length=20, unique=True, null=True, blank=True)
    telephone = models.CharField(max_length=20, blank=True)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.get_role_display()})"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class LoginHistory(models.Model):
    """Historique des connexions (audit + securite)."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='login_history',
    )
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500, blank=True)
    success = models.BooleanField(default=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'login_history'
        verbose_name = 'Historique de connexion'
        verbose_name_plural = 'Historique des connexions'
        ordering = ['-timestamp']

    def __str__(self):
        status = 'OK' if self.success else 'KO'
        return f"{self.user} - {self.timestamp} [{status}]"
