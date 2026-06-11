from ninja import Schema

from api.schemas.endereco_schema import (
    EnderecoIn,
    EnderecoInPatch,
    EnderecoOut,
)


class DoadorOut(Schema):
    """Esquema para representar um doador.

    Este esquema serializa todos os dados de um doador para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos do doador.
    """

    id: int = 1
    auth0_id: str = "1"
    email: str = "teste@teste.com"
    nome_completo: str = "Teste Teste"
    nickname: str = "Teste"
    contacto: str = "911111111"
    endereco: EnderecoOut


class DoadorIn(Schema):
    """Esquema para criar um novo doador.

    Define os campos necessários para criar um doador no sistema,
    incluindo a possibilidade de adicionar o endereço de residência
    no momento da criação.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str = "1"
    email: str = "teste@teste.com"
    nome_completo: str = "Teste Teste"
    nickname: str = "Teste"
    contacto: str = "911111111"
    endereco: EnderecoIn


class DoadorInPatch(Schema):
    """Esquema para atualização parcial de um doador.

    Permite modificar um ou mais atributos de um doador existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str | None = None
    email: str | None = None
    nome_completo: str | None = None
    nickname: str | None = None
    contacto: str | None = None
    endereco: EnderecoInPatch | None = None
