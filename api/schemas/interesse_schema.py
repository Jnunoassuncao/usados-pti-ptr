from datetime import datetime
from decimal import Decimal

from ninja import Schema

from api.schemas.loja_schema import LojaOut


class InteresseIn(Schema):
    """Esquema para criar um interesse."""

    marca: str
    modelo: str
    preco_min: Decimal | None = None
    preco_max: Decimal | None = None
    ano_min: int | None = None
    ano_max: int | None = None
    loja: int | None = None


class InteresseOut(InteresseIn):
    """Esquema para representar um interesse na API."""

    id: int
    data_criacao: datetime
    loja: LojaOut | None = None
