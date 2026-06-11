from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.endereco_model import EnderecoModel


class OrganizadorModel(models.Model):
    """Modelo que representa um organizador de eventos ou campanhas no sistema."""

    id: int
    auth0_id = models.CharField(max_length=100, unique=True)
    email = models.EmailField(_("Endereço de email"), unique=True)
    nome = models.CharField(_("Nome da organização"), max_length=255)
    contacto = models.CharField(
        _("Contacto"),
        max_length=9,
        blank=False,
        unique=True,
        help_text=_("Número de telemóvel"),
    )
    sede = models.ForeignKey(
        EnderecoModel,
        on_delete=models.CASCADE,
        related_name="organizadores_sede",
        verbose_name=_("Endereço da sede"),
        help_text=_("Endereço principal do organizador"),
    )

    class Meta:
        """Opções de metadados para o modelo Organizador."""

        verbose_name = _("Organizador")
        verbose_name_plural = _("Organizadores")
        db_table = "organizadores"

    def __str__(self) -> str:
        """Devolve uma representação em string do Organizador.

        Returns:
            str: Representação do Organizador completo.
        """
        base_str = super().__str__()
        organizador_attrs = [
            f"ID: {self.id}",
            f"Email: {self.email}",
            f"Nome: {self.nome}",
            f"Contacto: {self.contacto}",
            f"Sede: {self.sede}",
        ]
        return f"{base_str} | {' | '.join(organizador_attrs)}"
