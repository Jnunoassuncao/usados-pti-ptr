from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.ficha_equipamento_schema import (
    FichaEquipamentoIn,
    FichaEquipamentoInPatch,
    FichaEquipamentoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.ficha_equipamento_service import (
    _obter_ficha_por_id,
    service_atualizar_ficha,
    service_criar_substituir_ficha,
    service_eliminar_ficha,
    service_obter_todas_fichas,
)

router = Router()


@router.get("", response={200: list[FichaEquipamentoOut], 500: ErroRespostaSchema})
def obter_todas_fichas(request: HttpRequest):
    """Devolve a lista de todas as fichas de equipamento."""
    return 200, service_obter_todas_fichas()


@router.get(
    "{ficha_id}",
    response={200: FichaEquipamentoOut, 404: ErroRespostaSchema},
)
def obter_ficha_por_id(request: HttpRequest, ficha_id: int):
    """Devolve a ficha de equipamento com o ID especificado."""
    return 200, _obter_ficha_por_id(ficha_id)


@router.post(
    "",
    response={
        201: FichaEquipamentoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_ficha(request: HttpRequest, payload: FichaEquipamentoIn):
    """Cria uma nova ficha de equipamento."""
    ficha = service_criar_substituir_ficha(payload.model_dump(), None)
    return 201, ficha


@router.put(
    "{ficha_id}",
    response={
        200: FichaEquipamentoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_ficha(
    request: HttpRequest,
    ficha_id: int,
    payload: FichaEquipamentoIn,
):
    """Substitui completamente uma ficha de equipamento existente."""
    ficha_existente = _obter_ficha_por_id(ficha_id)
    ficha = service_criar_substituir_ficha(payload.model_dump(), ficha_existente)
    return 200, ficha


@router.patch(
    "{ficha_id}",
    response={
        200: FichaEquipamentoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_ficha(
    request: HttpRequest,
    ficha_id: int,
    payload: FichaEquipamentoInPatch,
):
    """Atualiza parcialmente uma ficha de equipamento."""
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_ficha(ficha_id, dados_atualizacao)


@router.delete(
    "{ficha_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_ficha(request: HttpRequest, ficha_id: int):
    """Elimina a ficha de equipamento com o ID especificado."""
    service_eliminar_ficha(ficha_id)
    return 200, {"mensagem": "Ficha de equipamento eliminada com sucesso"}
