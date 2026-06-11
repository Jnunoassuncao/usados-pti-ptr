from decimal import Decimal

from ninja import Schema

from api.schemas.cliente_schema import ClienteIn, ClienteOut
from api.schemas.empregado_schema import EmpregadoOut
from api.schemas.loja_schema import LojaOut


class ReparacaoOut(Schema):
    """Esquema para representar uma reparação.

    Este esquema serializa todos os dados de uma reparação para uso em respostas da API.

    Args:
        Schema: Classe base para esquemas.

    Returns:
        Um objeto serializado contendo os dados completos da reparação.
    """

    id: int = 1
    cliente: ClienteOut
    marca: str = "Marca Exemplo"
    modelo: str = "Modelo Exemplo"
    tipo: str = "Tipo Exemplo"
    descricao_problema: str = "Descrição do problema"
    diagnostico: str | None = None
    pecas_substituir: list[str] | None = None
    custo_reparacao: Decimal | None = None
    empregado: EmpregadoOut | None = None
    loja: LojaOut | None = None


class ReparacaoIn(Schema):
    """Esquema para criar uma nova reparação.

    Define os campos necessários para criar uma reparação no sistema.

    Args:
        Schema: Classe base para esquemas.
    """

    cliente: ClienteIn
    marca: str = "Marca Exemplo"
    modelo: str = "Modelo Exemplo"
    tipo: str = "Tipo Exemplo"
    descricao_problema: str = "Descrição do problema"
    # data_entrega: date
    # empregado_entrega: EmpregadoIn


class ReparacaoInPatch(Schema):
    """Esquema para atualização parcial de uma reparação.

    Permite modificar um ou mais atributos de uma reparação existente,
    tornando todos os campos opcionais para suportar atualizações parciais.

    Args:
        Schema: Classe base para esquemas.
    """

    diagnostico: str | None = None
    pecas_substituir: list[str] | None = None
    custo_reparacao: Decimal | None = None
    empregado: EmpregadoOut | None = None
    loja: LojaOut | None = None
