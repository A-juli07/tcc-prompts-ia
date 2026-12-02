from django.apps import AppConfig


class BibliotecaConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "biblioteca"
    verbose_name = "Biblioteca Online"

    def ready(self):
        from . import signals  # noqa: F401
