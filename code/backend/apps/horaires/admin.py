"""Interface d'administration Django pour l'app horaires."""
from django.contrib import admin
from .models import (
    QuartAlternanceHebdo, PermissionType, PermissionRequest,
    Maladie, RappelProactifIA,
)


@admin.register(QuartAlternanceHebdo)
class QuartAlternanceHebdoAdmin(admin.ModelAdmin):
    list_display = ('employee', 'annee', 'semaine_iso', 'cible_heures',
                    'heures_planifiees', 'statut_conformite', 'alerte_envoyee')
    list_filter = ('statut_conformite', 'alerte_envoyee', 'annee')
    search_fields = ('employee__matricule', 'employee__user__nom')
    date_hierarchy = 'date_debut_semaine'
    ordering = ('-date_debut_semaine',)


@admin.register(PermissionType)
class PermissionTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'libelle', 'categorie', 'duree_jours_max',
                    'justificatif_requis')
    list_filter = ('categorie',)
    search_fields = ('code', 'libelle')


@admin.register(PermissionRequest)
class PermissionRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'permission_type', 'date_debut', 'date_fin',
                    'jours_decomptes', 'statut')
    list_filter = ('statut', 'permission_type__categorie')
    search_fields = ('employee__matricule', 'motif')
    date_hierarchy = 'date_debut'
    raw_id_fields = ('valide_par',)


@admin.register(Maladie)
class MaladieAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date_debut', 'date_fin_prevue', 'duree_jours',
                    'a_provoque_decalage', 'statut')
    list_filter = ('statut', 'a_provoque_decalage')
    search_fields = ('employee__matricule', 'numero_certificat_medical')
    date_hierarchy = 'date_debut'
    raw_id_fields = ('leave_request_interrompu', 'leave_request_decale',
                     'employee_decale', 'declaree_par')


@admin.register(RappelProactifIA)
class RappelProactifIAAdmin(admin.ModelAdmin):
    list_display = ('titre', 'type_rappel', 'destinataire', 'date_evenement',
                    'canal', 'statut')
    list_filter = ('type_rappel', 'statut', 'canal', 'declenche_par_ia')
    search_fields = ('titre', 'message')
    date_hierarchy = 'date_evenement'
    raw_id_fields = ('destinataire', 'employee_concerne')
