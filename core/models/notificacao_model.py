from typing import ClassVar

from django.contrib.auth.models import User
from django.db import models


class NotificacaoModel(models.Model):
    """Modelo que representa uma notificação no sistema."""

    tipo_destinatario = models.CharField(
        max_length=20,
        choices=[
            ("cliente", "Cliente"),
            ("empregado", "Empregado"),
        ],
        default="cliente",
    )

    # Se for para cliente, este campo é preenchido; se for para "empregado", fica null
    destinatario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notificacoes",
    )

    titulo = models.CharField(max_length=200)
    mensagem = models.TextField()
    lida = models.BooleanField(default=False)
    data_criada = models.DateTimeField(auto_now_add=True)
    tipo = models.CharField(max_length=50)

    class Meta:
        """Opções de metadados para o modelo Notificação."""

        verbose_name = "Notificação"
        verbose_name_plural = "Notificações"
        db_table = "notificacoes"
        ordering: ClassVar[list[str]] = ["-data_criada"]

    def __str__(self) -> str:
        """Devolve uma representação em string da Notificação.

        Returns:
            str: Representação da Notificação
        """
        if self.destinatario:
            return f"{self.titulo} -> {self.destinatario.username}"
        return f"{self.titulo} -> ({self.tipo_destinatario})"
