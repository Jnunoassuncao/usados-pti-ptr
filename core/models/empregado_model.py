from django.contrib.auth.models import User
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.endereco_model import EnderecoModel
from core.models.loja_model import LojaModel


class EmpregadoModel(models.Model):
    """Modelo que representa um empregado no sistema."""

    class GeneroOpcoes(models.TextChoices):
        """Escolhas possíveis para o género do empregado."""

        HOMEM = "homem", _("Homem")
        MULHER = "mulher", _("Mulher")
        NAO_BINARIO = "nao_binario", _("Não-binário")
        OUTRO = "outro", _("Outro")

    id: int
    auth0_id = models.CharField(max_length=100, unique=True)
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="empregado"
    )

    email = models.EmailField(_("Endereço de email"), unique=True)
    cartao_cidadao = models.CharField(
        _("Cartão de Cidadão"),
        max_length=13,
        unique=True,
        help_text=_("Número de identificação civil (Cartão de Cidadão)"),
    )
    nif = models.CharField(
        _("NIF"),
        max_length=9,
        unique=True,
        help_text=_("Número de identificação fiscal"),
    )
    nome_completo = models.CharField(_("Nome completo"), max_length=255)
    genero = models.CharField(
        _("Género"), max_length=20, choices=GeneroOpcoes.choices, blank=True
    )
    contacto = models.CharField(
        _("Contacto"),
        max_length=9,
        blank=False,
        unique=True,
        help_text=_("Número de telemóvel"),
    )
    data_nascimento = models.DateField(_("Data de Nascimento"))
    endereco = models.ForeignKey(
        EnderecoModel,
        # Esta opção devia eliminar o endereço na base de dados mas o Django ainda não suporta
        on_delete=models.CASCADE,
        related_name="empregado_endereco",
        verbose_name=_("Endereço de Residência"),
        help_text=_("Endereço residencial do empregado"),
    )
    numero_interno = models.IntegerField(
        _("Número interno"), unique=True, help_text=_("Número interno do empregado")
    )
    loja = models.ForeignKey(
        LojaModel,
        on_delete=models.CASCADE,
        related_name="empregado_loja",
        verbose_name=_("Loja"),
        help_text=_("Loja a que pertence o empregado"),
    )

    class Meta:
        """Opções de metadados para o modelo Empregado."""

        verbose_name = _("Empregado")
        verbose_name_plural = _("Empregados")
        db_table = "empregados"

    def __str__(self) -> str:
        """Devolve uma representação em string do Empregado.

        Returns:
            str: Representação do Empregado
        """
        base_str = super().__str__()
        empregado_attrs = [
            f"ID: {self.id}",
            f"Auth0 ID: {self.auth0_id}",
            f"Email: {self.email}",
            f"Cartão Cidadão: {self.cartao_cidadao}",
            f"NIF: {self.nif}",
            f"Nome completo: {self.nome_completo}",
            f"Género: {self.genero or 'N/A'}",
            f"Contacto: {self.contacto}",
            f"Data de nascimento: {self.data_nascimento}",
            f"Endereço: {self.endereco}",
            f"Número interno: {self.numero_interno}",
        ]
        return f"{base_str} | {' | '.join(empregado_attrs)}"
