from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.item_carrinho_schema import (
    ItemCarrinhoIn,
    ItemCarrinhoInPatch,
    ItemCarrinhoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.item_carrinho_service import (
    _obter_item_por_id,
    service_atualizar_item,
    service_criar_substituir_item,
    service_eliminar_item,
    service_obter_todos_itens,
)

router = Router()


@router.get("", response={200: list[ItemCarrinhoOut], 500: ErroRespostaSchema})
def obter_todos_itens(request: HttpRequest):
    """Devolve a lista de todas as fichas de equipamento."""
    return 200, service_obter_todos_itens()


@router.get(
    "{item_id}",
    response={200: ItemCarrinhoOut, 404: ErroRespostaSchema},
)
def obter_item_por_id(request: HttpRequest, item_id: int):
    """Devolve a ficha de equipamento com o ID especificado."""
    return 200, _obter_item_por_id(item_id)


@router.post(
    "",
    response={
        201: ItemCarrinhoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_item(request: HttpRequest, payload: ItemCarrinhoIn):
    """Cria uma nova ficha de equipamento."""
    item = service_criar_substituir_item(payload.model_dump(), None)
    return 201, item


@router.put(
    "{item_id}",
    response={
        200: ItemCarrinhoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_item(
    request: HttpRequest,
    item_id: int,
    payload: ItemCarrinhoIn,
):
    """Substitui completamente uma ficha de equipamento existente."""
    item_existente = _obter_item_por_id(item_id)
    item = service_criar_substituir_item(payload.model_dump(), item_existente)
    return 200, item


@router.patch(
    "{item_id}",
    response={
        200: ItemCarrinhoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_item(
    request: HttpRequest,
    item_id: int,
    payload: ItemCarrinhoInPatch,
):
    """Atualiza parcialmente uma ficha de equipamento."""
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_item(item_id, dados_atualizacao)


@router.delete(
    "{item_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_item(request: HttpRequest, item_id: int):
    """Elimina a ficha de equipamento com o ID especificado."""
    service_eliminar_item(item_id)
    return 200, {"mensagem": "Ficha de equipamento eliminada com sucesso"}
