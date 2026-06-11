from django.db import models
from django.utils.translation import gettext_lazy as _


class EnderecoModel(models.Model):
    """Modelo que representa um endereço no sistema."""

    id: int
    rua = models.CharField(_("Rua"), max_length=255, help_text=_("Nome da rua"))
    numero = models.CharField(
        _("Número"),
        max_length=5,
        help_text=_("Número da porta"),
    )
    codigo_postal = models.CharField(
        _("Código Postal"), max_length=8, help_text=_("Código postal")
    )
    cidade = models.CharField(_("Cidade"), max_length=100)
    distrito = models.CharField(_("Distrito"), max_length=100)

    class Meta:
        """Opções de metadados para o modelo Endereço."""

        verbose_name = _("Endereço")
        verbose_name_plural = _("Endereços")
        db_table = "enderecos"

    def __str__(self) -> str:
        """Devolve uma representação em string do Endereço.

        Returns:
            str: Representação do Endereço completo.
        """
        base_str = super().__str__()
        endereco_attrs = [
            f"ID: {self.id}",
            f"Rua: {self.rua}",
            f"Número: {self.numero}",
            f"Código Postal: {self.codigo_postal}",
            f"Cidade: {self.cidade}",
            f"Distrito: {self.distrito}",
        ]
        return f"{base_str} | {' | '.join(endereco_attrs)}"
