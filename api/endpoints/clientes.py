from __future__ import annotations

from typing import TYPE_CHECKING

from core.auth_utils import initiate_auth0_signup

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.cliente_schema import (
    ClienteIn,
    ClienteInPatch,
    ClienteOut,
)
from api.schemas.respostas_schema import (
    CriarContaRespostaSchema,
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
    UnauthorizedRespostaSchema,
)
from api.seguranca import is_admin
from services.cliente_service import (
    _obter_cliente_por_id,
    service_atualizar_cliente,
    service_criar_substituir_cliente,
    service_eliminar_cliente,
    service_obter_todos_clientes,
)

router = Router()


@router.get(
    "",
    response={
        200: list[ClienteOut],
        401: UnauthorizedRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def obter_todos_clientes(request: HttpRequest):
    """Devolve a lista de todos os clientes."""
    is_admin(request)
    return 200, service_obter_todos_clientes()


@router.post(
    "",
    response={202: CriarContaRespostaSchema},
    auth=None,  # No authentication required for signup
)
def criar_cliente(request: HttpRequest, payload: ClienteIn):
    """Passo 1 do processo de criação de cliente em duas etapas."""
    auth_url = initiate_auth0_signup(request, payload.model_dump(), "cliente")
    return 202, {"criar_conta_url": auth_url}


@router.get("{cliente_id}", response={200: ClienteOut, 404: ErroRespostaSchema})
def obter_cliente_por_id(request: HttpRequest, cliente_id: int):
    """Devolve o cliente com o ID especificado."""
    return 200, _obter_cliente_por_id(cliente_id)


@router.patch(
    "{cliente_id}",
    response={
        200: ClienteOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_cliente(request: HttpRequest, cliente_id: int, payload: ClienteInPatch):
    """Atualiza múltiplos campos de um cliente.

    Permite atualizar diversos campos do cliente incluindo dados pessoais e
    endereços de envio e faturação num único pedido.
    """
    is_admin(request)
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_cliente(cliente_id, dados_atualizacao)


@router.delete(
    "{cliente_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_cliente(request: HttpRequest, cliente_id: int):
    """Elimina o cliente com o ID especificado."""
    is_admin(request)
    service_eliminar_cliente(cliente_id)
    return 200, {"mensagem": "Cliente eliminado com sucesso"}


@router.put(
    "{cliente_id}",
    response={
        200: ClienteOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_cliente(request: HttpRequest, cliente_id: int, payload: ClienteIn):
    """Substitui completamente um cliente existente.

    Ao contrário do PATCH, este método substitui todos os campos do cliente com
    os novos valores fornecidos, exigindo que todos os campos obrigatórios sejam
    incluídos na solicitação.
    """
    is_admin(request)
    cliente = _obter_cliente_por_id(cliente_id)

    dados_cliente = payload.model_dump(exclude={"endereco_envio", "endereco_faturacao"})
    dados_endereco_envio = (
        payload.endereco_envio.model_dump() if payload.endereco_envio else {}
    )
    dados_endereco_faturacao = (
        payload.endereco_faturacao.model_dump() if payload.endereco_faturacao else {}
    )

    return 200, service_criar_substituir_cliente(
        dados_cliente, dados_endereco_envio, dados_endereco_faturacao, cliente
    )
