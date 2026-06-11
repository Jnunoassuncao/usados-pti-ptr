from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models.organizacao_model import OrganizacaoModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel


class ProjetoBeneficenciaModel(models.Model):
    """Campanha concreta que recolhe equipamentos para um fim específico."""

    organizacao = models.ForeignKey(
        OrganizacaoModel,
        on_delete=models.CASCADE,
        related_name="projetos",
        verbose_name=_("Organização"),
    )
    nome = models.CharField(_("Nome do projecto"), max_length=120)
    descricao = models.TextField(_("Descrição"), blank=True)
    data_limite = models.DateField(_("Data-limite para doações"))
    # criado_por = models.ForeignKey(
    # settings.AUTH_USER_MODEL,
    # on_delete=models.SET_NULL,
    # null=True,
    # blank=True,
    # verbose_name=_("Criado por"),
    # help_text=_("Utilizador que registou o projecto"),
    # )

    class Estado(models.TextChoices):
        ACTIVO = "activo", _("Activo")
        CONCLUIDO = "concluido", _("Concluído")

    estado = models.CharField(
        max_length=10,
        choices=Estado.choices,
        default=Estado.ACTIVO,
    )

    class Meta:
        verbose_name = _("Projecto de Beneficência")
        verbose_name_plural = _("Projectos de Beneficência")
        db_table = "projetos_beneficencia"

    def __str__(self):
        return f"{self.nome} – {self.organizacao.nome}"
