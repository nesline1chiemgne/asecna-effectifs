from django.contrib import admin
from .models import CategoriePro, Employee


@admin.register(CategoriePro)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('code', 'libelle')
    search_fields = ('code', 'libelle')


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'user', 'unite', 'categorie', 'date_embauche', 'is_active')
    list_filter = ('unite', 'categorie', 'is_active')
    search_fields = ('matricule', 'user__nom', 'user__prenom', 'user__email')
    autocomplete_fields = ('user',)
