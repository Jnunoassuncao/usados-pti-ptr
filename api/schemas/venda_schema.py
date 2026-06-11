from datetime import datetime
from decimal import Decimal

from ninja import Schema

from api.schemas.cliente_schema import ClienteIn, ClienteOut
from api.schemas.empregado_schema import EmpregadoOut
from api.schemas.ficha_equipamento_schema import FichaEquipamentoOut


class VendaIn(Schema):
    """Esquema para criar uma proposta de venda.

    - Se 'ficha_equipamento_id' for fornecido, os campos manuais e a imagem são ignorados.
    - Se não for fornecido, os campos manuais e o upload da imagem são obrigatórios.
    """

    ficha_equipamento_id: int | None = None

    # Campos manuais (obrigatórios se ficha não for usada)
    marca: str | None = None
    modelo: str | None = None
    tipo: str | None = None
    ano_lancamento: int | None = None

    estado_conservacao: str  # novo, usado, danificado
    preco_pretendido: Decimal
    origem_manual: bool = True  # True se for inserido manualmente

    imagem_upload: str | None = (
        None  # Caminho ou nome do ficheiro de imagem (obrigatório se manual)
    )
    submetido_por: ClienteIn


class VendaOut(Schema):
    """Saída detalhada da proposta de venda."""

    id: int
    ficha_equipamento: FichaEquipamentoOut | None = None

    marca: str | None = None
    modelo: str | None = None
    tipo: str | None = None
    ano_lancamento: int | None = None

    estado_conservacao: str
    preco_pretendido: Decimal
    imagem_upload: str | None = None  # Apenas se origem_manual = True

    origem_manual: bool
    data_submissao: datetime
    estado_venda: str  # pendente, aprovada, rejeitada

    data_avaliacao: datetime | None = None
    avaliado_por: EmpregadoOut | None = None
    submetido_por: ClienteOut


class VendaInPatch(Schema):
    """Atualização parcial (PATCH) de uma proposta.

    Útil para definir avaliador, estado ou data.
    """

    estado_venda: str | None = None
    data_avaliacao: datetime | None = None
    avaliado_por_id: int | None = None
