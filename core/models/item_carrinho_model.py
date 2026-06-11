from decimal import Decimal

from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.carrinho_model import CarrinhoModel
from core.models.equipamento_model import EquipamentoModel


class ItemCarrinhoModel(models.Model):
    """Modelo que representa um item do carrinho."""

    carrinho = models.ForeignKey(
        CarrinhoModel, related_name="itens", on_delete=models.CASCADE
    )
    equipamento = models.ForeignKey(EquipamentoModel, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(default=1)

    class Meta:
        """Opções de metadados para o modelo ItemCarrinho."""

        verbose_name = _("Item do Carrinho")
        verbose_name_plural = _("Itens do Carrinho")
        db_table = "item_carrinho"

    def __str__(self) -> str:
        """Devolve uma representação em string do ItemCarrinho.

        Returns:
            str: Representação do ItemCarrinho
        """
        base_str = super().__str__()
        item_attrs = [
            f"ID: {self.pk}",
            f"Equipamento: {self.equipamento}",
            f"Quantidade: {self.quantidade}",
        ]
        return f"{base_str} | {' | '.join(item_attrs)}"

    @property
    def preco_total(self):
        """Calcula o preço total do item no carrinho.

        Returns:
            int: Preço total do item.
        """
        return self.equipamento.preco_final * Decimal(self.quantidade)
