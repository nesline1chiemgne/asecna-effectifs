"""Admin Django pour l'organisation."""
from django.contrib import admin
from .models import Representation, Agence, Unite


@admin.register(Representation)
class RepresentationAdmin(admin.ModelAdmin):
    list_display = ('code', 'nom', 'pays', 'representant', 'is_active')
    list_filter = ('pays', 'is_active')
    search_fields = ('code', 'nom')


@admin.register(Agence)
class AgenceAdmin(admin.ModelAdmin):
    list_display = ('code', 'nom', 'representation', 'type_agence', 'ville', 'is_active')
    list_filter = ('representation', 'type_agence', 'is_active')
    search_fields = ('code', 'nom', 'ville')


@admin.register(Unite)
class UniteAdmin(admin.ModelAdmin):
    list_display = ('code', 'nom', 'agence', 'chef_unite', 'effectif_cible',
                    'effectif_minimum', 'horaires_type', 'is_active')
    list_filter = ('agence', 'horaires_type', 'is_active')
    search_fields = ('code', 'nom')
    list_editable = ('effectif_minimum',)
