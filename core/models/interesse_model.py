from django.db import models

from core.models.cliente_model import ClienteModel
from core.models.loja_model import LojaModel


class InteresseModel(models.Model):
    """Modelo que representa o interesse de um cliente no sistema."""

    id: int
    cliente = models.ForeignKey(
        ClienteModel, on_delete=models.CASCADE, related_name="interesses"
    )
    marca = models.CharField(max_length=100, default="Desconhecida")
    modelo = models.CharField(max_length=100, default="Desconhecida")
    loja = models.ForeignKey(
        LojaModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="interesses",
    )
    preco_min = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    preco_max = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    ano_min = models.PositiveIntegerField(null=True, blank=True)
    ano_max = models.PositiveIntegerField(null=True, blank=True)

    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Opções de metadados para o modelo Interesse."""

        db_table = "interesses"
        verbose_name = "Interesse"
        verbose_name_plural = "Interesses"

    def __str__(self) -> str:
        """Devolve uma representação em string do Interesse.

        Returns:
            str: Representação do Interesse.
        """
        base_str = super().__str__()
        interesse_attrs = [
            f"ID: {self.id}",
            f"Cliente: {self.cliente}",
            f"Marca: {self.marca}",
            f"Modelo: {self.modelo}",
            f"Preço Mínimo: {self.preco_min}",
            f"Preço Máximo: {self.preco_max}",
            f"Ano Mínimo: {self.ano_min}",
            f"Ano Máximo: {self.ano_max}",
            f"Data de Criação: {self.data_criacao}",
        ]
        return f"{base_str} | {' | '.join(interesse_attrs)}"
