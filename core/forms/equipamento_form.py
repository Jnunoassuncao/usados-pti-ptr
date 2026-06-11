from typing import ClassVar

from django import forms

from core.models.equipamento_model import EquipamentoModel

OPCOES_ESTADO = EquipamentoModel.EstadoConservacaoChoices.choices
OPCOES_ESTADO_STR = ", ".join([f"'{label}'" for _, label in OPCOES_ESTADO])
MSG_ESTADO_INVALIDO = (
    "Selecione uma opção válida. O valor não se encontra nas opções disponíveis. "
    f"As opções válidas são: {OPCOES_ESTADO_STR}."
)


class EquipamentoForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de equipamentos.

    Prepara a instância do modelo para ser guardada pelo serviço.
    """

    estado_conservacao = forms.ChoiceField(
        choices=OPCOES_ESTADO,
        error_messages={"invalid_choice": MSG_ESTADO_INVALIDO},
    )

    class Meta:
        """Metadados para EquipamentoForm.

        Define o modelo `EquipamentoModel` e os campos do modelo a incluir.
        """

        model = EquipamentoModel
        fields: ClassVar = [
            "numero_exemplar",
            "estado_conservacao",
            "preco_final",
            "ficha_equipamento",
            "loja",
        ]
