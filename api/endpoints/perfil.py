from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from django.db import transaction
from ninja import Router

from api.schemas.admin_schema import AdminOut
from api.schemas.cliente_schema import ClienteOut
from api.schemas.empregado_schema import EmpregadoOut
from api.schemas.respostas_schema import SucessoRespostaSchema
from api.seguranca import is_authenticated
from core.auth_utils import get_management_api_client

router = Router(auth=is_authenticated)


@router.get(
    "",
    response={200: AdminOut | EmpregadoOut | ClienteOut},
    summary="Get the profile of the currently authenticated user",
)
def obter_perfil(request: HttpRequest):
    """Returns the complete profile information for the user associated with the provided token.

    The type of the returned object will vary based
    on the user's role (Admin, Employee, Client, etc.).
    """
    return 200, request.user


@router.delete(
    "",
    response={200: SucessoRespostaSchema, 500: dict},
    summary="Delete the profile of the currently authenticated user",
)
def eliminar_perfil(request: HttpRequest):
    """Deletes the user's account from BOTH the local database and Auth0.

    This is an irreversible action.
    """
    user_to_delete = request.user

    if not hasattr(user_to_delete, "auth0_id"):
        return 500, {
            "erro": "User is not authenticated or missing 'auth0_id'.",
            "detalhes": "Cannot delete profile for anonymous or invalid user.",
        }

    auth0_id = user_to_delete.auth0_id

    try:
        mgmt_api = get_management_api_client()
    except Exception as e:
        return 500, {
            "erro": "Could not configure management API client.",
            "detalhes": str(e),
        }

    try:
        with transaction.atomic():
            user_to_delete.delete()
            mgmt_api.users.delete(auth0_id)

    except Exception as e:
        return 500, {
            "erro": "Failed to completely delete user account.",
            "detalhes": str(e),
        }

    return 200, {"mensagem": "Your account has been successfully deleted."}
