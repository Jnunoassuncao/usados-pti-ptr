from typing import ClassVar

from django import forms

from core.models.ficha_equipamento_model import FichaEquipamentoModel


class FichaEquipamentoForm(forms.ModelForm):
    """Formulário para validar e guardar dados de Ficha de Equipamento."""

    class Meta:
        """Metadados para o formulário de Ficha de Equipamento."""

        model = FichaEquipamentoModel
        fields: ClassVar = [
            "marca",
            "modelo",
            "tipo",
            "codigo_barras",
            "preco_base",
            "equipamento_imagem",
            "ano_lancamento",
        ]

    def clean_codigo_barras(self):
        """Valida se o código de barras tem exatamente 13 dígitos (EAN-13)."""
        codigo = self.cleaned_data["codigo_barras"]
        codigo_barras_len = 13
        if not codigo.isdigit() or len(codigo) != codigo_barras_len:
            msg = "O código de barras deve conter exatamente 13 dígitos numéricos."
            raise forms.ValidationError(msg)
        return codigo
