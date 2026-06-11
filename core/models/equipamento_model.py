from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.loja_model import LojaModel


class EquipamentoModel(models.Model):
    """Modelo que representa um equipamento no sistema."""

    class EstadoConservacaoChoices(models.TextChoices):
        """Estados de conservação possíveis para um equipamento."""

        NOVO = "novo", _("novo")
        USADO = "usado", _("usado")
        DANIFICADO = "danificado", _("danificado")

    class EstadoEquipamento(models.TextChoices):
        """Estados possíveis para um equipamento."""

        DISPONIVEL = "disponivel", _("Disponível")
        VENDIDO = "vendido", _("Vendido")
        CARRINHO = "carrinho", _("Carrinho")

    numero_exemplar = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("Número do Exemplar"),
        help_text=_("Identificador único interno do exemplar"),
    )
    data_disponibilizacao = models.DateField(
        auto_now_add=True,
        verbose_name=_("Data de Disponibilização"),
        help_text=_("Data em que o equipamento ficou disponível"),
    )
    estado_conservacao = models.CharField(
        max_length=15,
        choices=EstadoConservacaoChoices.choices,
        verbose_name=_("Estado de Conservação"),
        help_text=_("Estado atual do equipamento"),
    )
    preco_final = models.DecimalField(
        _("Preço de Referência"),
        max_digits=8,
        decimal_places=2,
        help_text=_("Preço de mercado"),
    )
    ficha_equipamento = models.ForeignKey(
        FichaEquipamentoModel,
        on_delete=models.CASCADE,
        related_name="equipamentos",
        verbose_name=_("Ficha de Equipamento"),
    )

    status = models.CharField(
        max_length=15,
        choices=EstadoEquipamento.choices,
        default=EstadoEquipamento.DISPONIVEL,
        verbose_name=_("Status"),
        help_text=_("Estado atual do equipamento"),
    )

    loja = models.ForeignKey(
        LojaModel,
        on_delete=models.CASCADE,
        related_name="equipamentos",
        verbose_name=_("Loja"),
        null=True,
    )

    class Meta:
        """Opções de metadados para o modelo Equipamento."""

        verbose_name = _("Equipamento")
        verbose_name_plural = _("Equipamentos")
        db_table = "equipamentos"

    def __str__(self) -> str:
        """Devolve uma representação em string do Equipamento.

        Returns:
            str: Representação da Equipamento
        """
        base_str = super().__str__()
        equipamento_attrs = [
            f"ID: {self.pk}",
            f"Exemplar: {self.numero_exemplar}",
            f"Data de Disponibilização: {self.data_disponibilizacao}",
            f"Estado: {self.estado_conservacao}",
            f"Preço: {self.preco_final}€",
            f"Ficha: {self.ficha_equipamento}",
            f"Estado: {self.status}",
        ]
        return f"{base_str} | {' | '.join(equipamento_attrs)}"
