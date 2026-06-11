from datetime import datetime

from ninja import Schema


class DoacaoIn(Schema):
    """Esquema para criar uma doação."""

    projeto_id: int
    ficha_equipamento: int | None = None
    tipo_texto: str | None = None
    quantidade: int


class DoacaoOut(Schema):
    """Esquema para representar uma doação."""

    id: int
    projeto_id: int
    ficha_equipamento: int | None
    tipo_texto: str | None
    quantidade: int
    data_doacao: datetime
