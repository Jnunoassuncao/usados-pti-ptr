from __future__ import annotations

from typing import Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.necessidade_form import NecessidadeProjetoForm
from core.models.necessidade_model import NecessidadeProjetoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


# ---------- helpers ----------
def _obter(nec_id: int) -> NecessidadeProjetoModel:
    try:
        return NecessidadeProjetoModel.objects.select_related("projeto").get(pk=nec_id)
    except NecessidadeProjetoModel.DoesNotExist as e:
        msg = f"Necessidade {nec_id} não existe."
        raise ObjectDoesNotExist(msg) from e


def listar() -> list[NecessidadeProjetoModel]:
    """Devolve todas as necessidades registadas."""
    # Pode deixar select_related("projeto") se precisar para alguma lógica,
    # mas no retorno não vai expor o projeto.
    return list(NecessidadeProjetoModel.objects.all())


@transaction.atomic
def criar(dados: dict[str, Any]) -> NecessidadeProjetoModel:
    proj_id = dados.pop("projeto_id", None)
    if proj_id is None:
        raise ValidacaoError({"projeto_id": ["Campo obrigatório"]})

    dados["projeto"] = proj_id

    print("DADOS QUE VÃO PARA O FORM:", dados)  # Debug aqui

    form = NecessidadeProjetoForm(dados)
    if not form.is_valid():
        raise ValidacaoError(form.errors)

    return form.save()


@transaction.atomic
def patch(nec_id: int, dados: dict[str, Any]) -> NecessidadeProjetoModel:
    nec = _obter(nec_id)
    erros: dict[str, Any] = {}

    mudou = aplicar_e_validar_patch(
        nec, NecessidadeProjetoForm, dados, erros, "necessidade"
    )

    if erros:
        raise ValidacaoError(erros)

    if mudou:
        nec.save()
    return nec


@transaction.atomic
def eliminar(nec_id: int) -> None:
    _obter(nec_id).delete()
