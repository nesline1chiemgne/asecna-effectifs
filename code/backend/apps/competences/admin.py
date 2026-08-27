from django.contrib import admin
from .models import Skill, EmployeeSkill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('code', 'libelle', 'duree_validite_mois', 'obligatoire_pour_atc')
    search_fields = ('code', 'libelle')


@admin.register(EmployeeSkill)
class EmployeeSkillAdmin(admin.ModelAdmin):
    list_display = ('employee', 'skill', 'date_obtention', 'date_expiration', 'niveau')
    list_filter = ('skill',)
    search_fields = ('employee__user__nom',)
