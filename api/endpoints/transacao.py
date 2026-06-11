from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from api.schemas.transacao_schema import TransacaoOut
from services.transacao_service import (
    service_criar_transacao,
    service_eliminar_transacao,
    service_obter_todas_transacoes,
)

router = Router()


@router.post(
    "",
    response={
        201: TransacaoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_transacao(request: HttpRequest):
    """Cria uma nova transação com base no carrinho atual do utilizador autenticado."""
    if request.user.id is None:
        return 400, {"erro": "Utilizador não autenticado"}
    transacao = service_criar_transacao(request.user.id)
    return 201, transacao


@router.get(
    "",
    response={200: list[TransacaoOut], 500: ErroRespostaSchema},
)
def listar_transacoes(request: HttpRequest):
    """Lista todas as transações existentes."""
    return 200, service_obter_todas_transacoes()


@router.delete(
    "{transacao_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_transacao(request: HttpRequest, transacao_id: int):
    service_eliminar_transacao(transacao_id)
    return 200, {"mensagem": "Transacao eliminada com sucesso"}
