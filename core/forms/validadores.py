import datetime
from json import JSONDecodeError

import phonenumbers
import requests
from dateutil.relativedelta import relativedelta
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from localflavor.pt.forms import PTCitizenCardNumberField
from phonenumbers import NumberParseException


def validar_nif(valor: str):
    """Valida um Número de Identificação Fiscal (NIF) Português.

    Verifica se o valor contém exatamente 9 dígitos e se o dígito de
    controlo está correto de acordo com o algoritmo padrão.

    Args:
        valor (str): O valor a ser validado como NIF.

    Raises:
        ValidationError: Se o formato for inválido (não são 9 dígitos) ou
                         se o dígito de controlo estiver incorreto.
    """
    # Constantes
    comprimento_nif = 9
    limite_resto = 2

    nif = valor.strip()
    if not nif.isdigit() or len(nif) != comprimento_nif:
        raise ValidationError(
            _("O NIF deve conter exatamente 9 dígitos."), code="formato_nif_invalido"
        )

    digitos = [int(d) for d in nif]

    # Calcula a soma ponderada dos primeiros 8 dígitos
    soma_ponderada = sum(digito * (9 - i) for i, digito in enumerate(digitos[:-1]))

    # Calcula e verificar o dígito de controlo
    resto = soma_ponderada % 11
    digito_controlo_calculado = 0 if resto < limite_resto else 11 - resto

    if digito_controlo_calculado != digitos[-1]:
        raise ValidationError(
            _("NIF inválido: dígito de controlo incorreto."), code="nif_invalido"
        )


def validar_cartao_cidadao(valor: str):
    """Valida um número de Cartão de Cidadão Português.

    Delega a validação para a lógica interna do `PTCitizenCardNumberField`
    do `django-localflavor`, que verifica o formato e o dígito de controlo.
    Personaliza a mensagem de erro em caso de falha.

    Args:
        valor (str): O valor a ser validado como número de Cartão de Cidadão.

    Raises:
        ValidationError: Se o número do Cartão de Cidadão for inválido.
    """
    campo_validador = PTCitizenCardNumberField(required=False)
    try:
        campo_validador.clean(valor)
    except ValidationError as e:
        msg = (
            "Os números do Cartão de Cidadão têm o formato XXXXXXXXXXXYYYX "
            "ou XXXXXXXX-XYYYX (em que X é um algarismo e Y é um carácter alfanumérico)."
        )
        raise ValidationError(msg, code=e.code or "cc_invalido") from e


def validar_contacto(valor: str):
    """Valida um contacto Português.

    Verifica se o contacto pode ser analisado, se pertence ao indicativo
    português (+351) e se é considerado um contacto válido pela biblioteca
    `phonenumbers`.

    Args:
        valor (str): O valor a ser validado como contacto.

    Raises:
        ValidationError: Se o formato for inválido, se o indicativo não for
                         português ou se o contacto não for válido para Portugal.
    """
    indicativo_portugal = 351
    if not valor:
        raise ValidationError(_("O contacto é obrigatório."), code="obrigatorio")

    try:
        contacto_obj = phonenumbers.parse(valor, region="PT")

        if contacto_obj.country_code != indicativo_portugal:
            raise ValidationError(
                _("O contacto deve ser um número português (+351 ou local)."),
                code="indicativo_invalido",
            )

        if not phonenumbers.is_valid_number(contacto_obj):
            raise ValidationError(
                _("O contacto introduzido não é um número português válido."),
                code="contacto_portugues_invalido",
            )
    except NumberParseException as e:
        msg = _("Formato do contacto inválido.")
        raise ValidationError(msg, code="formato_contacto_invalido") from e


def validar_coordenadas(latitude, longitude):
    """Valida as coordenadas.

    Verifica, utilizando o serviço Nominatim, se as coordenadas geográficas estão em Portugal.

    Args:
        latitude (Decimal): A coordenada de latitude do ponto a verificar.
        longitude (Decimal): A coordenada de longitude do ponto a verificar.

    Raises:
        ValidationError: Se a latitude ou longitude for `None`, se ocorrer um timeout
                         ao contactar o serviço Nominatim, se ocorrer um erro de rede
                         ao contactar o serviço Nominatim, se a resposta do Nominatim
                         for inválida, se a resposta do Nominatim não incluir um código
                         de país ou se o código for diferente de 'pt'
    """
    if latitude is None or longitude is None:
        raise ValidationError(_("As coordenadas são obrigatórias."), code="obrigatorio")

    nominatim_user_agent = "Usados/1.0 (https://github.com/justbispo/usados)"
    nominatim_url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        "format": "json",
        "lat": str(latitude),
        "lon": str(longitude),
        "zoom": 3,
        "addressdetails": 1,
    }
    headers = {"User-Agent": nominatim_user_agent}

    try:
        response = requests.get(
            nominatim_url, params=params, headers=headers, timeout=10
        )
        response.raise_for_status()
        dados = response.json()

        if "address" not in dados or "country_code" not in dados["address"]:
            raise ValidationError(
                _("Não foi possível determinar o país para as coordenadas indicadas."),
                code="pais_desconhecido",
            )
        codigo_pais_devolvido = dados["address"]["country_code"]
        if codigo_pais_devolvido.lower() != "pt":
            raise ValidationError(
                _(
                    "As coordenadas parecem estar fora de Portugal (detetado: %(pais)s)."
                ),
                code="outside_portugal",
                params={"pais": codigo_pais_devolvido.upper()},
            )

    except requests.exceptions.Timeout as e:
        raise ValidationError(
            _(
                "Não foi possível verificar as coordenadas: O serviço de localização expirou."
            ),
            code="nominatim_timeout",
        ) from e
    except requests.exceptions.RequestException as e:
        raise ValidationError(
            _(
                "Não foi possível verificar as coordenadas devido a um problema de rede "
                "com o serviço de localização."
            ),
            code="nominatim_erro_rede",
        ) from e
    except (KeyError, JSONDecodeError) as e:
        raise ValidationError(
            _(
                "Não foi possível verificar as coordenadas devido a uma resposta "
                "inesperada do serviço de localização."
            ),
            code="nominatim_erro_resposta",
        ) from e
    else:
        return


def validar_data_nascimento(data_nascimento: datetime.date):
    """Valida a data de nascimento de um empregado.

    Verifica se a data de nascimento é válida e se o empregado tem pelo menos 16 anos.

    Args:
        data_nascimento (datetime.date): A data de nascimento do empregado.

    Raises:
        ValidationError: Se a data de nascimento for inválida, se não for fornecida
                         ou se o empregado não tiver pelo menos 16 anos.
    """
    if not data_nascimento:
        raise ValidationError(
            _("A data de nascimento é obrigatória."), code="obrigatorio"
        )

    hoje = datetime.datetime.now(tz=datetime.UTC).date()
    idade = relativedelta(hoje, data_nascimento).years

    min_idade_empregado = 16
    if idade < min_idade_empregado:
        raise ValidationError(
            _("O empregado deve ter mais de 16 anos."), code="idade_invalida"
        )
