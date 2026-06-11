from typing import ClassVar

from django import forms

from core.models.transacao_model import TransacaoModel


class TransacaoForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de transações.

    Prepara a instância do modelo para ser guardada pelo serviço.
    """

    class Meta:
        """Metadados para TransacaoModel.

        Define o modelo `TransacaoModel` e os campos do modelo a incluir.
        """

        model = TransacaoModel
        fields: ClassVar = [
            "utilizador",
            "equipamentos",
            "detalhes_equipamentos",
            "preco_total",
        ]
