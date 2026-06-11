from django.db import models
from django.utils.translation import gettext_lazy as _


class AdminModel(models.Model):
    """Modelo que representa um administrador no sistema."""

    id: int
    auth0_id = models.CharField(max_length=100, unique=True)

    class Meta:
        """Opções de metadados para o modelo Admin."""

        verbose_name = _("Admin")
        verbose_name_plural = _("Admins")
        db_table = "admins"

    def __str__(self) -> str:
        """Devolve uma representação em string do Admin.

        Returns:
            str: Representação do Admin
        """
        base_str = super().__str__()
        admin_attrs = [
            f"ID: {self.id}",
            f"Auth0 ID: {self.auth0_id}",
        ]
        return f"{base_str} | {' | '.join(admin_attrs)}"
