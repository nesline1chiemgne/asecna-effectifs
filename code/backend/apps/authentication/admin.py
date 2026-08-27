"""Administration Django pour les utilisateurs."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, LoginHistory


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'nom', 'prenom', 'role', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'email', 'nom', 'prenom', 'matricule')
    ordering = ('nom',)

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informations ASECNA', {
            'fields': ('nom', 'prenom', 'matricule', 'telephone', 'role')
        }),
    )


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'ip_address', 'success', 'timestamp')
    list_filter = ('success', 'timestamp')
    search_fields = ('user__username', 'user__email', 'ip_address')
    readonly_fields = ('user', 'ip_address', 'user_agent', 'success', 'timestamp')
