from ninja import Schema


class EnderecoOut(Schema):
    """Esquema para representar um endereço.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados do endereço.
    """

    id: int = 1
    rua: str = "Rua Teste"
    numero: str = "1"
    codigo_postal: str = "1400-038"
    cidade: str = "teste"
    distrito: str = "Lisboa"


class EnderecoIn(Schema):
    """Esquema para criação de um novo endereço.

    Este esquema define os campos necessários para criar um novo
    endereço no sistema, sem incluir o id que será gerado
    automaticamente.

    Args:
        Schema: Classe base para esquemas.
    """

    rua: str = "Rua Teste"
    numero: str = "1"
    codigo_postal: str = "1400-038"
    cidade: str = "teste"
    distrito: str = "Lisboa"


class EnderecoInPatch(Schema):
    """Esquema para atualização parcial de um endereço.

    Permite modificar um ou mais atributos de um endereço existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    rua: str | None = None
    numero: str | None = None
    codigo_postal: str | None = None
    cidade: str | None = None
    distrito: str | None = None
