from decimal import Decimal

from ninja import Schema


class FichaEquipamentoOut(Schema):
    """Esquema para representar uma ficha de equipamento.

    Serializa todos os dados de uma ficha de equipamento para respostas da API.
    """

    id: int = 1
    codigo_barras: str = "1111111111111"
    marca: str = "Apple"
    modelo: str = "Iphone 13"
    tipo: str = "Telemóvel"
    preco_base: Decimal = Decimal("500.0")
    equipamento_imagem: str
    ano_lancamento: int = 2025


class FichaEquipamentoIn(Schema):
    """Esquema para criar uma nova ficha de equipamento.

    Define os campos obrigatórios necessários para criação.
    """

    codigo_barras: str = "1111111111111"
    marca: str = "Apple"
    modelo: str = "Iphone 13"
    tipo: str = "Telemóvel"
    preco_base: Decimal = Decimal("500.0")
    equipamento_imagem: str
    ano_lancamento: int = 2025


class FichaEquipamentoInPatch(Schema):
    """Esquema para atualização parcial de uma ficha de equipamento.

    Torna todos os campos opcionais para suportar PATCH.
    """

    codigo_barras: str | None = None
    marca: str | None = None
    modelo: str | None = None
    tipo: str | None = None
    preco_base: Decimal | None = None
    equipamento_imagem: str | None = None
    ano_lancamento: int | None = None
