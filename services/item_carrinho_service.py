from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.item_carrinho_form import ItemCarrinhoForm
from core.models.item_carrinho_model import ItemCarrinhoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch

if TYPE_CHECKING:
    from django.db.models import QuerySet


def _obter_item_por_id(item_id: int) -> ItemCarrinhoModel:
    try:
        item = ItemCarrinhoModel.objects.get(pk=item_id)

    except ItemCarrinhoModel.DoesNotExist as e:
        msg = f"Ficha com ID {item_id} não encontrada."
        raise ObjectDoesNotExist(msg) from e
    else:
        return item


def service_obter_todos_itens() -> QuerySet[ItemCarrinhoModel]:
    try:
        return ItemCarrinhoModel.objects.all()
    except DjangoDBError as db_err:
        msg = "Erro ao obter fichas de equipamento."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_item(
    dados_item: dict[str, Any],
    item: ItemCarrinhoModel | None,
) -> ItemCarrinhoModel:
    form = ItemCarrinhoForm(dados_item, instance=item)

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
def service_atualizar_item(
    item_id: int, dados_atualizacao: dict[str, Any]
) -> ItemCarrinhoModel:
    item = _obter_item_por_id(item_id)
    dict_erros: dict[str, dict[str, dict[str, str]]] = {}

    mudou = aplicar_e_validar_patch(
        item, ItemCarrinhoForm, dados_atualizacao, dict_erros, "item"
    )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    if mudou:
        try:
            item.save()
        except DjangoDBError as db_err:
            msg = "Erro ao atualizar a ficha."
            raise RuntimeError(msg) from db_err

    return item


def service_eliminar_item(item_id: int) -> None:
    item = _obter_item_por_id(item_id)
    try:
        item.delete()
    except DjangoDBError as db_err:
        msg = "Erro ao eliminar a ficha."
        raise RuntimeError(msg) from db_err
