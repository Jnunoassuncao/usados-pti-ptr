from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.equipamento_schema import (
    EquipamentoIn,
    EquipamentoInPatch,
    EquipamentoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.equipamento_service import (
    _obter_equipamento_por_id,
    service_atualizar_equipamento,
    service_criar_substituir_equipamento,
    service_eliminar_equipamento,
    service_obter_todos_equipamentos,
)

router = Router()


@router.get("", response={200: list[EquipamentoOut], 500: ErroRespostaSchema})
def obter_todos_equipamentos(request: HttpRequest):
    """Devolve a lista de todos os equipamentos."""
    return 200, service_obter_todos_equipamentos()


@router.post(
    "",
    response={
        201: EquipamentoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_equipamento(request: HttpRequest, payload: EquipamentoIn):
    """Adiciona um novo equipamento."""
    equipamento = service_criar_substituir_equipamento(payload.model_dump(), None)
    return 201, equipamento


@router.get(
    "{equipamento_id}",
    response={200: EquipamentoOut, 404: ErroRespostaSchema},
)
def obter_equipamento_por_id(request: HttpRequest, equipamento_id: int):
    """Devolve o equipamento com o ID especificado."""
    return 200, _obter_equipamento_por_id(equipamento_id)


@router.patch(
    "{equipamento_id}",
    response={
        200: EquipamentoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_equipamento(
    request: HttpRequest,
    equipamento_id: int,
    payload: EquipamentoInPatch,
):
    """Atualiza parcialmente os dados de um equipamento."""
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_equipamento(equipamento_id, dados_atualizacao)


@router.delete(
    "{equipamento_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_equipamento(request: HttpRequest, equipamento_id: int):
    """Elimina o equipamento com o ID especificado."""
    service_eliminar_equipamento(equipamento_id)
    return 200, {"mensagem": "Equipamento eliminado com sucesso"}


@router.put(
    "{equipamento_id}",
    response={
        200: EquipamentoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_equipamento(
    request: HttpRequest,
    equipamento_id: int,
    payload: EquipamentoIn,
):
    """Substitui completamente os dados de um equipamento."""
    equipamento = _obter_equipamento_por_id(equipamento_id)
    return 200, service_criar_substituir_equipamento(payload.model_dump(), equipamento)
