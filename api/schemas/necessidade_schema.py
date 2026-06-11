from ninja import Schema
from api.schemas.ficha_equipamento_schema import FichaEquipamentoOut


class NecessidadeOut(Schema):
    id: int
    ficha_equipamento: FichaEquipamentoOut | None
    tipo_texto: str | None
    quantidade: int  # ← continua sem projecto


class NecessidadeIn(Schema):
    projeto_id: int  # FK obrigatória para criar
    ficha_equipamento: int | None = None
    tipo_texto: str | None = None
    quantidade: int = 1


class NecessidadeInPatch(Schema):
    ficha_equipamento: int | None = None
    tipo_texto: str | None = None
    quantidade: int | None = None
