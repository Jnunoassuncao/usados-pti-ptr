from __future__ import annotations

from typing import TYPE_CHECKING

from core.excecoes import ValidacaoError
from core.forms.admin_form import AdminForm

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from core.models.admin_model import AdminModel


def _obter_admin_por_id(admin_id: int) -> AdminModel:
    """Obtém um administrador pelo ID.

    Args:
        admin_id (int): ID do administrador.

    Raises:
        ObjectDoesNotExist: Se o administrador com o ID fornecido não existir.

    Returns:
        AdminModel: Objeto do administrador encontrado.
    """
    try:
        return AdminModel.objects.get(id=admin_id)
    except AdminModel.DoesNotExist as e:
        msg = f"Não foi encontrado administrador com o ID {admin_id}."
        raise ObjectDoesNotExist(msg) from e


def _obter_admin_por_auth0_id(auth0_id: str) -> AdminModel:
    """Obtém um administrador pelo ID do Auth0.

    Args:
        auth0_id (str): O ID do Auth0 do administrador a obter.

    Raises:
        ObjectDoesNotExist: Se o administrador com o ID do Auth0 fornecido não for encontrado.

    Returns:
        AdminModel: Objeto do administrador encontrado.
    """
    try:
        return AdminModel.objects.get(auth0_id=auth0_id)
    except AdminModel.DoesNotExist as e:
        msg = f"Não foi encontrado administrador com o ID do Auth0 {auth0_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_admins() -> QuerySet[AdminModel]:
    """Obtém todos os registos de administradores.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados.

    Returns:
        QuerySet[AdminModel]: Uma lista com todos os administradores.
    """
    try:
        return AdminModel.objects.all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os administradores devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


def service_criar_substituir_admin(
    dados_admin: dict[str, str], admin: AdminModel | None = None
) -> AdminModel:
    """Cria ou substitui um administrador.

    Args:
        dados_admin (dict[str, str]): Dados do administrador a criar ou substituir.
        admin (AdminModel | None): Instância existente do administrador, se houver.

    Returns:
        AdminModel: O administrador criado ou atualizado.

    Raises:
        RuntimeError: Se ocorrer um erro ao criar ou atualizar o administrador.
    """
    admin_form = AdminForm(dados_admin)
    admin_valido = admin_form.is_valid()

    op = "substituir" if admin else "criar"
    if admin_valido:
        try:
            if admin is None:
                admin = AdminModel(**dados_admin)
                admin.save()
            else:
                for key, value in dados_admin.items():
                    setattr(admin, key, value)
                    admin.save()
        except DjangoDBError as db_err:
            msg = f"Não foi possível {op} um administrador devido a um erro da base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao {op} um administrador."
            raise RuntimeError(msg) from e
        else:
            return admin
    else:
        erros_todos = {"admin": admin_form.errors.get_json_data()}
        for k, v in erros_todos.items():
            for f, d in v.items():
                erros_todos[k][f] = d[0]
        raise ValidacaoError(erros_todos)


def service_atualizar_admin(admin_id: int, dados_admin: dict[str, str]) -> AdminModel:
    """Atualiza um administrador existente com os dados fornecidos.

    Args:
        admin_id (int): ID do administrador a atualizar.
        dados_admin (dict[str, str]): Dados do administrador a atualizar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de atualização.

    Returns:
        AdminModel: O objeto Admin atualizado.
    """
    admin = _obter_admin_por_id(admin_id)
    try:
        admin.auth0_id = dados_admin.get("auth0_id", admin.auth0_id)
        admin.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar o administrador devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    else:
        return admin


def service_eliminar_admin(admin_id: int) -> None:
    """Elimina um administrador da base de dados pelo ID.

    Args:
        admin_id (int): ID do administrador a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.
    """
    admin = _obter_admin_por_id(admin_id)
    try:
        admin.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar o administrador devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o administrador."
        raise RuntimeError(msg) from e
