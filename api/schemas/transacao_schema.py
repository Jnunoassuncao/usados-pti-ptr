import datetime
from decimal import Decimal
from typing import ClassVar

from ninja import Schema

from api.schemas.cliente_schema import ClienteOut
from api.schemas.equipamento_schema import EquipamentoOut


class TransacaoOut(Schema):
    """Esquema para representar uma transação.

    Este esquema serializa todos os dados de uma transação para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos da transação.
    """

    id: int = 1
    utilizador: ClienteOut
    data: datetime.datetime = datetime.datetime.now(tz=datetime.UTC)
    equipamentos: list[EquipamentoOut]
    preco_total: Decimal = Decimal("50.00")


class TransacaoIn(Schema):
    """Esquema para criar uma nova transação.

    Define os campos necessários para criar uma transação no sistema.

    Args:
        Schema: Classe base para esquemas.
    """

    cliente_id: int = 1
    equipamentos_ids: ClassVar[list[int]] = [1, 2, 3]


class TransacaoInPatch(Schema):
    """Esquema para atualização parcial de uma transação.

    Permite modificar um ou mais atributos de uma transação existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    cliente_id: int | None = None
    equipamentos_ids: list[int] | None = None
