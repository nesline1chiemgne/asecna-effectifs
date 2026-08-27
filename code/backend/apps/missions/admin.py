from django.contrib import admin
from .models import Mission


@admin.register(Mission)
class MissionAdmin(admin.ModelAdmin):
    list_display = ('id', 'employee', 'lieu', 'date_debut', 'date_fin', 'statut')
    list_filter = ('statut', 'unite')
    search_fields = ('employee__user__nom', 'lieu', 'motif')
    date_hierarchy = 'date_debut'
