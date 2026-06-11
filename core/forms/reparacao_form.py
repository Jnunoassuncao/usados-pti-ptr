from typing import ClassVar

from django import forms

from core.models.reparacao_model import ReparacaoModel


class ReparacaoForm(forms.ModelForm):
    """Formulário para criar ou atualizar uma reparação."""

    class Meta:
        """Metadados para ReparacaoForm.

        Define o modelo `ReparacaoModel` e os campos do modelo a incluir.
        """

        model = ReparacaoModel
        fields: ClassVar[list[str]] = [
            "cliente",
            "marca",
            "modelo",
            "tipo",
            "descricao_problema",
            "data_criacao",
            # "empregado_entrega",
            "diagnostico",
            "pecas_substituir",
            "custo_reparacao",
        ]
        widgets: ClassVar[dict[str, forms.Widget]] = {
            "descricao_problema": forms.Textarea(attrs={"rows": 3}),
            "diagnostico": forms.Textarea(attrs={"rows": 3}),
            "pecas_substituir": forms.Textarea(attrs={"rows": 2}),
        }
        readonly_fields: ClassVar[list[str]] = ["numero_pedido"]
