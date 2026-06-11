from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.admin_schema import AdminInPatch, AdminOut
from api.schemas.respostas_schema import (
    CriarContaRespostaSchema,
    ErroRespostaSchema,
    SucessoRespostaSchema,
    UnauthorizedRespostaSchema,
)
from api.seguranca import is_admin
from core.auth_utils import initiate_auth0_signup
from services.admin_service import (
    _obter_admin_por_id,
    service_atualizar_admin,
    service_criar_substituir_admin,
    service_eliminar_admin,
    service_obter_todos_admins,
)

router = Router()


@router.get(
    "",
    response={
        200: list[AdminOut],
        401: UnauthorizedRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def obter_todos_administradores(request: HttpRequest):
    """Devolve a lista de todos os administradores."""
    is_admin(request)
    return 200, service_obter_todos_admins()


@router.post(
    "",
    response={202: CriarContaRespostaSchema},
    auth=None,  # No authentication required for signup
)
def criar_administrador(request: HttpRequest):
    """Passo 1 do processo de criação de administrador em duas etapas."""
    auth_url = initiate_auth0_signup(request, {}, "admin")
    return 202, {"criar_conta_url": auth_url}


@router.get(
    "{admin_id}",
    response={
        200: AdminOut,
        401: UnauthorizedRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def obter_administrador_por_id(request: HttpRequest, admin_id: int):
    """Devolve o administrador pelo ID especificado."""
    is_admin(request)
    return 200, _obter_admin_por_id(admin_id)


@router.patch(
    "{admin_id}",
    response={
        200: AdminOut,
        401: UnauthorizedRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_administrador(request: HttpRequest, admin_id: int, payload: AdminInPatch):
    """Atualiza múltiplos campos de um administrador.

    Permite atualizar diversos campos do administrador num único pedido.
    """
    is_admin(request)
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_admin(admin_id, dados_atualizacao)


@router.delete(
    "{admin_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_administrador(request: HttpRequest, admin_id: int):
    """Elimina o administrador com o ID especificado."""
    is_admin(request)
    service_eliminar_admin(admin_id)
    return 200, {"mensagem": "Administrador eliminado com sucesso."}


@router.put(
    "{admin_id}",
    response={
        200: AdminOut,
        401: UnauthorizedRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_administrador(
    request: HttpRequest, admin_id: int, payload: AdminInPatch
):
    """Substitui completamente um administrador existente.

    Ao contrário do PATCH, este método substitui todos os campos do administrador com
    os novos valores fornecidos, exigindo que todos os campos obrigatórios sejam
    incluídos na solicitação.
    """
    is_admin(request)
    admin = _obter_admin_por_id(admin_id)
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_criar_substituir_admin(dados_atualizacao, admin)
