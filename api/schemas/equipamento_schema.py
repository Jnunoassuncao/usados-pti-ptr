from datetime import date
from decimal import Decimal
from typing import Literal

from ninja import Schema

from api.schemas.ficha_equipamento_schema import FichaEquipamentoOut
from api.schemas.loja_schema import LojaOut


class EquipamentoOut(Schema):
    """Esquema para representar um equipamento na API."""

    id: int
    numero_exemplar: str
    data_disponibilizacao: date
    estado_conservacao: Literal["novo", "usado", "danificado"]
    preco_final: Decimal
    ficha_equipamento: FichaEquipamentoOut
    status: Literal["disponivel", "vendido", "carrinho"] = "disponivel"
    loja: LojaOut | None = None


class EquipamentoIn(Schema):
    """Esquema para criar um novo equipamento."""

    numero_exemplar: str
    estado_conservacao: Literal["novo", "usado", "danificado"]
    preco_final: Decimal
    ficha_equipamento_id: int
    status: Literal["disponivel", "vendido", "carrinho"] = "disponivel"
    loja: int


class EquipamentoInPatch(Schema):
    """Esquema para atualização parcial de equipamento."""

    numero_exemplar: str | None = None
    estado_conservacao: Literal["novo", "usado", "danificado"] | None = None
    preco_final: Decimal | None = None
    ficha_equipamento_id: int | None = None
    status: Literal["disponivel", "vendido", "carrinho"] | None = None
    loja: int | None = None
