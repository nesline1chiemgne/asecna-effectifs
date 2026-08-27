from django.conf import settings
from django.db import models


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    type_notification = models.CharField(max_length=50)
    titre = models.CharField(max_length=200)
    contenu = models.TextField(blank=True)
    lue = models.BooleanField(default=False)
    date_lecture = models.DateTimeField(null=True, blank=True)
    date_envoi = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)
    is_favorite = models.BooleanField(default=False, help_text="Notification importante mise en favori par le chef")

    class Meta:
        db_table = 'notifications'
        ordering = ['-date_envoi']
        indexes = [
            models.Index(fields=['user', 'lue']),
        ]
