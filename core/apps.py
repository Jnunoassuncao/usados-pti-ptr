from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Classe de configuração para a app 'core'."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "core"

    def ready(self):
        """Este método é chamado quando a aplicação está pronta."""
        # ↓ isto ativa os signals ↓
        import core.signals  # noqa: F401, PLC0415
