from django.contrib.auth.models import User
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.endereco_model import EnderecoModel


class ClienteModel(models.Model):
    """Modelo que representa um cliente no sistema."""

    id: int
    auth0_id = models.CharField(max_length=100, unique=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cliente")
    email = models.EmailField(
        _("Endereço de email"),
        unique=True,
    )
    nif = models.CharField(
        _("NIF"),
        max_length=9,
        blank=True,
        help_text=_("Número de identificação fiscal"),
    )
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
    endereco_envio = models.ForeignKey(
        EnderecoModel,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cliente_envio",
        verbose_name=_("Endereço de Envio"),
        help_text=_("Endereço para envio de produtos"),
    )
    endereco_faturacao = models.ForeignKey(
        EnderecoModel,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cliente_faturacao",
        verbose_name=_("Endereço de Faturação"),
        help_text=_("Endereço para faturação"),
    )

    class Meta:
        """Opções de metadados para o modelo Cliente."""

        verbose_name = _("Cliente")
        verbose_name_plural = _("Clientes")
        db_table = "clientes"

    def __str__(self) -> str:
        """Devolve uma representação em string do Cliente.

        Returns:
            str: Representação do Cliente
        """
        base_str = super().__str__()
        cliente_attrs = [
            f"Id: {self.id}",
            f"Auth0 Id: {self.auth0_id}",
            f"Email: {self.email}",
            f"NIF: {self.nif}",
            f"Nome completo: {self.nome_completo}",
            f"Nickname: {self.nickname}",
            f"Contacto: {self.contacto}",
            f"Endereço de envio: {self.endereco_envio}",
            f"Endereço de faturação: {self.endereco_faturacao}",
        ]
        return f"{base_str} | {' | '.join(cliente_attrs)}"
