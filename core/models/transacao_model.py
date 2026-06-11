from django.contrib.auth.models import User
from django.db import models

from core.models.equipamento_model import EquipamentoModel


class TransacaoModel(models.Model):
    """Modelo que representa uma transação no sistema."""

    utilizador = models.ForeignKey(User, on_delete=models.CASCADE)
    equipamentos = models.ManyToManyField(
        EquipamentoModel,
        related_name="transacoes_equipamentos",
        verbose_name=("Equipamentos"),
    )
    data = models.DateTimeField(auto_now_add=True)
    preco_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        """Opções de metadados para o modelo Transacao."""

        db_table = "transacao"
        verbose_name = "Transação"
        verbose_name_plural = "Transações"

    def __str__(self) -> str:
        """Devolve uma representação em string da Transação.

        Returns:
            str: Representação da Transação
        """
        base_str = super().__str__()
        transacao_attrs = [
            f"ID: {self.id}",
            f"Utilizador: {self.utilizador}",
            f"Data: {self.data}",
            f"Preço total: {self.preco_total}",
        ]
        return f"{base_str} | {' | '.join(transacao_attrs)}"
