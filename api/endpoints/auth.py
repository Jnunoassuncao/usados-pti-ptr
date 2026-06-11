from __future__ import annotations

from typing import TYPE_CHECKING

from api.schemas.respostas_schema import (
    AuthCallbackRespostaSchema,
    ErroAutenticacaoRespostaSchema,
)

if TYPE_CHECKING:
    from django.http import HttpRequest

from django.forms import model_to_dict
from ninja import Router

from core.auth_utils import handle_auth0_callback

router = Router()


@router.get(
    "callback",
    response={
        200: AuthCallbackRespostaSchema,
        400: ErroAutenticacaoRespostaSchema,
    },
    auth=None,
    include_in_schema=False,  # Não expor este endpoint na documentação
)
def auth_callback(request: HttpRequest):
    """Callback para o Auth0 após a autenticação."""
    # Security Check: Verify state to prevent Cross-Site Request Forgery (CSRF).
    received_state = request.GET.get("state")
    expected_state = request.session.pop("auth_state_nonce", None)

    if not received_state or received_state != expected_state:
        return 400, {
            "erro": "Autenticação falhou",
            "detalhes": "Parâmetro de state inválido.",
        }

    objeto_criado, token_data = handle_auth0_callback(request)

    return 200, {
        "objeto_criado": model_to_dict(objeto_criado, fields=["id", "auth0_id"]),
        "dados_token": token_data,
    }
