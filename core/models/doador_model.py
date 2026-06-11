from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.endereco_model import EnderecoModel


class DoadorModel(models.Model):
    """Modelo que representa um doador no sistema."""

    id: int
    auth0_id = models.CharField(max_length=100, unique=True)
    email = models.EmailField(_("Endereço de email"), unique=True)
    nome_completo = models.CharField(_("Nome completo"), max_length=255)
    nickname = models.CharField(
        _("Nickname"),
        max_length=255,
        blank=True,
        help_text=_("Nome pelo qual deseja ser tratado"),
    )
    contacto = models.CharField(
        _("Contacto"),
        max_length=9,
        blank=False,
        unique=True,
        help_text=_("Número de telemóvel"),
    )
    endereco = models.ForeignKey(
        EnderecoModel,
        # Esta opção devia eliminar o endereço na base de dados mas o Django ainda não suporta
        on_delete=models.CASCADE,
        related_name="doador_endereco",
        verbose_name=_("Endereço"),
        help_text=_("Endereço do doador"),
    )

    class Meta:
        """Opções de metadados para o modelo Doador."""

        verbose_name = _("Doador")
        verbose_name_plural = _("Doadores")
        db_table = "doadores"

    def __str__(self) -> str:
        """Devolve uma representação em string do Doador.

        Returns:
            str: Representação do Doador
        """
        base_str = super().__str__()
        doador_attrs = [
            f"ID: {self.id}",
            f"Email: {self.email}",
            f"Nome completo: {self.nome_completo}",
            f"Nickname: {self.nickname}",
            f"Contacto: {self.contacto}",
            f"Endereço de residência: {self.endereco}",
        ]
        return f"{base_str} | {' | '.join(doador_attrs)}"
