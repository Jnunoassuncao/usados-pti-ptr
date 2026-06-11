from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.cliente_model import ClienteModel
from core.models.equipamento_model import EquipamentoModel


class FavoritoModel(models.Model):
    """Modelo que representa um interesse no sistema."""

    cliente = models.ForeignKey(
        ClienteModel, on_delete=models.CASCADE, related_name="interessados"
    )
    equipamento = models.ForeignKey(
        EquipamentoModel, on_delete=models.CASCADE, related_name="favoritos"
    )
    data_criacao = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Opções de metadados para o modelo Favorito."""

        verbose_name = _("Favorito")
        verbose_name_plural = _("Favoritos")
        db_table = "favoritos"
        unique_together = ("cliente", "equipamento")

    def __str__(self) -> str:
        """Devolve uma representação em string do Favorito.

        Returns:
            str: Representação da Interesse
        """
        base_str = super().__str__()

        loja_attrs = [
            f"Cliente: {self.cliente}",
            f"Equipamento: {self.equipamento}",
            f"Data de Criação: {self.data_criacao}",
        ]

        return f"{base_str} | {' | '.join(loja_attrs)}"
