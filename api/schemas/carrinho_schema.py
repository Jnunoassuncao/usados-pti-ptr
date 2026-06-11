from ninja import Schema

from api.schemas.item_carrinho_schema import (
    ItemCarrinhoIn,
    ItemCarrinhoInPatch,
    ItemCarrinhoOut,
)


class CarrinhoOut(Schema):
    """Esquema para representar um carrinho.

    Este esquema serializa todos os dados de um carrinho, incluindo os
    endereços de envio e faturação, para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos do carrinho.
    """

    id: int = 1
    utilizador_id: int = 1
    itens: list[ItemCarrinhoOut]
    preco_total: float = 500.0


class CarrinhoIn(Schema):
    """Esquema para criar um novo carrinho.

    Define os campos necessários para criar um carrinho no sistema,
    incluindo a possibilidade de adicionar endereços de envio e faturação
    no momento da criação.

    Args:
        Schema: Classe base para esquemas.
    """

    id: int = 1
    utilizador_id: int = 1
    itens: list[ItemCarrinhoIn]
    preco_total: float = 500.0


class CarrinhoInPatch(Schema):
    """Esquema para atualização parcial de um carrinho.

    Permite modificar um ou mais atributos de um carrinho existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    id: int | None = None
    utilizador_id: int | None = None
    itens: list[ItemCarrinhoInPatch] | None = None
    preco_total: float | None = None
