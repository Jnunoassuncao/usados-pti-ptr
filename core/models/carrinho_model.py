from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.cliente_model import ClienteModel


class CarrinhoModel(models.Model):
    """Modelo que representa um carrinho de compras de um utilizador."""

    utilizador = models.ForeignKey(
        ClienteModel,
        on_delete=models.CASCADE,
        related_name="carrinhos",
        verbose_name=_("Utilizador"),
        help_text=_("Utilizador dono do carrinho"),
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Opções de metadados para o modelo Carrinho."""

        verbose_name = _("Carrinho")
        verbose_name_plural = _("Carrinhos")
        db_table = "carrinho"

    def __str__(self) -> str:
        """Devolve uma representação em string do Carrinho.

        Returns:
            str: Representação do Carrinho
        """
        base_str = super().__str__()
        carrinho_attrs = [
            f"ID: {self.pk}",
            f"Utilizador: {self.utilizador.nickname}",
            f"Criado em: {self.criado_em}",
        ]
        return f"{base_str} | {' | '.join(carrinho_attrs)}"

    @property
    def preco_total(self):
        """Calcula o preço total do carrinho.

        Returns:
            int: Preço total do carrinho.
        """
        return sum(item.preco_total for item in self.itens.all())
