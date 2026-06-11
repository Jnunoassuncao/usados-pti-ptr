from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.endereco_model import EnderecoModel


class LojaModel(models.Model):
    """Modelo que representa uma loja no sistema."""

    id: int
    nipc = models.CharField(
        _("NIPC"),
        max_length=9,
        unique=True,
        help_text=_("Número de Identificação de Pessoa Coletiva"),
    )
    nome = models.CharField(_("Nome"), max_length=255)
    contacto = models.CharField(
        _("Contacto"),
        max_length=9,
        blank=False,
        unique=True,
        help_text=_("Número de telefone"),
    )
    email = models.EmailField(_("Endereço de email"), unique=True)
    endereco = models.ForeignKey(
        EnderecoModel,
        on_delete=models.CASCADE,
        related_name="loja_endereco",
        verbose_name=_("Endereço"),
        help_text=_("Endereço da loja"),
    )
    latitude = models.DecimalField(_("Latitude"), max_digits=9, decimal_places=6)
    longitude = models.DecimalField(_("Longitude"), max_digits=9, decimal_places=6)

    class Meta:
        """Opções de metadados para o modelo Loja."""

        verbose_name = _("Loja")
        verbose_name_plural = _("Lojas")
        db_table = "lojas"

    def __str__(self) -> str:
        """Devolve uma representação em string da Loja.

        Returns:
            str: Representação da Loja
        """
        return f"Loja #{self.id} | {self.nome}"
