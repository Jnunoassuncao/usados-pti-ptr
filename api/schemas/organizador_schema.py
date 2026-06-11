from ninja import Schema

from api.schemas.endereco_schema import EnderecoIn, EnderecoInPatch, EnderecoOut


class OrganizadorOut(Schema):
    """Esquema para representar um organizador.

    Este esquema serializa todos os dados de um organizador para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos do organizador.
    """

    id: int = 1
    auth0_id: str = "1"
    email: str = "teste@teste.com"
    nome: str = "Teste"
    contacto: str = "911111111"
    sede: EnderecoOut


class OrganizadorIn(Schema):
    """Esquema para criar um novo organizador.

    Define os campos necessários para criar um organizador no sistema,
    incluindo a possibilidade de adicionar a sede
    no momento da criação.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str = "1"
    email: str = "teste@teste.com"
    nome: str = "Teste"
    contacto: str = "911111111"
    sede: EnderecoIn


class OrganizadorInPatch(Schema):
    """Esquema para atualização parcial de um organizador.

    Permite modificar um ou mais atributos de um organizador existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str | None = None
    email: str | None = None
    nome: str | None = None
    contacto: str | None = None
    sede: EnderecoInPatch | None = None
