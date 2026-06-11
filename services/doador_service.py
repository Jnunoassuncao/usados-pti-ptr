from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.doador_form import DoadorForm
from core.forms.endereco_form import EnderecoForm
from core.models.doador_model import DoadorModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


def _obter_doador_por_id(doador_id: int) -> DoadorModel:
    """Obtém um doador pelo ID.

    Args:
        doador_id (int): ID do doador.

    Raises:
        ObjectDoesNotExist: Se o doador com o ID fornecido não for encontrado.

    Returns:
        DoadorModel: Objeto do doador encontrado.
    """
    try:
        # Usa select_related para carregar o endereço numa única consulta
        return DoadorModel.objects.select_related("endereco").get(pk=doador_id)
    except DoadorModel.DoesNotExist as e:
        msg = f"Não foi encontrado doador com o ID {doador_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_doadores() -> QuerySet[DoadorModel]:
    """Obtém todos os registos de doadores.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar o base de dados.

    Returns:
        QuerySet[DoadorModel]: Uma lista com todos os doadores.

    """
    try:
        # Usa select_related para carregar os endereços em uma única consulta
        return DoadorModel.objects.select_related("endereco").all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os doadores devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_doador(
    dados_doador: dict[str, Any],
    dados_endereco: dict[str, Any],
    doador: DoadorModel | None,
) -> DoadorModel:
    """Cria um novo doador ou substitui um existente com os dados fornecidos.

    Args:
        dados_doador (dict[str, Any]): Dados do doador a ser criado/atualizado.
        dados_endereco (dict[str, Any]): Dados do endereço do doador.
        doador (DoadorModel | None): Instância do doador se for para substituir os dados,
                   None se for para criar um novo doador.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de criação/substituição.
        ValidacaoError: Se os dados do doador ou endereço não passarem na validação.

    Returns:
        Doador: O objeto doador criado ou substituído.
    """
    endereco = None
    if doador and hasattr(doador, "endereco"):
        endereco = doador.endereco

    doador_form = DoadorForm(dados_doador, instance=doador)
    endereco_form = EnderecoForm(dados_endereco, instance=endereco)

    doador_valido = doador_form.is_valid()
    endereco_valido = endereco_form.is_valid()

    op = "substituir" if doador else "criar"
    if doador_valido and endereco_valido:
        try:
            novo_endereco = endereco_form.save(commit=True)
            novo_doador = doador_form.save(commit=False)
            novo_doador.endereco = novo_endereco
            novo_doador.save()
        except DjangoDBError as db_err:
            msg = f"Não foi possível {op} um doador devido a um erro da base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao {op} o doador."
            raise RuntimeError(msg) from e
        else:
            return novo_doador

    else:
        erros_todos = {}
        erros_todos.update(doador_form.errors.get_json_data())
        erros_todos.update(endereco_form.errors.get_json_data())
        raise ValidacaoError(erros_todos)


@transaction.atomic
def service_atualizar_doador(
    doador_id: int, dados_atualizacao: dict[str, Any]
) -> DoadorModel:
    """Atualiza um doador existente com novos dados.

    Args:
        doador_id (int): ID do doador a ser atualizado.
        dados_atualizacao (dict[str, Any]): Contém os campos a serem atualizados.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de atualização.
        ValidacaoError: Se os dados do empregado ou endereço não passarem na validação.

    Returns:
        Doador: O objeto Doador atualizado.
    """
    doador = _obter_doador_por_id(doador_id)
    endereco = doador.endereco

    doador_dados_atualizacao = {
        chave: valor
        for chave, valor in dados_atualizacao.items()
        if chave != "endereco"
    }
    endereco_dados_atualizacao = dados_atualizacao.get("endereco", {})

    dict_erros: dict[str, dict[str, dict[str, str]]] = {}
    doador_mudou = aplicar_e_validar_patch(
        doador, DoadorForm, doador_dados_atualizacao, dict_erros, "doador"
    )
    endereco_mudou = aplicar_e_validar_patch(
        endereco, EnderecoForm, endereco_dados_atualizacao, dict_erros, "endereco"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    try:
        if endereco_mudou:
            endereco.save()
        if doador_mudou:
            doador.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar o doador devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar o doador."
        raise RuntimeError(msg) from e
    else:
        return doador


def service_eliminar_doador(doador_id: int) -> None:
    """Elimina um doador da base de dados pelo ID.

    Args:
        doador_id (int): O ID do doador a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.

    Returns:
        bool: True se o doador foi eliminado, False se o doador não foi encontrado.
    """
    doador = _obter_doador_por_id(doador_id)
    try:
        doador.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar o doador devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o doador."
        raise RuntimeError(msg) from e
