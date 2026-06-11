from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.loja_schema import LojaIn, LojaInPatch, LojaOut
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.loja_service import (
    _obter_loja_por_id,
    service_atualizar_loja,
    service_criar_substituir_loja,
    service_eliminar_loja,
    service_obter_todas_lojas,
)

router = Router()


@router.get("", response={200: list[LojaOut], 500: ErroRespostaSchema})
def obter_todas_lojas(request: HttpRequest):
    """Devolve a lista de todas as lojas."""
    return 200, service_obter_todas_lojas()


@router.post(
    "",
    response={201: LojaOut, 400: ErroValidacaoRespostaSchema, 500: ErroRespostaSchema},
)
def criar_loja(request: HttpRequest, payload: LojaIn):
    """Adiciona uma loja."""
    dados_loja = payload.model_dump(exclude={"endereco"})
    dados_endereco = payload.endereco.model_dump() if payload.endereco else {}

    loja = service_criar_substituir_loja(dados_loja, dados_endereco, None)
    return 201, loja


@router.get(
    "{loja_id}",
    response={200: LojaOut, 404: ErroRespostaSchema},
)
def obter_loja_por_id(request: HttpRequest, loja_id: int):
    """Devolve a loja com o ID especificado."""
    return 200, _obter_loja_por_id(loja_id)


@router.patch(
    "{loja_id}",
    response={
        200: LojaOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_loja(request: HttpRequest, loja_id: int, payload: LojaInPatch):
    """Atualiza múltiplos campos de uma loja.

    Permite atualizar diversos campos do loja incluindo dados pessoais e
    endereço num único pedido.
    """
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_loja(loja_id, dados_atualizacao)


@router.delete(
    "{loja_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_loja(request: HttpRequest, loja_id: int):
    """Elimina a loja com o ID especificado."""
    service_eliminar_loja(loja_id)
    return 200, {"mensagem": "Loja eliminada com sucesso"}


@router.put(
    "{loja_id}",
    response={
        200: LojaOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_loja(request: HttpRequest, loja_id: int, payload: LojaIn):
    """Substitui completamente uma loja existente.

    Ao contrário do PATCH, este método substitui todos os campos da loja com
    os novos valores fornecidos, exigindo que todos os campos obrigatórios sejam
    incluídos na solicitação.
    """
    loja = _obter_loja_por_id(loja_id)

    dados_loja = payload.model_dump(exclude={"endereco"})
    dados_endereco = payload.endereco.model_dump() if payload.endereco else {}

    return 200, service_criar_substituir_loja(dados_loja, dados_endereco, loja)
