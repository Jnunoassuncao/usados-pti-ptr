from decimal import Decimal

from ninja import Schema

from api.schemas.endereco_schema import EnderecoIn, EnderecoInPatch, EnderecoOut


class LojaOut(Schema):
    """Esquema para representar uma loja.

    Este esquema serializa todos os dados de uma loja para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos da loja.
    """

    id: int = 1
    nipc: str = "111111111"
    nome: str = "Teste"
    contacto: str = "911111111"
    email: str = "teste@teste.com"
    endereco: EnderecoOut
    latitude: Decimal = Decimal("38.756037")
    longitude: Decimal = Decimal("-9.156938")


class LojaIn(Schema):
    """Esquema para criar uma nova loja.

    Define os campos necessários para criar uma loja no sistema,
    incluindo a possibilidade de adicionar o endereço da loja
    no momento da criação.

    Args:
        Schema: Classe base para esquemas.
    """

    nipc: str = "111111111"
    nome: str = "Teste"
    contacto: str = "911111111"
    email: str = "teste@teste.com"
    endereco: EnderecoIn
    latitude: Decimal = Decimal("38.756037")
    longitude: Decimal = Decimal("-9.156938")


class LojaInPatch(Schema):
    """Esquema para atualização parcial de uma loja.

    Permite modificar um ou mais atributos de uma loja existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    nipc: str | None = None
    nome: str | None = None
    contacto: str | None = None
    email: str | None = None
    endereco: EnderecoInPatch | None = None
    latitude: Decimal | None = None
    longitude: Decimal | None = None
