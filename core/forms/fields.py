from django import forms
from django.utils.translation import gettext_lazy as _
from localflavor.pt.forms import PTZipCodeField

from core.forms.validadores import (
    validar_cartao_cidadao,
    validar_contacto,
    validar_data_nascimento,
    validar_nif,
)


class NIFFormField(forms.CharField):
    """Campo de formulário Django para validar NIFs Portugueses.

    Herda de `CharField`, define automaticamente `max_length` e `min_length`
    para 9 e adiciona o validador.
    """

    def __init__(self, *args, **kwargs) -> None:
        """Inicializa o campo, define comprimento e adiciona o validador."""
        kwargs.setdefault("required", True)
        super().__init__(*args, **kwargs)
        self.validators.append(validar_nif)


class CartaoCidadaoFormField(forms.CharField):
    """Campo de formulário para validar números de Cartão de Cidadão Português.

    Herda de `CharField` e adiciona o validador.
    """

    def __init__(self, *args, **kwargs) -> None:
        """Inicializa o campo, define comprimento e adiciona o validador."""
        kwargs.setdefault("required", True)
        super().__init__(*args, **kwargs)
        self.validators.append(validar_cartao_cidadao)


class ContactoFormField(forms.CharField):
    """Campo de formulário para validar contactos Portugueses.

    Herda de `CharField` e adiciona o validador.
    """

    def __init__(self, *args, **kwargs) -> None:
        """Inicializa o campo e adiciona o validador."""
        super().__init__(*args, **kwargs)
        kwargs.setdefault("required", True)
        self.validators.append(validar_contacto)


class CodigoPostalFormField(PTZipCodeField):
    """Campo de formulário para validar códigos postais Portugueses.

    Herda de `localflavor.pt.forms.PTZipCodeField` para reutilizar a sua
    validação de formato (NNNN-NNN) mas define mensagens de erro
    customizadas por defeito.
    """

    def __init__(self, *args, **kwargs) -> None:
        """Inicializa o campo e adiciona o validador.

        Define mensagens para 'required' e 'invalid' que serão usadas se
        não forem substituídas ao instanciar o campo.
        """
        mensagens_erro = {
            "required": _("Este campo é obrigatório."),
            "invalid": _("O código postal deve ser no formato NNNN-NNN."),
        }
        mensagens_erro_utilizador = kwargs.get("error_messages", {})
        mensagens_erro_combinadas = {**mensagens_erro, **mensagens_erro_utilizador}
        kwargs["error_messages"] = mensagens_erro_combinadas
        kwargs.setdefault("required", True)
        super().__init__(*args, **kwargs)


class DataNascimentoFormField(forms.DateField):
    """Campo de formulário para validar datas de nascimento.

    Herda de `forms.DateField` e define o formato de data e mensagens de erro
    customizadas.
    """

    def __init__(self, *args, **kwargs) -> None:
        """Inicializa o campo com formato e mensagens de erro customizadas."""
        super().__init__(*args, **kwargs)
        self.validators.append(validar_data_nascimento)
