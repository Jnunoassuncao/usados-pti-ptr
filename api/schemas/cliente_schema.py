from ninja import Schema

from api.schemas.endereco_schema import EnderecoIn, EnderecoInPatch, EnderecoOut


class ClienteOut(Schema):
    """Esquema para representar um cliente.

    Este esquema serializa todos os dados de um cliente, incluindo os
    endereços de envio e faturação, para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos do cliente.
    """

    id: int = 1
    auth0_id: str = "1"
    email: str = "teste@teste.com"
    nif: str = "280342357"
    nome_completo: str = "Teste"
    nickname: str = "Teste"
    contacto: str = "911111111"
    endereco_envio: EnderecoOut | None = None
    endereco_faturacao: EnderecoOut | None = None


class ClienteIn(Schema):
    """Esquema para criar um novo cliente.

    Define os campos necessários para criar um cliente no sistema,
    incluindo a possibilidade de adicionar endereços de envio e faturação
    no momento da criação.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str = "1"
    email: str = "teste@teste.com"
    nif: str = "280342357"
    nome_completo: str = "Teste"
    nickname: str = "Teste"
    contacto: str = "911111111"
    endereco_envio: EnderecoIn | None = None
    endereco_faturacao: EnderecoIn | None = None


class ClienteInPatch(Schema):
    """Esquema para atualização parcial de um cliente.

    Permite modificar um ou mais atributos de um cliente existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str | None = None
    email: str | None = None
    nif: str | None = None
    nome_completo: str | None = None
    nickname: str | None = None
    contacto: str | None = None
    endereco_envio: EnderecoInPatch | None = None
    endereco_faturacao: EnderecoInPatch | None = None
