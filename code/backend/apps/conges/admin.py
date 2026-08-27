from django.contrib import admin
from .models import LeaveType, LeaveBalance, LeaveRequest


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ('code', 'libelle', 'max_jours_annee', 'decompte_jours_ouvres')


@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'annee', 'solde_acquis',
                    'solde_pris', 'solde_restant')
    list_filter = ('annee', 'leave_type')
    search_fields = ('employee__user__nom', 'employee__user__prenom')


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'date_debut', 'date_fin',
                    'jours_decomptes', 'statut', 'valide_par')
    list_filter = ('statut', 'leave_type', 'date_debut')
    search_fields = ('employee__user__nom', 'employee__user__prenom')
    date_hierarchy = 'date_debut'
