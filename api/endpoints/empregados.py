from __future__ import annotations

from typing import TYPE_CHECKING

from core.auth_utils import initiate_auth0_signup

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.empregado_schema import EmpregadoIn, EmpregadoInPatch, EmpregadoOut
from api.schemas.respostas_schema import (
    CriarContaRespostaSchema,
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from api.seguranca import is_admin
from services.empregado_service import (
    _obter_empregado_por_id,
    service_atualizar_empregado,
    service_criar_substituir_empregado,
    service_eliminar_empregado,
    service_obter_todos_empregados,
)

router = Router()


@router.get("", response={200: list[EmpregadoOut], 500: ErroRespostaSchema})
def obter_todos_empregados(request: HttpRequest):
    """Devolve a lista de todos os empregados."""
    is_admin(request)
    return 200, service_obter_todos_empregados()


@router.post(
    "",
    response={
        202: CriarContaRespostaSchema,
    },
    auth=None,  # No authentication required for signup
)
def criar_empregado(request: HttpRequest, payload: EmpregadoIn):
    # """Adiciona um empregado."""
    # dados_empregado = payload.model_dump(exclude={"endereco"})
    # dados_endereco = payload.endereco.model_dump() if payload.endereco else {}

    # empregado = service_criar_substituir_empregado(
    #     dados_empregado, dados_endereco, None
    # )
    # return 201, empregado
    """Passo 1 do processo de criação de empregado em duas etapas."""
    auth_url = initiate_auth0_signup(request, payload.model_dump(), "empregado")
    return 202, {"criar_conta_url": auth_url}


@router.get(
    "{empregado_id}",
    response={200: EmpregadoOut, 404: ErroRespostaSchema},
)
def obter_empregado_por_id(request: HttpRequest, empregado_id: int):
    """Devolve o empregado com o ID especificado."""
    is_admin(request)
    return 200, _obter_empregado_por_id(empregado_id)


@router.patch(
    "{empregado_id}",
    response={
        200: EmpregadoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_empregado(
    request: HttpRequest,
    empregado_id: int,
    payload: EmpregadoInPatch,
):
    """Atualiza múltiplos campos de um empregado.

    Permite atualizar diversos campos do empregado incluindo dados pessoais e
    endereço num único pedido.
    """
    is_admin(request)
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_empregado(empregado_id, dados_atualizacao)


@router.delete(
    "{empregado_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_empregado(request: HttpRequest, empregado_id: int):
    """Elimina o empregado com o ID especificado."""
    is_admin(request)
    service_eliminar_empregado(empregado_id)
    return 200, {"mensagem": "Empregado eliminado com sucesso"}


@router.put(
    "{empregado_id}",
    response={
        200: EmpregadoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_empregado(request: HttpRequest, empregado_id: int, payload: EmpregadoIn):
    """Substitui completamente um empregado existente.

    Ao contrário do PATCH, este método substitui todos os campos do empregado com
    os novos valores fornecidos, exigindo que todos os campos obrigatórios sejam
    incluídos na solicitação.
    """
    is_admin(request)
    empregado = _obter_empregado_por_id(empregado_id)

    dados_empregado = payload.model_dump(exclude={"endereco"})
    dados_endereco = payload.endereco.model_dump() if payload.endereco else {}

    return 200, service_criar_substituir_empregado(
        dados_empregado, dados_endereco, empregado
    )
