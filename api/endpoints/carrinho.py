from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.carrinho_schema import (
    CarrinhoIn,
    CarrinhoInPatch,
    CarrinhoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.carrinho_service import (
    _obter_carrinho_por_id,
    service_atualizar_carrinho,
    service_criar_substituir_carrinho,
    service_eliminar_carrinho,
    service_obter_todos_carrinhos,
)

router = Router()


@router.get("", response={200: list[CarrinhoOut], 500: ErroRespostaSchema})
def obter_todos_carrinhos(request: HttpRequest):
    """Devolve a lista de todas as fichas de equipamento."""
    return 200, service_obter_todos_carrinhos()


@router.get(
    "{carrinho_id}",
    response={200: CarrinhoOut, 404: ErroRespostaSchema},
)
def obter_carrinho_por_id(request: HttpRequest, carrinho_id: int):
    """Devolve a ficha de equipamento com o ID especificado."""
    return 200, _obter_carrinho_por_id(carrinho_id)


@router.post(
    "",
    response={
        201: CarrinhoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_carrinho(request: HttpRequest, payload: CarrinhoIn):
    """Cria uma nova ficha de equipamento."""
    carrinho = service_criar_substituir_carrinho(payload.model_dump(), None)
    return 201, carrinho


@router.put(
    "{carrinho_id}",
    response={
        200: CarrinhoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_carrinho(
    request: HttpRequest,
    carrinho_id: int,
    payload: CarrinhoIn,
):
    """Substitui completamente uma ficha de equipamento existente."""
    carrinho_existente = _obter_carrinho_por_id(carrinho_id)
    carrinho = service_criar_substituir_carrinho(
        payload.model_dump(), carrinho_existente
    )
    return 200, carrinho


@router.patch(
    "{carrinho_id}",
    response={
        200: CarrinhoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_carrinho(
    request: HttpRequest,
    carrinho_id: int,
    payload: CarrinhoInPatch,
):
    """Atualiza parcialmente uma ficha de equipamento."""
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_carrinho(carrinho_id, dados_atualizacao)


@router.delete(
    "{carrinho_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_carrinho(request: HttpRequest, carrinho_id: int):
    """Elimina a ficha de equipamento com o ID especificado."""
    service_eliminar_carrinho(carrinho_id)
    return 200, {"mensagem": "Ficha de equipamento eliminada com sucesso"}
