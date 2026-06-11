from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.endereco_form import EnderecoForm
from core.forms.loja_form import LojaForm
from core.models.loja_model import LojaModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


def _obter_loja_por_id(loja_id: int) -> LojaModel:
    """Obtém uma loja pelo ID.

    Args:
        loja_id (int): ID da loja.

    Raises:
        ObjectDoesNotExist: Se a loja com o ID fornecido não for encontrada.

    Returns:
        LojaModel: Objeto da loja encontrado.
    """
    try:
        # Usa select_related para carregar o endereço numa única consulta
        return LojaModel.objects.select_related("endereco").get(pk=loja_id)
    except LojaModel.DoesNotExist as e:
        msg = f"Não foi encontrada loja com o ID {loja_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todas_lojas() -> QuerySet[LojaModel]:
    """Obtém todos os registos de lojas.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados.

    Returns:
        QuerySet[LojaModel]: Uma lista com todas as lojas.
    """
    try:
        # Usa select_related para carregar os endereços em uma única consulta
        lojas = LojaModel.objects.select_related("endereco").all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todas as lojas devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    else:
        return lojas


@transaction.atomic
def service_criar_substituir_loja(
    dados_loja: dict[str, Any], dados_endereco: dict[str, Any], loja: LojaModel | None
) -> LojaModel:
    """Cria uma nova loja ou substitui uma existente com os dados fornecidos.

    Args:
        dados_loja (dict[str, Any]): Dados da loja a ser criada/atualizada.
        dados_endereco (dict[str, Any]): Dados do endereço da loja.
        loja (LojaModel | None): Instância da loja se for para substituir os dados,
                   None se for para criar uma nova loja.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de criação/substituição.
        ValidacaoError: Se os dados da loja ou endereço não passarem na validação.

    Returns:
        LojaModel: O objeto loja criado ou substituído.
    """
    endereco = None
    if loja and hasattr(loja, "endereco"):
        endereco = loja.endereco

    loja_form = LojaForm(dados_loja, instance=loja)
    endereco_form = EnderecoForm(dados_endereco, instance=endereco)

    loja_valida = loja_form.is_valid()
    endereco_valido = endereco_form.is_valid()

    op = "substituir" if loja else "criar"
    if loja_valida and endereco_valido:
        try:
            novo_endereco = endereco_form.save(commit=False)
            nova_loja = loja_form.save(commit=False)
            nova_loja.endereco = novo_endereco
            novo_endereco.save()
            nova_loja.save()
        except DjangoDBError as db_err:
            msg = f"Não foi possível {op} uma loja devido a um erro da base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao {op} a loja."
            raise RuntimeError(msg) from e
        else:
            return nova_loja

    else:
        erros_todos = {
            "loja": loja_form.errors.get_json_data(),
            "endereco": endereco_form.errors.get_json_data(),
        }
        for k, v in erros_todos.items():
            for f, d in v.items():
                erros_todos[k][f] = d[0]
        raise ValidacaoError(erros_todos)


@transaction.atomic
def service_atualizar_loja(
    loja_id: int, dados_atualizacao: dict[str, Any]
) -> LojaModel:
    """Atualiza uma loja existente com novos dados.

    Args:
        loja_id (int): ID da loja a ser atualizado.
        dados_atualizacao (dict[str, Any]): Contém os campos a serem atualizados.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de atualização.
        ValidacaoError: Se os dados da loja ou endereço não passarem na validação.

    Returns:
        LojaModel: O objeto Loja atualizado.
    """
    loja = _obter_loja_por_id(loja_id)
    endereco = loja.endereco

    loja_dados_atualizacao = {
        chave: valor
        for chave, valor in dados_atualizacao.items()
        if chave != "endereco"
    }
    endereco_dados_atualizacao = dados_atualizacao.get("endereco", {})

    dict_erros: dict[str, dict[str, dict[str, str]]] = {}
    loja_mudou = aplicar_e_validar_patch(
        loja, LojaForm, loja_dados_atualizacao, dict_erros, "loja"
    )
    endereco_mudou = aplicar_e_validar_patch(
        endereco, EnderecoForm, endereco_dados_atualizacao, dict_erros, "endereco"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    try:
        if endereco_mudou:
            endereco.save()
        if loja_mudou:
            loja.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar a loja devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar a loja."
        raise RuntimeError(msg) from e
    else:
        return loja


def service_eliminar_loja(loja_id: int) -> None:
    """Elimina uma loja da base de dados pelo ID.

    Args:
        loja_id (int): ID da loja a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.

    Returns:
        bool: True se a loja foi eliminada, False se a loja não foi encontrada.
    """
    loja = _obter_loja_por_id(loja_id)
    try:
        loja.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar a loja devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar a loja."
        raise RuntimeError(msg) from e
