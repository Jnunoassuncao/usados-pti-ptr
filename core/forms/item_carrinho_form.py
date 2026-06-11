from typing import ClassVar

from django import forms

from core.models.item_carrinho_model import ItemCarrinhoModel


class ItemCarrinhoForm(forms.ModelForm):
    """Formulário para validar e guardar dados de Item do Carrinho."""

    class Meta:
        """Metadados para ItemCarrinhoForm.

        Define o modelo `ItemCarrinhoModel` e os campos do modelo a incluir.
        """

        model = ItemCarrinhoModel
        fields: ClassVar = [
            "quantidade",
            "equipamento",
        ]
