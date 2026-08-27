from django.contrib import admin
from .models import ConflitEffectif, PropositionCoulissement


@admin.register(ConflitEffectif)
class ConflitAdmin(admin.ModelAdmin):
    list_display = ('id', 'unite', 'date_critique', 'effectif_prevu',
                    'seuil_minimum', 'statut', 'date_detection')
    list_filter = ('statut', 'evenement_declencheur', 'unite')
    date_hierarchy = 'date_critique'


@admin.register(PropositionCoulissement)
class PropositionAdmin(admin.ModelAdmin):
    list_display = ('id', 'leave_request', 'date_debut_initiale', 'date_debut_proposee',
                    'decalage_jours', 'statut', 'suggere_par_ia', 'date_envoi')
    list_filter = ('statut', 'suggere_par_ia')
    search_fields = ('leave_request__employee__user__nom',)
    date_hierarchy = 'date_envoi'
