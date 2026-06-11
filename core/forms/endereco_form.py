from typing import ClassVar

from django import forms
from localflavor.pt.forms import REGION_CHOICES, PTRegionSelect

from core.forms.fields import CodigoPostalFormField
from core.models.endereco_model import EnderecoModel

OPCOES_DISTRITOS = [(name, name) for _, name in REGION_CHOICES]
OPCOES_DISTRITOS_STR = ", ".join([f"'{item[0]!s}'" for item in OPCOES_DISTRITOS])
MSG_DISTRITO_INVALIDO = (
    "Selecione uma opção válida. string não se encontra nas opções disponíveis. "
    f"As opções válidas são: {OPCOES_DISTRITOS_STR}."
)


class EnderecoForm(forms.ModelForm):
    """Formulário para validar e guardar dados de Endereço.

    Define e valida os campos específicos de um endereço Português, como
    rua, cidade, distrito (com opções PT) e código postal (formato PT).
    """

    distrito = forms.ChoiceField(
        choices=OPCOES_DISTRITOS,
        widget=PTRegionSelect,
        error_messages={
            "invalid_choice": MSG_DISTRITO_INVALIDO,
        },
    )

    class Meta:
        """Metadados para EnderecoForm.

        Define o modelo `EnderecoModel` e os campos a incluir.
        """

        model = EnderecoModel
        fields: ClassVar = [
            "rua",
            "numero",
            "codigo_postal",
            "cidade",
            "distrito",
        ]
        field_classes: ClassVar = {
            "codigo_postal": CodigoPostalFormField,
        }
