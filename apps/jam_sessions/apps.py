from django.apps import AppConfig


class JamSessionsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.jam_sessions"

    def ready(self):
        import apps.jam_sessions.signals  # noqa