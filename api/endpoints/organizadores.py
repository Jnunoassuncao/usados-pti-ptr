from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.organizador_schema import (
    OrganizadorIn,
    OrganizadorInPatch,
    OrganizadorOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.organizador_service import (
    _obter_organizador_por_id,
    service_atualizar_organizador,
    service_criar_substituir_organizador,
    service_eliminar_organizador,
    service_obter_todos_organizadores,
)

router = Router()


@router.get("", response={200: list[OrganizadorOut], 500: ErroRespostaSchema})
def obter_todos_organizadores(request: HttpRequest):
    """Devolve a lista de todos os organizadores."""
    return 200, service_obter_todos_organizadores()


@router.post(
    "",
    response={
        201: OrganizadorOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_organizador(request: HttpRequest, payload: OrganizadorIn):
    """Adiciona um organizador."""
    dados_organizador = payload.model_dump(exclude={"sede"})
    dados_sede = payload.sede.model_dump() if payload.sede else {}

    organizador = service_criar_substituir_organizador(
        dados_organizador, dados_sede, None
    )
    return 201, organizador


@router.get(
    "{organizador_id}",
    response={200: OrganizadorOut, 404: ErroRespostaSchema},
)
def obter_organizador_por_id(request: HttpRequest, organizador_id: int):
    """Devolve o organizador com o ID especificado."""
    return 200, _obter_organizador_por_id(organizador_id)


@router.patch(
    "{organizador_id}",
    response={
        200: OrganizadorOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_organizador(
    request: HttpRequest, organizador_id: int, payload: OrganizadorInPatch
):
    """Atualiza múltiplos campos de um organizador.

    Permite atualizar diversos campos do organizador incluindo dados pessoais e
    sede num único pedido.
    """
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_organizador(organizador_id, dados_atualizacao)


@router.delete(
    "{organizador_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_organizador(request: HttpRequest, organizador_id: int):
    """Elimina o organizador com o ID especificado."""
    service_eliminar_organizador(organizador_id)
    return 200, {"mensagem": "Organizador eliminado com sucesso"}


@router.put(
    "{organizador_id}",
    response={
        200: OrganizadorOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_organizador(
    request: HttpRequest, organizador_id: int, payload: OrganizadorIn
):
    """Substitui completamente um organizador existente.

    Ao contrário do PATCH, este método substitui todos os campos do organizador com
    os novos valores fornecidos, exigindo que todos os campos obrigatórios sejam
    incluídos na solicitação.
    """
    organizador = _obter_organizador_por_id(organizador_id)

    dados_organizador = payload.model_dump(exclude={"sede"})
    dados_sede = payload.sede.model_dump() if payload.sede else {}

    return 200, service_criar_substituir_organizador(
        dados_organizador, dados_sede, organizador
    )
