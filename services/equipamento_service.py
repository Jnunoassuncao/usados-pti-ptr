from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.equipamento_form import EquipamentoForm
from core.models.equipamento_model import EquipamentoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


def _obter_equipamento_por_id(equipamento_id: int) -> EquipamentoModel:
    """Obtém um equipamento pelo ID.

    Args:
        equipamento_id (int): ID do equipamento.

    Raises:
        ObjectDoesNotExist: Se o equipamento com o ID fornecido não for encontrado.

    Returns:
        EquipamentoModel: Objeto do equipamento encontrado.
    """
    try:
        return EquipamentoModel.objects.select_related("ficha_equipamento").get(
            pk=equipamento_id
        )
    except EquipamentoModel.DoesNotExist as e:
        msg = f"Não foi encontrado equipamento com o ID {equipamento_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_equipamentos() -> QuerySet[EquipamentoModel]:
    """Obtém todos os registos de equipamentos.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados.

    Returns:
        QuerySet[EquipamentoModel]: Uma lista com todos os equipamentos.
    """
    try:
        return EquipamentoModel.objects.select_related("ficha_equipamento").all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os equipamentos devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_equipamento(
    dados_equipamento: dict[str, Any],
    equipamento: EquipamentoModel | None,
) -> EquipamentoModel:
    """Cria um novo equipamento ou substitui um existente com os dados fornecidos.

    Args:
        dados_equipamento (dict[str, Any]): Dados do equipamento a criar ou substituir.
        equipamento (EquipamentoModel | None): Instância do equipamento se for para substituir
                                               os dados, None se for para criar um novo equipamento.

    Raises:
        RuntimeError: Se ocorrer um erro ao guardar o equipamento.
        ValidacaoError: Se os dados do equipamento não passarem na validação.

    Returns:
        EquipamentoModel: O equipamento criado ou atualizado.
    """
    equipamento_form = EquipamentoForm(dados_equipamento, instance=equipamento)
    equipamento_validado = equipamento_form.is_valid()

    op = "substituir" if equipamento else "criar"
    if equipamento_validado:
        try:
            return equipamento_form.save()
        except DjangoDBError as db_err:
            msg = f"Não foi possível {op} o equipamento devido a um erro da base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao tentar {op} o equipamento."
            raise RuntimeError(msg) from e
    else:
        raise ValidacaoError(equipamento_form.errors.get_json_data())


@transaction.atomic
def service_atualizar_equipamento(
    equipamento_id: int,
    dados_atualizacao: dict[str, Any],
) -> EquipamentoModel:
    """Atualiza um equipamento existente com novos dados.

    Args:
        equipamento_id (int): ID do equipamento a ser atualizado.
        dados_atualizacao (dict[str, Any]): Contém os campos a serem atualizados.

    Raises:
        RuntimeError: Se ocorrer um erro ao atualizar o equipamento.
        ValidacaoError: Se os dados de atualização não passarem na validação.

    Returns:
        EquipamentoModel: O objeto Equipamento atualizado.
    """
    equipamento = _obter_equipamento_por_id(equipamento_id)
    dict_erros: dict[str, dict[str, dict[str, str]]] = {}
    equipamento_mudou = aplicar_e_validar_patch(
        equipamento, EquipamentoForm, dados_atualizacao, dict_erros, "equipamento"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    try:
        if equipamento_mudou:
            equipamento.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar o equipamento devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar o equipamento."
        raise RuntimeError(msg) from e
    else:
        return equipamento


def service_eliminar_equipamento(equipamento_id: int) -> None:
    """Elimina um equipamento da base de dados pelo ID.

    Args:
        equipamento_id (int): O ID do equipamento a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.

    Returns:
        bool: True se o equipamento foi eliminado, False se o equipamento não foi encontrado.
    """
    equipamento = _obter_equipamento_por_id(equipamento_id)
    try:
        equipamento.delete()
    except DjangoDBError as db_err:
        msg = (
            "Não foi possível eliminar o equipamento devido a um erro da base de dados."
        )
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o equipamento."
        raise RuntimeError(msg) from e
