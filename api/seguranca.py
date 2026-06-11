from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.http import HttpRequest

import jwt
from django.conf import settings
from ninja.errors import HttpError
from ninja.security import HttpBearer


def validar_token(token: str):
    """Validates the JWT token using Auth0's public keys."""
    jwks_url = f"https://{settings.AUTH0_DOMAIN}/.well-known/jwks.json"
    jwks_client = jwt.PyJWKClient(jwks_url)
    signing_key = jwks_client.get_signing_key_from_jwt(token).key
    try:
        payload = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            audience=settings.AUTH0_API_AUDIENCE,
            issuer=f"https://{settings.AUTH0_DOMAIN}/",
        )
    except jwt.ExpiredSignatureError as e:
        raise HttpError(401, "Token has expired") from e
    except jwt.InvalidAudienceError as e:
        raise HttpError(
            401, f"Invalid audience, expected {settings.AUTH0_API_AUDIENCE}"
        ) from e
    except jwt.InvalidIssuerError as e:
        raise HttpError(
            401, f"Invalid issuer, expected {f'https://{settings.AUTH0_DOMAIN}/'}"
        ) from e
    except jwt.PyJWKClientError as e:
        raise HttpError(500, f"JWKS retrieval error: {e}") from e
    except jwt.PyJWTError as e:
        raise HttpError(401, f"Token validation error: {e}") from e
    else:
        return payload


class JWTAuth(HttpBearer):
    """Custom authentication class for validating JWT tokens."""

    def authenticate(self, request: HttpRequest, token: str):
        """Validates the token and attaches the payload to the request.

        This runs for every request that provides a token.
        """
        from core.models.cliente_model import ClienteModel
        from services.admin_service import _obter_admin_por_auth0_id
        from services.empregado_service import _obter_empregado_por_auth0_id

        try:
            payload = validar_token(token)
            auth0_id = payload.get("sub")
        except HttpError:
            return None

        user: Any = _obter_admin_por_auth0_id(auth0_id)
        if not user:
            user = _obter_empregado_por_auth0_id(auth0_id)
        if not user:
            user = ClienteModel.objects.filter(auth0_id=auth0_id).first()

        return user if user else None


def is_authenticated(request: HttpRequest):
    """Checks if any user has been successfully authenticated by the global scheme."""
    if getattr(request, "auth", None) is not None:
        return True

    raise HttpError(
        401, "Authentication credentials were not provided or were invalid."
    )


def is_admin(request: HttpRequest):
    """Authorization check that inspects the result of the global JWTAuth."""
    from core.models.admin_model import AdminModel

    user_on_request = getattr(request, "auth", None)

    if isinstance(user_on_request, AdminModel):
        return True

    raise HttpError(403, "Permission Denied: Administrator access required.")


def is_empregado(request: HttpRequest):
    """Authorization check that inspects the result of the global JWTAuth."""
    from core.models.empregado_model import EmpregadoModel

    if isinstance(getattr(request, "auth", None), EmpregadoModel):
        return True

    raise HttpError(403, "Permission Denied: Employee access required.")


jwt_auth = JWTAuth()
