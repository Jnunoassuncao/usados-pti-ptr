from typing import ClassVar

from django import forms
from django.db import transaction

from core.forms.fields import ContactoFormField, NIFFormField
from core.models.cliente_model import ClienteModel


class ClienteForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de clientes.

    Utiliza campos customizados para NIF e contacto.
    Lida com a validação de unicidade para campos como email.
    Prepara a instância do modelo para ser guardada pelo serviço.
    """

    class Meta:
        """Metadados para ClienteForm.

        Define o modelo `ClienteModel` e os campos do modelo a incluir.
        Especifica o uso de `field_classes` para mapear campos do modelo
        para os nossos campos de formulário customizados.
        """

        model = ClienteModel
        fields: ClassVar[list[str]] = [
            "auth0_id",
            "email",
            "nif",
            "nome_completo",
            "nickname",
            "contacto",
        ]
        field_classes: ClassVar = {
            "contacto": ContactoFormField,
            "nif": NIFFormField,
        }

    @transaction.atomic
    def save(self, *, commit=True):
        """Guarda ou prepara a instância do cliente com dados validados.

        Este método aplica os dados validados (`cleaned_data`) do formulário
        à instância do modelo `ClienteModel`. A chamada a `super().save(commit=False)`
        realiza a maior parte desta tarefa para os campos definidos em `Meta.fields`.

        Args:
            commit (bool, optional): Se `True`, guarda a instância na base de dados. Se `False`,
                apenas prepara a instância em memória sem a guardar. Por defeito é True.

        Returns:
            ClienteModel: A instância `ClienteModel` preparada ou guardada.
        """
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance
