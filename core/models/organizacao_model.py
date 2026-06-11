from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models.endereco_model import EnderecoModel


class OrganizacaoModel(models.Model):
    """Entidade sem fins lucrativos que recebe doações."""

    nipc = models.CharField(_("NIPC"), max_length=9, unique=True)
    nome = models.CharField(_("Nome"), max_length=255)
    contacto = models.CharField(_("Contacto telefónico"), max_length=9, unique=True)
    email = models.EmailField(_("Email"), unique=True)
    endereco = models.ForeignKey(
        EnderecoModel,
        on_delete=models.CASCADE,
        verbose_name=_("Morada"),
        null=True,
        blank=True,
        related_name="organizacoes",
    )
    latitude = models.DecimalField(_("Latitude"), max_digits=9, decimal_places=6)
    longitude = models.DecimalField(_("Longitude"), max_digits=9, decimal_places=6)

    # --- extras visíveis no front-end ---
    logo = models.ImageField(_("Logótipo"), upload_to="ongs/", null=True, blank=True)
    area_atuacao = models.CharField(_("Área de actuação"), max_length=80)
    descricao = models.TextField(_("Descrição"), blank=True)

    class Meta:
        verbose_name = _("Organização")
        verbose_name_plural = _("Organizações")
        db_table = "organizacoes"

    def __str__(self):
        return f"{self.nome} ({self.nipc})"
