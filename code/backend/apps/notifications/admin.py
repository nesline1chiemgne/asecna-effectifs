from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotifAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type_notification', 'titre', 'lue', 'date_envoi')
    list_filter = ('type_notification', 'lue')
    search_fields = ('user__nom', 'titre')
