from django.db import models
from django.utils.translation import gettext_lazy as _

from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.projeto_model import ProjetoBeneficenciaModel


class NecessidadeProjetoModel(models.Model):
    """Linha de necessidades: tipo livre OU ficha de equipamento + quantidade."""

    projeto = models.ForeignKey(
        ProjetoBeneficenciaModel,
        on_delete=models.CASCADE,
        related_name="necessidades",
    )

    # opção 1 - referência a ficha
    ficha_equipamento = models.ForeignKey(
        FichaEquipamentoModel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="necessidades_projeto",
        verbose_name=_("Ficha (opcional)"),
    )
    # opção 2 - texto livre (ex.: “Portátil 13''”)
    tipo_texto = models.CharField(
        _("Tipo (livre)"),
        max_length=100,
        blank=True,
        help_text=_("Preencher se não existir ficha concreta."),
    )

    quantidade = models.PositiveIntegerField(_("Quantidade necessária"), default=1)

    class Meta:
        """Metadados do modelo NecessidadeProjetoModel."""

        verbose_name = _("Necessidade de Projecto")
        verbose_name_plural = _("Necessidades de Projecto")
        db_table = "necessidades_projeto"

    def __str__(self) -> str:
        """Retorna uma representação em string do objeto NecessidadeProjetoModel."""
        alvo = self.ficha_equipamento or self.tipo_texto
        return f"{alvo} x{self.quantidade}"
