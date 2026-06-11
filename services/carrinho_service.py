from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.models.carrinho_model import CarrinhoModel

if TYPE_CHECKING:
    from django.db.models import QuerySet


def _obter_carrinho_por_id(carrinho_id: int) -> CarrinhoModel:
    try:
        return CarrinhoModel.objects.get(pk=carrinho_id)
    except CarrinhoModel.DoesNotExist as e:
        msg = f"Não foi encontrado carrinho com o ID {carrinho_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_carrinhos() -> QuerySet[CarrinhoModel]:
    try:
        return CarrinhoModel.objects.all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os carrinhos devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_carrinho(
    dados_carrinho: dict[str, Any],
    carrinho: CarrinhoModel | None = None,
) -> CarrinhoModel:
    op = "substituir" if carrinho else "criar"
    try:
        if carrinho is None:
            carrinho = CarrinhoModel(**dados_carrinho)
        else:
            for campo, valor in dados_carrinho.items():
                setattr(carrinho, campo, valor)

        carrinho.full_clean()  # Valida os campos
        carrinho.save()

    except DjangoDBError as db_err:
        msg = f"Não foi possível {op} um carrinho devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = f"Ocorreu um erro inesperado ao {op} o carrinho."
        raise RuntimeError(msg) from e
    else:
        return carrinho


@transaction.atomic
def service_atualizar_carrinho(
    carrinho_id: int, dados_atualizacao: dict[str, Any]
) -> CarrinhoModel:
    carrinho = _obter_carrinho_por_id(carrinho_id)

    for campo, valor in dados_atualizacao.items():
        setattr(carrinho, campo, valor)

    try:
        carrinho.full_clean()
        carrinho.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar o carrinho devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar o carrinho."
        raise RuntimeError(msg) from e
    else:
        return carrinho


def service_eliminar_carrinho(carrinho_id: int) -> None:
    carrinho = _obter_carrinho_por_id(carrinho_id)
    try:
        carrinho.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar o carrinho devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o carrinho."
        raise RuntimeError(msg) from e
