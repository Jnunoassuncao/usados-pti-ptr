from datetime import date

from ninja import Schema

from api.schemas.endereco_schema import EnderecoIn, EnderecoInPatch, EnderecoOut


class EmpregadoOut(Schema):
    """Esquema para representar um empregado.

    Este esquema serializa todos os dados de um empregado, incluindo o
    endereços residência, para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos do empregado.
    """

    id: int = 1
    auth0_id: str = "1"
    email: str = "teste@teste.com"
    cartao_cidadao: str = "320548066ZV4"
    nif: str = "280342357"
    nome_completo: str = "Teste"
    genero: str = "Homem"
    contacto: str = "911111111"
    data_nascimento: date
    endereco: EnderecoOut
    numero_interno: int = 1


class EmpregadoIn(Schema):
    """Esquema para criar um novo empregado.

    Define os campos necessários para criar um empregado no sistema,
    incluindo a possibilidade de adicionar o endereço de residência
    no momento da criação.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str = "1"
    email: str = "teste@teste.com"
    cartao_cidadao: str = "320548066ZV4"
    nif: str = "280342357"
    nome_completo: str = "Teste"
    genero: str = "Homem"
    contacto: str = "911111111"
    data_nascimento: date
    endereco: EnderecoIn
    numero_interno: int = 1


class EmpregadoInPatch(Schema):
    """Esquema para atualização parcial de um empregado.

    Permite modificar um ou mais atributos de um empregado existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str | None = None
    email: str | None = None
    cartao_cidadao: str | None = None
    nif: str | None = None
    nome_completo: str | None = None
    genero: str | None = None
    contacto: str | None = None
    data_nascimento: date | None = None
    endereco: EnderecoInPatch | None = None
    numero_interno: int | None = None
