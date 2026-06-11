from typing import ClassVar

from django import forms
from django.db import transaction

from core.forms.fields import (
    CartaoCidadaoFormField,
    ContactoFormField,
    DataNascimentoFormField,
    NIFFormField,
)
from core.models.empregado_model import EmpregadoModel

OPCOES_GENERO = EmpregadoModel.GeneroOpcoes.choices
OPCOES_GENERO_STR = ", ".join([f"'{label}'" for _, label in OPCOES_GENERO])
MSG_GENERO_INVALIDO = (
    "Selecione uma opção válida. O valor não se encontra nas opções disponíveis. "
    f"As opções válidas são: {OPCOES_GENERO_STR}."
)


class EmpregadoForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de Empregados.

    Utiliza campos customizados para NIF, Cartão de Cidadão e Contacto.
    Lida com a validação de unicidade para campos como email.
    Prepara a instância do modelo para ser guardada pelo serviço.
    """

    genero = forms.ChoiceField(
        choices=OPCOES_GENERO,
        error_messages={"invalid_choice": MSG_GENERO_INVALIDO},
    )

    class Meta:
        """Metadados para EmpregadoForm.

        Define o modelo `EmpregadoModel` e os campos do modelo a incluir.
        Especifica o uso de `field_classes` para mapear campos do modelo
        para os nossos campos de formulário customizados.
        """

        model = EmpregadoModel
        fields: ClassVar[list[str]] = [
            "auth0_id",
            "email",
            "cartao_cidadao",
            "nif",
            "nome_completo",
            "genero",
            "contacto",
            "data_nascimento",
            "numero_interno",
        ]
        field_classes: ClassVar = {
            "cartao_cidadao": CartaoCidadaoFormField,
            "contacto": ContactoFormField,
            "nif": NIFFormField,
            "data_nascimento": DataNascimentoFormField,
        }

    @transaction.atomic
    def save(self, *, commit=True):
        """Guarda ou prepara a instância do Empregado com dados validados.

        Este método aplica os dados validados (`cleaned_data`) do formulário
        à instância do modelo `EmpregadoModel`. A chamada a `super().save(commit=False)`
        realiza a maior parte desta tarefa para os campos definidos em `Meta.fields`.

        Args:
            commit (bool): Se `True`, guarda a instância na base de dados. Se `False`,
                apenas prepara a instância em memória sem a guardar. Por defeito é True.

        Returns:
            EmpregadoModel: A instância `EmpregadoModel` preparada ou guardada.
        """
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance
