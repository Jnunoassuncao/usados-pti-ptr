from typing import ClassVar

from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction

from core.forms.fields import ContactoFormField
from core.forms.validadores import validar_coordenadas
from core.models.loja_model import LojaModel


class LojaForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de lojas.

    Utiliza campos customizados para contacto.
    Lida com a validação de unicidade para campos como email.
    Prepara a instância do modelo para ser guardada pelo serviço.
    """

    class Meta:
        """Metadados para LojaForm.

        Define o modelo `LojaModel` e os campos do modelo a incluir.
        Especifica o uso de `field_classes` para mapear campos do modelo
        para os nossos campos de formulário customizados.
        """

        model = LojaModel
        fields: ClassVar[list[str]] = [
            "nipc",
            "nome",
            "contacto",
            "email",
            "latitude",
            "longitude",
        ]
        field_classes: ClassVar = {
            "contacto": ContactoFormField,
        }

    def clean(self):
        """Valida as coordenadas geográficas, verificando se estão localizadas em Portugal.

        Returns:
            dict[str, Any]: O dicionário `cleaned_data` contendo todos os dados
                validados do formulário, potencialmente com erros adicionados
                aos campos de coordenadas se a validação geográfica falhar.
        """
        cleaned_data = super().clean()
        latitude = cleaned_data.get("latitude")
        longitude = cleaned_data.get("longitude")

        if latitude is not None and longitude is not None:
            try:
                validar_coordenadas(latitude, longitude)
            except ValidationError as e:
                self.add_error("latitude", e)
                self.add_error("longitude", e)

        return cleaned_data

    @transaction.atomic
    def save(self, *, commit=True):
        """Guarda ou prepara a instância da loja com dados validados.

        Este método aplica os dados validados (`cleaned_data`) do formulário
        à instância do modelo `LojaModel`. A chamada a `super().save(commit=False)`
        realiza a maior parte desta tarefa para os campos definidos em `Meta.fields`.

        Args:
            commit (bool, optional): Se `True`, guarda a instância na base de dados. Se `False`,
                apenas prepara a instância em memória sem a guardar. Por defeito é True.

        Returns:
            LojaModel: A instância `LojaModel` preparada ou guardada.
        """
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance
