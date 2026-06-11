from ninja import Schema


class AdminOut(Schema):
    """Esquema para representar um administrador.

    Este esquema serializa os dados de um administrador para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos do administrador.
    """

    id: int = 1
    auth0_id: str = "1"


class AdminIn(Schema):
    """Esquema para criar um novo administrador.

    Define os campos necessários para criar um administrador no sistema.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str = "1"


class AdminInPatch(Schema):
    """Esquema para atualização parcial de um administrador.

    Permite modificar um ou mais atributos de um administrador existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    auth0_id: str | None = None
