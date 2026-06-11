from datetime import datetime

from ninja import Schema

from api.schemas.cliente_schema import ClienteOut
from api.schemas.equipamento_schema import EquipamentoOut


class FavoritoOut(Schema):
    """Esquema para saída de dados de um favorito."""

    id: int
    cliente: ClienteOut
    equipamento: EquipamentoOut
    data_criacao: datetime


class FavoritoIn(Schema):
    """Esquema para criação de um favorito."""

    equipamento_id: int
