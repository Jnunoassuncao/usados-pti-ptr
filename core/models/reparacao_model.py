from django.db import models
from django.utils.timezone import now

from core.models.cliente_model import ClienteModel
from core.models.empregado_model import EmpregadoModel
from core.models.loja_model import LojaModel


class ReparacaoModel(models.Model):
    """Modelo para representar uma reparação."""

    class EstadoReparacao(models.TextChoices):
        """Escolhas possíveis para o estado da reparação."""

        EM_ESPERA = "Em Espera", "Em Espera"
        EM_CURSO = "Em Curso", "Em Curso"
        CONCLUIDO = "Concluído", "Concluído"

    id: int
    cliente = models.ForeignKey(
        ClienteModel, on_delete=models.CASCADE, related_name="reparacoes"
    )
    marca = models.CharField(max_length=100)
    modelo = models.CharField(max_length=100)
    tipo = models.CharField(max_length=50)
    descricao_problema = models.TextField()
    data_criacao = models.DateTimeField(default=now)
    empregado = models.ForeignKey(
        EmpregadoModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reparacoes",
    )
    loja = models.ForeignKey(
        LojaModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reparacoes",
    )
    diagnostico = models.TextField(default="", blank=True)
    pecas_substituir = models.JSONField(null=True, blank=True)
    custo_reparacao = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    aceito = models.BooleanField(default=False)
    concluido = models.BooleanField(default=False)
    estado = models.CharField(
        max_length=20,
        choices=EstadoReparacao.choices,
        default=EstadoReparacao.EM_ESPERA,
    )

    class Meta:
        """Opções de metadados para o modelo Reparacao."""

        db_table = "reparacao"
        verbose_name = "Reparacão"
        verbose_name_plural = "Reparações"

    def __str__(self) -> str:
        """Devolve uma representação em string da Reparação.

        Returns:
            str: Representação da Reparação
        """
        return (
            f"Reparação #{self.id} - Cliente: {self.cliente.nome_completo} "
            f"{self.cliente.contacto}, "
            f"Equipamento: {self.marca} {self.modelo} ({self.tipo})"
        )
