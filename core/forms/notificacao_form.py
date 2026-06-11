from typing import ClassVar

from django import forms

from core.models.notificacao_model import NotificacaoModel


class NotificacaoForm(forms.ModelForm):
    """Formulário para validação e gestão de dados de Notificações."""

    class Meta:
        """Metadados para NotificacaoForm.

        Define o modelo `NotificacaoModel` e os campos do modelo a incluir.
        """

        model = NotificacaoModel
        fields: ClassVar[list[str]] = ["titulo", "mensagem", "tipo"]
