from django.db import models
from django.conf import settings  # caso queira associar a um usuário (opcional)
from django.utils import timezone

from core.models.cliente_model import ClienteModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel


class DoacaoModel(models.Model):
    projeto = models.ForeignKey(
        "ProjetoBeneficenciaModel",
        on_delete=models.CASCADE,
        related_name="doacoes",
        verbose_name="Projeto",
    )
    # Pode-se doar para um tipo específico de equipamento (FichaEquipamento)
    ficha_equipamento = models.ForeignKey(
        FichaEquipamentoModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Ficha Equipamento",
    )
    # Ou, se não houver ficha, pode-se usar texto livre para o tipo doado
    tipo_texto = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Tipo de equipamento (texto livre)",
    )
    quantidade = models.PositiveIntegerField(default=1, verbose_name="Quantidade doada")
    doador = models.ForeignKey(
        ClienteModel,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Doador",
    )
    data_doacao = models.DateTimeField(
        default=timezone.now, verbose_name="Data da doação"
    )

    class Meta:
        verbose_name = "Doação"
        verbose_name_plural = "Doações"
        ordering = ["-data_doacao"]

    def __str__(self):
        tipo = self.tipo_texto or (
            self.ficha_equipamento.tipo if self.ficha_equipamento else "Indefinido"
        )
        return f"Doação {self.quantidade}x {tipo} para Projeto {self.projeto.id}"
