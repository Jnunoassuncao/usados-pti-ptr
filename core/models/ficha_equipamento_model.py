from django.db import models
from django.utils.translation import gettext_lazy as _


class FichaEquipamentoModel(models.Model):
    """Modelo que representa uma ficha de Equipamento no sistema."""

    id: int
    codigo_barras = models.CharField(
        _("Código de Barras"),
        max_length=13,
        unique=True,
        help_text=_("EAN-13: 13 dígitos numéricos únicos"),
    )
    marca = models.CharField(_("Marca"), max_length=100)
    modelo = models.CharField(_("Modelo"), max_length=100)
    tipo = models.CharField(_("Tipo de Equipamento"), max_length=50)
    preco_base = models.DecimalField(
        _("Preço de Referência"),
        max_digits=8,
        decimal_places=2,
        help_text=_("Preço de mercado do equipamento novo"),
    )
    equipamento_imagem = models.ImageField(upload_to="equipamentos/")

    ano_lancamento = models.IntegerField(
        _("Ano de Lançamento"), help_text=_("Ano em que o equipamento foi lançado")
    )

    class Meta:
        """Opções de metadados para o modelo FichaEquipamento."""

        verbose_name = _("Ficha de Equipamento")
        verbose_name_plural = _("Fichas de Equipamento")
        db_table = "ficha_equipamento"

    def __str__(self) -> str:
        """Devolve uma representação em string da FichaEquipamento.

        Returns:
            str: Representação da FichaEquipamento
        """
        base_str = super().__str__()
        ficha_attrs = [
            f"ID: {self.id}",
            f"Código de Barras: {self.codigo_barras}",
            f"Marca: {self.marca}",
            f"Modelo: {self.modelo}",
            f"Tipo: {self.tipo}",
            f"Preço Base: {self.preco_base}€",
            f"Ano de Lançamento: {self.ano_lancamento}",
        ]
        return f"{base_str} | {' | '.join(ficha_attrs)}"
