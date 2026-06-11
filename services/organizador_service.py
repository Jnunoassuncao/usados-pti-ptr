from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.endereco_form import EnderecoForm
from core.forms.organizador_form import OrganizadorForm
from core.models.organizador_model import OrganizadorModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


def _obter_organizador_por_id(organizador_id: int) -> OrganizadorModel:
    """Obtém um organizador pelo ID.

    Args:
        organizador_id (int): ID do organizador.

    Raises:
        ObjectDoesNotExist: Se o organizador com o ID fornecido não for encontrado.

    Returns:
        OrganizadorModel: Objeto do organizador encontrado.
    """
    try:
        # Usa select_related para carregar a sede numa única consulta
        return OrganizadorModel.objects.select_related("sede").get(pk=organizador_id)
    except OrganizadorModel.DoesNotExist as e:
        msg = f"Não foi encontrada organizador com o ID {organizador_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_organizadores() -> QuerySet[OrganizadorModel]:
    """Obtém todos os registos de organizadores.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar o base de dados.

    Returns:
        QuerySet[OrganizadorModel]: Uma lista com todos os organizadores.

    """
    try:
        # Usa select_related para carregar as sedes em uma única consulta
        return OrganizadorModel.objects.select_related("sede").all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os organizadores devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_organizador(
    dados_organizador: dict[str, Any],
    dados_sede: dict[str, Any],
    organizador: OrganizadorModel | None,
) -> OrganizadorModel:
    """Cria um novo organizador ou substitui um existente com os dados fornecidos.

    Args:
        dados_organizador (dict[str, Any]): Dados do organizador a ser criado/atualizado.
        dados_sede (dict[str, Any]): Dados da sede do organizador.
        organizador (OrganizadorModel | None): Instância do organizador se for para substituir
                   os dados, None se for para criar um novo organizador.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de criação/substituição.
        ValidacaoError: Se os dados do organizador ou sede não passarem na validação.

    Returns:
        OrganizadorModel: O objeto organizador criado ou substituído.
    """
    sede = None
    if organizador and hasattr(organizador, "sede"):
        sede = organizador.sede

    organizador_form = OrganizadorForm(dados_organizador, instance=organizador)
    sede_form = EnderecoForm(dados_sede, instance=sede)

    organizador_valido = organizador_form.is_valid()
    sede_valida = sede_form.is_valid()

    op = "substituir" if organizador else "criar"
    if organizador_valido and sede_valida:
        try:
            nova_sede = sede_form.save(commit=True)
            novo_organizador = organizador_form.save(commit=False)
            novo_organizador.sede = nova_sede
            novo_organizador.save()
        except DjangoDBError as db_err:
            msg = f"Não foi possível {op} um organizador devido a um erro da base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao {op} o organizador."
            raise RuntimeError(msg) from e
        else:
            return novo_organizador

    else:
        erros_todos = {}
        erros_todos.update(organizador_form.errors.get_json_data())
        erros_todos.update(sede_form.errors.get_json_data())
        raise ValidacaoError(erros_todos)


@transaction.atomic
def service_atualizar_organizador(
    organizador_id: int, dados_atualizacao: dict[str, Any]
) -> OrganizadorModel:
    """Atualiza um organizador existente com novos dados.

    Args:
        organizador_id (int): ID do organizador a ser atualizado.
        dados_atualizacao (dict[str, Any]): Contém os campos a serem atualizados.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de atualização.
        ValidacaoError: Se os dados do organizador ou sede não passarem na validação.

    Returns:
        OrganizadorModel: O objeto Organizador atualizado.
    """
    organizador = _obter_organizador_por_id(organizador_id)
    sede = organizador.sede

    organizador_dados_atualizacao = {
        chave: valor for chave, valor in dados_atualizacao.items() if chave != "sede"
    }
    sede_dados_atualizacao = dados_atualizacao.get("sede", {})

    dict_erros: dict[str, dict[str, dict[str, str]]] = {}
    organizador_mudou = aplicar_e_validar_patch(
        organizador,
        OrganizadorForm,
        organizador_dados_atualizacao,
        dict_erros,
        "organizador",
    )
    sede_mudou = aplicar_e_validar_patch(
        sede, EnderecoForm, sede_dados_atualizacao, dict_erros, "sede"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    try:
        if sede_mudou:
            sede.save()
        if organizador_mudou:
            organizador.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar a loja devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar a loja."
        raise RuntimeError(msg) from e
    else:
        return organizador


def service_eliminar_organizador(organizador_id: int) -> None:
    """Elimina um organizador da base de dados pelo ID.

    Args:
        organizador_id (int): O ID do organizador a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.

    Returns:
        bool: True se o organizador foi eliminado, False se o organizador não foi encontrado.
    """
    organizador = _obter_organizador_por_id(organizador_id)
    try:
        organizador.delete()
    except DjangoDBError as db_err:
        msg = (
            "Não foi possível eliminar o organizador devido a um erro da base de dados."
        )
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o organizador."
        raise RuntimeError(msg) from e
