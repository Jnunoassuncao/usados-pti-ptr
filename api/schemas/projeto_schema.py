from ninja import Schema
from datetime import date
from api.schemas.necessidade_schema import NecessidadeOut, NecessidadeIn
from api.schemas.organizacao_schema import OrganizacaoOut


class ProjetoOut(Schema):
    id: int
    organizacao: OrganizacaoOut
    nome: str
    descricao: str | None
    data_limite: date
    # criado_por_id: int | None
    estado: str
    necessidades: list[NecessidadeOut]  # aninhado


class ProjetoIn(Schema):
    organizacao_id: int
    nome: str
    descricao: str | None = None
    data_limite: date
    # estado default = activo → não expor
    necessidades: list[NecessidadeIn] = []  # criar logo em batch (opcional)


class ProjetoInPatch(Schema):
    organizacao_id: int | None = None
    nome: str | None = None
    descricao: str | None = None
    data_limite: date | None = None
    estado: str | None = None  # 'activo' ou 'concluido'
