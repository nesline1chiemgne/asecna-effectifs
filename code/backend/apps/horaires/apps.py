from django.apps import AppConfig


class HorairesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.horaires'
    verbose_name = 'Horaires, absences et alertes'

    def ready(self):
        # Importe les signaux pour qu'ils soient enregistres au demarrage
        from . import signals  # noqa: F401
