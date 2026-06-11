from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.cliente_model import ClienteModel
from core.models.empregado_model import EmpregadoModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel


class VendaModel(models.Model):
    """Proposta de venda feita por um utilizador."""

    class EstadoConservacaoChoices(models.TextChoices):
        """Escolhas possíveis para o estado de conservação do equipamento."""

        NOVO = "novo", _("Novo")
        USADO = "usado", _("Usado")
        DANIFICADO = "danificado", _("Danificado")

    class EstadoVendaChoices(models.TextChoices):
        """Escolhas possíveis para o estado da venda."""

        PENDENTE = "pendente", _("Pendente")
        APROVADA = "aprovada", _("Aprovada")
        REJEITADA = "rejeitada", _("Rejeitada")

    ficha_equipamento = models.ForeignKey(
        FichaEquipamentoModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="vendas",
        verbose_name=_("Ficha do Equipamento"),
    )

    marca = models.CharField(_("Marca"), max_length=100, blank=True)
    modelo = models.CharField(_("Modelo"), max_length=100, blank=True)
    tipo = models.CharField(_("Tipo"), max_length=50, blank=True)
    ano_lancamento = models.IntegerField(_("Ano de Lançamento"), null=True, blank=True)

    estado_conservacao = models.CharField(
        max_length=15,
        choices=EstadoConservacaoChoices.choices,
        verbose_name=_("Estado de Conservação"),
    )

    preco_pretendido = models.DecimalField(
        _("Preço Pretendido (€)"),
        max_digits=8,
        decimal_places=2,
    )

    imagem_upload = models.ImageField(
        upload_to="vendas/",
        verbose_name=_("Imagem do Equipamento"),
        null=True,
        blank=True,
    )

    origem_manual = models.BooleanField(
        default=False,
        verbose_name=_("Ficha inserida manualmente?"),
    )

    data_submissao = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("Data de Submissão"),
    )

    estado_venda = models.CharField(
        max_length=20,
        choices=EstadoVendaChoices.choices,
        default=EstadoVendaChoices.PENDENTE,
        verbose_name=_("Estado da Venda"),
        help_text=_("Aprovada, Rejeitada ou Pendente"),
    )
    submetido_por = models.ForeignKey(
        ClienteModel,
        on_delete=models.CASCADE,
        related_name="vendas_submetidas",
        verbose_name=_("Submetido por"),
        help_text=_("Utilizador que submeteu esta proposta"),
    )

    avaliado_por = models.ForeignKey(
        EmpregadoModel,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="vendas_avaliadas",
        verbose_name=_("Avaliado por"),
        help_text=_("Empregado que avaliou esta proposta"),
    )

    data_avaliacao = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Data da Avaliação"),
    )

    class Meta:
        """Opções de metadados para o modelo VendaModel."""

        verbose_name = _("Proposta de Venda")
        verbose_name_plural = _("Propostas de Venda")
        db_table = "vendas"

    def __str__(self) -> str:
        """Retorna uma representação em string do objeto VendaModel."""
        tipo = "Manual" if self.origem_manual else "Ficha"
        return f"[{self.estado_venda.upper()}] Venda {tipo} - {self.pk}"
