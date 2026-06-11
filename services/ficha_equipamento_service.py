from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.ficha_equipamento_form import FichaEquipamentoForm
from core.models.ficha_equipamento_model import FichaEquipamentoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch

if TYPE_CHECKING:
    from django.db.models import QuerySet


def _obter_ficha_por_id(ficha_id: int) -> FichaEquipamentoModel:
    try:
        ficha = FichaEquipamentoModel.objects.get(pk=ficha_id)

    except FichaEquipamentoModel.DoesNotExist as e:
        msg = f"Ficha com ID {ficha_id} não encontrada."
        raise ObjectDoesNotExist(msg) from e
    else:
        return ficha


def service_obter_todas_fichas() -> QuerySet[FichaEquipamentoModel]:
    try:
        fichas = FichaEquipamentoModel.objects.all()
    except DjangoDBError as db_err:
        msg = "Erro ao obter fichas de equipamento."
        raise RuntimeError(msg) from db_err
    else:
        return fichas


@transaction.atomic
def service_criar_substituir_ficha(
    dados_ficha: dict[str, Any],
    ficha: FichaEquipamentoModel | None,
) -> FichaEquipamentoModel:
    form = FichaEquipamentoForm(dados_ficha, instance=ficha)

    if form.is_valid():
        try:
            return form.save()
        except DjangoDBError as db_err:
            msg = "Erro ao guardar a ficha na base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = "Erro inesperado ao guardar a ficha."
            raise RuntimeError(msg) from e
    else:
        raise ValidacaoError(form.errors.get_json_data())


@transaction.atomic
def service_atualizar_ficha(
    ficha_id: int, dados_atualizacao: dict[str, Any]
) -> FichaEquipamentoModel:
    ficha = _obter_ficha_por_id(ficha_id)
    dict_erros: dict[str, dict[str, dict[str, str]]] = {}

    mudou = aplicar_e_validar_patch(
        ficha, FichaEquipamentoForm, dados_atualizacao, dict_erros, "ficha"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    if mudou:
        try:
            ficha.save()
        except DjangoDBError as db_err:
            msg = "Erro ao atualizar a ficha."
            raise RuntimeError(msg) from db_err

    return ficha


def service_eliminar_ficha(ficha_id: int) -> None:
    ficha = _obter_ficha_por_id(ficha_id)
    try:
        ficha.delete()
    except DjangoDBError as db_err:
        msg = "Erro ao eliminar a ficha."
        raise RuntimeError(msg) from db_err
