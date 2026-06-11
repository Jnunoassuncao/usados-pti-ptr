from ninja import Schema

from api.schemas.endereco_schema import EnderecoOut


class OrganizacaoOut(Schema):
    id: int
    nipc: str
    nome: str
    contacto: str
    email: str
    latitude: float
    longitude: float
    endereco: EnderecoOut | None = None
    area_atuacao: str
    descricao: str | None = None
    logo: str | None = None  # URL da imagem


class OrganizacaoIn(Schema):
    nipc: str
    nome: str
    contacto: str
    email: str
    latitude: float
    longitude: float
    endereco: int | None = None
    area_atuacao: str
    descricao: str | None = None
    logo: str | None = None


class OrganizacaoInPatch(Schema):
    nipc: str | None = None
    nome: str | None = None
    contacto: str | None = None
    email: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    endereco: int | None = None  # << também corrigido
    area_atuacao: str | None = None
    descricao: str | None = None
    logo: str | None = None
