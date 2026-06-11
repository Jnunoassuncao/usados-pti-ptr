from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.empregado_form import EmpregadoForm
from core.forms.endereco_form import EnderecoForm
from core.models.empregado_model import EmpregadoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


def _obter_empregado_por_id(empregado_id: int) -> EmpregadoModel:
    """Obtém um empregado pelo ID.

    Args:
        empregado_id (int): ID do empregado.

    Raises:
        ObjectDoesNotExist: Se o empregado com o ID fornecido não for encontrado.

    Returns:
        EmpregadoModel: Objeto do empregado encontrado.
    """
    try:
        # Usa select_related para carregar o endereço numa única consulta
        return EmpregadoModel.objects.select_related("endereco").get(pk=empregado_id)
    except EmpregadoModel.DoesNotExist as e:
        msg = f"Não foi encontrado empregado com o ID {empregado_id}."
        raise ObjectDoesNotExist(msg) from e


def _obter_empregado_por_auth0_id(auth0_id: str) -> EmpregadoModel:
    """Obtém um empregado pelo ID do Auth0.

    Args:
        auth0_id (str): O ID do Auth0 do empregado a obter.

    Raises:
        ObjectDoesNotExist: Se o empregado com o Auth ID fornecido não for encontrado.

    Returns:
        EmpregadoModel: Objeto do empregado encontrado.
    """
    try:
        # Usa select_related para carregar os endereços numa única consulta
        return EmpregadoModel.objects.select_related("endereco").get(auth0_id=auth0_id)
    except EmpregadoModel.DoesNotExist as e:
        msg = f"Não foi encontrado empregado com o ID do Auth0 {auth0_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_empregados() -> QuerySet[EmpregadoModel]:
    """Obtém todos os registos de empregados.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados.

    Returns:
        QuerySet[EmpregadoModel]: Uma lista com todos os empregados.
    """
    try:
        # Usa select_related para carregar os endereços numa única consulta
        return EmpregadoModel.objects.select_related("endereco").all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os empregados devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_empregado(
    dados_empregado: dict[str, Any],
    dados_endereco: dict[str, Any],
    empregado: EmpregadoModel | None,
) -> EmpregadoModel:
    """Cria um novo empregado ou substitui um existente com os dados fornecidos.

    Args:
        dados_empregado (dict[str, Any]): Dados do empregado a ser criado/atualizado.
        dados_endereco (dict[str, Any]): Dados do endereço do empregado.
        empregado (EmpregadoModel | None): Instância do empregado se for para substituir os dados,
                   None se for para criar um novo empregado.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de criação/substituição.
        ValidacaoError: Se os dados do empregado ou endereço não passarem na validação.

    Returns:
        EmpregadoModel: O objeto empregado criado ou substituído.
    """
    endereco = None
    if empregado and hasattr(empregado, "endereco"):
        endereco = empregado.endereco

    empregado_form = EmpregadoForm(dados_empregado, instance=empregado)
    endereco_form = EnderecoForm(dados_endereco, instance=endereco)

    empregado_valido = empregado_form.is_valid()
    endereco_valido = endereco_form.is_valid()

    op = "substituir" if empregado else "criar"
    if empregado_valido and endereco_valido:
        try:
            novo_endereco = endereco_form.save(commit=True)
            novo_empregado = empregado_form.save(commit=False)
            novo_empregado.endereco = novo_endereco
            novo_empregado.save()
        except DjangoDBError as db_err:
            msg = (
                f"Não foi possível {op} um empregado devido a um erro da base de dados."
            )
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao {op} o empregado."
            raise RuntimeError(msg) from e
        else:
            return novo_empregado

    else:
        erros_todos = {}
        erros_todos.update(empregado_form.errors.get_json_data())
        erros_todos.update(endereco_form.errors.get_json_data())
        raise ValidacaoError(erros_todos)


@transaction.atomic
def service_atualizar_empregado(
    empregado_id: int, dados_atualizacao: dict[str, Any]
) -> EmpregadoModel:
    """Atualiza um empregado existente com novos dados.

    Args:
        empregado_id (int): ID do empregado a ser atualizado.
        dados_atualizacao (dict[str, Any]): Contém os campos a serem atualizados.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de atualização.
        ValidacaoError: Se os dados do empregado ou endereço não passarem na validação.

    Returns:
        EmpregadoModel: O objeto Empregado atualizado.
    """
    empregado = _obter_empregado_por_id(empregado_id)
    endereco = empregado.endereco

    empregado_dados_atualizacao = {
        chave: valor
        for chave, valor in dados_atualizacao.items()
        if chave != "endereco"
    }
    endereco_dados_atualizacao = dados_atualizacao.get("endereco", {})

    dict_erros: dict[str, dict[str, dict[str, str]]] = {}
    empregado_mudou = aplicar_e_validar_patch(
        empregado, EmpregadoForm, empregado_dados_atualizacao, dict_erros, "empregado"
    )
    endereco_mudou = aplicar_e_validar_patch(
        endereco, EnderecoForm, endereco_dados_atualizacao, dict_erros, "endereco"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    try:
        if endereco_mudou:
            endereco.save()
        if empregado_mudou:
            empregado.save()
    except DjangoDBError as db_err:
        msg = (
            "Não foi possível atualizar o empregado devido a um erro da base de dados."
        )
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar o empregado."
        raise RuntimeError(msg) from e
    else:
        return empregado


def service_eliminar_empregado(empregado_id: int) -> None:
    """Elimina um empregado da base de dados pelo ID.

    Args:
        empregado_id (int): O ID do empregado a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.

    Returns:
        bool: True se o empregado foi eliminado, False se o empregado não foi encontrado.
    """
    empregado = _obter_empregado_por_id(empregado_id)
    try:
        empregado.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar o empregado devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o empregado."
        raise RuntimeError(msg) from e
