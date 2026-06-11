from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.http import HttpRequest

import secrets
from urllib.parse import urlencode

from auth0.authentication import GetToken
from auth0.authentication.token_verifier import (
    AsymmetricSignatureVerifier,
    TokenVerifier,
)
from auth0.management import Auth0
from django.conf import settings

from services.admin_service import service_criar_substituir_admin
from services.cliente_service import service_criar_substituir_cliente
from services.doador_service import service_criar_substituir_doador
from services.empregado_service import service_criar_substituir_empregado
from services.organizador_service import service_criar_substituir_organizador

SERVICE_MAPPING = {
    "admin": service_criar_substituir_admin,
    "cliente": service_criar_substituir_cliente,
    "doador": service_criar_substituir_doador,
    "empregado": service_criar_substituir_empregado,
    "organizador": service_criar_substituir_organizador,
}


def get_management_api_client():
    """Initializes and returns a client for the Auth0 Management API.

    This function gets a temporary token for your M2M application and uses
    it to initialize the management client, which can then perform administrative
    actions like deleting users.
    """
    # The audience for the Management API is always this URL format
    audience = f"https://{settings.AUTH0_DOMAIN}/api/v2/"

    # Use the GetToken client to get an M2M access token
    get_token = GetToken(settings.AUTH0_DOMAIN)
    token_response = get_token.client_credentials(
        client_id=settings.AUTH0_MGMT_CLIENT_ID,
        client_secret=settings.AUTH0_MGMT_CLIENT_SECRET,
        audience=audience,
    )
    mgmt_api_token = token_response["access_token"]

    # Initialize the Management API client with the M2M token
    return Auth0(domain=settings.AUTH0_DOMAIN, token=mgmt_api_token)


def initiate_auth0_signup(
    request: HttpRequest, payload: dict[str, Any], tipo_utilizador: str
):
    """A reusable function to initiate the two-step signup process.

    It stores the necessary data in the session and returns the Auth0 URL.
    """
    # 1. Store the generic payload in the session.
    # We now also store the 'service_name' for the callback to use.
    request.session["pending_registration_payload"] = {
        "service_name": tipo_utilizador,
        "data": payload,
    }

    # 2. Generate a secure state for CSRF protection.
    state = secrets.token_urlsafe(32)
    request.session["auth_state_nonce"] = state

    # 3. Build the Auth0 authorization URL.
    params = {
        "response_type": "code",
        "client_id": settings.AUTH0_CLIENT_ID,
        "redirect_uri": request.build_absolute_uri(settings.AUTH0_API_CALLBACK_URL),
        "scope": "openid profile email offline_access",
        "state": state,
        "audience": settings.AUTH0_API_AUDIENCE,
        "screen_hint": "signup",
    }
    return f"https://{settings.AUTH0_DOMAIN}/authorize?{urlencode(params)}"


def handle_auth0_callback(request: HttpRequest):
    # 1. Exchange Code for Token and Get User Info (same as before)
    try:
        obter_token_cliente = GetToken(
            settings.AUTH0_DOMAIN,
            settings.AUTH0_CLIENT_ID,
            client_secret=settings.AUTH0_CLIENT_SECRET,
        )
        code = request.GET.get("code")
        if not code:
            msg = "Missing or invalid 'code' parameter in callback request."
            raise ValueError(msg)
        token_dados = obter_token_cliente.authorization_code(
            code=code,
            redirect_uri=request.build_absolute_uri(settings.AUTH0_API_CALLBACK_URL),
        )
    except Exception as e:
        msg = f"Error during token exchange: {e}"
        raise Exception(msg) from e

    # Obtem o Auth0 ID do utilizador
    try:
        jwks_url = f"https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json"

        id_token_signature_verifier = AsymmetricSignatureVerifier(jwks_url)

        id_token_verifier = TokenVerifier(
            signature_verifier=id_token_signature_verifier,
            issuer=f"https://{settings.AUTH0_DOMAIN}/",
            audience=settings.AUTH0_CLIENT_ID,  # <-- Note the audience is the Client ID
        )
        id_token_payload = id_token_verifier.verify(token_dados["id_token"])
        auth0_id = id_token_payload["sub"]
    except Exception as e:
        msg = f"Error validating ID token or extracting user info: {e}"
        raise Exception(msg) from e

    # 2. Check for a pending registration payload in the session
    try:
        payload_pendente = request.session.pop("pending_registration_payload", None)
        if not payload_pendente:
            msg = "Login successful, but no pending registration data was found in the session."
            raise Exception(msg)
    except Exception as e:
        msg = f"Error checking session for pending registration: {e}"
        raise Exception(msg) from e

    # 3. Provision the user dynamically
    # try:
    nome_service = payload_pendente.get("service_name")
    dados: dict[str, Any] = payload_pendente.get("data", {})
    dados["auth0_id"] = auth0_id

    servico_criar = SERVICE_MAPPING.get(nome_service)
    if not servico_criar:
        msg = f"No creation service registered for service name: {nome_service}"
        raise ValueError(msg)

    if nome_service == "cliente":
        dados_endereco_envio = dados.pop("endereco_envio", {})
        dados_endereco_faturacao = dados.pop("endereco_faturacao", {})
        created_object = servico_criar(
            dados, dados_endereco_envio, dados_endereco_faturacao, None
        )
    elif nome_service in {"doador", "organizador", "empregado"}:
        dados_endereco = dados.pop("endereco", {})
        created_object = servico_criar(dados, dados_endereco, None)
    else:
        created_object = servico_criar(dados)

    return created_object, token_dados
