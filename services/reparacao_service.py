from typing import Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.models.reparacao_model import ReparacaoModel


def _obter_reparacao_por_id(reparacao_id: int) -> ReparacaoModel:
    try:
        return ReparacaoModel.objects.get(pk=reparacao_id)
    except ReparacaoModel.DoesNotExist as e:
        msg = f"Não foi encontrado reparação com o ID {reparacao_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todas_reparacoes() -> list[dict[str, Any]]:
    """Retorna todas as reparações como uma lista de dicionários contendo os dados relevantes."""
    try:
        reparacoes = ReparacaoModel.objects.select_related("cliente").all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todas as reparações devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    else:
        # Serializa as reparações para um formato adequado para exibição
        return [
            {
                "cliente": reparacao.cliente.nome_completo,
                "contacto_cliente": reparacao.cliente.contacto,
                "marca": reparacao.marca,
                "modelo": reparacao.modelo,
                "tipo": reparacao.tipo,
                "descricao_problema": reparacao.descricao_problema,
                "diagnostico": reparacao.diagnostico,
                "pecas_substituir": reparacao.pecas_substituir,
                "custo_reparacao": reparacao.custo_reparacao,
                "empregado": reparacao.empregado.nome_completo
                if reparacao.empregado
                else None,
                "loja": reparacao.loja.nome if reparacao.loja else None,
            }
            for reparacao in reparacoes
        ]


@transaction.atomic
def service_criar_substituir_reparacao(
    dados_reparacao: dict[str, Any],
    reparacao: ReparacaoModel | None = None,
) -> ReparacaoModel:
    """Cria ou substitui uma reparação no banco de dados."""
    op = "substituir" if reparacao else "criar"
    try:
        if reparacao is None:
            reparacao = ReparacaoModel(**dados_reparacao)
        else:
            for campo, valor in dados_reparacao.items():
                setattr(reparacao, campo, valor)

        reparacao.full_clean()  # Valida os campos
        reparacao.save()

    except DjangoDBError as db_err:
        msg = f"Não foi possível {op} uma reparação devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = f"Ocorreu um erro inesperado ao {op} a reparação."
        raise RuntimeError(msg) from e
    else:
        return reparacao


@transaction.atomic
def service_atualizar_reparacao(
    reparacao_id: int, dados_atualizacao: dict[str, Any]
) -> ReparacaoModel:
    reparacao = _obter_reparacao_por_id(reparacao_id)

    for campo, valor in dados_atualizacao.items():
        setattr(reparacao, campo, valor)

    try:
        reparacao.full_clean()
        reparacao.save()
    except DjangoDBError as db_err:
        msg = (
            "Não foi possível atualizar a reparação devido a um erro da base de dados."
        )
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao atualizar a reparação."
        raise RuntimeError(msg) from e
    else:
        return reparacao


def service_eliminar_reparacao(reparacao_id: int) -> None:
    reparacao = _obter_reparacao_por_id(reparacao_id)
    try:
        reparacao.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar a reparação devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar a reparação."
        raise RuntimeError(msg) from e
