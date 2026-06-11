from typing import ClassVar

from django import forms
from django.db import transaction

from core.models.admin_model import AdminModel


class AdminForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de administradores."""

    class Meta:
        """Metadados para AdminForm.

        Define o modelo `AdminModel` e os campos do modelo a incluir.
        """

        model = AdminModel
        fields: ClassVar[list[str]] = [
            "auth0_id",
        ]
        error_messages: ClassVar[dict[str, dict[str, str]]] = {
            "auth0_id": {
                "unique": (
                    "Já existe um administrador com este ID do Auth0. "
                    "É possível que já tenha iniciado sessão ou esteja registado."
                ),
            },
        }

    @transaction.atomic
    def save(self, *, commit=True):
        """Guarda ou prepara a instância do administrador com dados validados.

        Este método aplica os dados validados (`cleaned_data`) do formulário
        à instância do modelo `AdminModel`. A chamada a `super().save(commit=False)`
        realiza a maior parte desta tarefa para os campos definidos em `Meta.fields`.

        Args:
            commit (bool, optional): Se `True`, guarda a instância na base de dados. Se `False`,
                apenas prepara a instância em memória sem a guardar. Por defeito é True.

        Returns:
            AdminModel: A instância `AdminModel` preparada ou guardada.
        """
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance
