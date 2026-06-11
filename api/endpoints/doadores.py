from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.doador_schema import DoadorIn, DoadorInPatch, DoadorOut
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.doador_service import (
    _obter_doador_por_id,
    service_atualizar_doador,
    service_criar_substituir_doador,
    service_eliminar_doador,
    service_obter_todos_doadores,
)

router = Router()


@router.get("", response={200: list[DoadorOut], 500: ErroRespostaSchema})
def obter_todos_doadores(request: HttpRequest):
    """Devolve a lista de todos os doadores."""
    return 200, service_obter_todos_doadores()


@router.post(
    "",
    response={
        201: DoadorOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_doador(request: HttpRequest, payload: DoadorIn):
    """Adiciona um doador."""
    dados_doador = payload.model_dump(exclude={"endereco"})
    dados_endereco = payload.endereco.model_dump() if payload.endereco else {}

    doador = service_criar_substituir_doador(dados_doador, dados_endereco, None)
    return 201, doador


@router.get("{doador_id}", response={200: DoadorOut, 404: ErroRespostaSchema})
def obter_doador_por_id(request: HttpRequest, doador_id: int):
    """Devolve o doador com o ID especificado."""
    return 200, _obter_doador_por_id(doador_id)


@router.patch(
    "{doador_id}",
    response={
        200: DoadorOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_doador(request: HttpRequest, doador_id: int, payload: DoadorInPatch):
    """Atualiza múltiplos campos de um doador.

    Permite atualizar diversos campos do doador incluindo dados pessoais e
    endereço num único pedido.
    """
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_doador(doador_id, dados_atualizacao)


@router.delete(
    "{doador_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_doador(request: HttpRequest, doador_id: int):
    """Elimina o doador com o ID especificado."""
    service_eliminar_doador(doador_id)
    return 200, {"mensagem": "Doador eliminado com sucesso"}


@router.put(
    "{doador_id}",
    response={
        200: DoadorOut,
        400: ErroValidacaoRespostaSchema,
        404: SucessoRespostaSchema,
        500: SucessoRespostaSchema,
    },
)
def substituir_doador(request: HttpRequest, doador_id: int, payload: DoadorIn):
    """Substitui completamente um doador existente.

    Ao contrário do PATCH, este método substitui todos os campos do doador com
    os novos valores fornecidos, exigindo que todos os campos obrigatórios sejam
    incluídos na solicitação.
    """
    doador = _obter_doador_por_id(doador_id)

    dados_doador = payload.model_dump(exclude={"endereco"})
    dados_endereco = payload.endereco.model_dump() if payload.endereco else {}

    return 200, service_criar_substituir_doador(dados_doador, dados_endereco, doador)
