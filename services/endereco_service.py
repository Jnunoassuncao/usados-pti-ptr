from typing import Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.endereco_form import EnderecoForm
from core.models.endereco_model import EnderecoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


# ---------- helpers ----------
def _obter(end_id: int) -> EnderecoModel:
    try:
        return EnderecoModel.objects.get(pk=end_id)
    except EnderecoModel.DoesNotExist as e:
        msg = f"Endereço {end_id} não existe."
        raise ObjectDoesNotExist(msg) from e


# ---------- CRUD ----------
def service_listar_enderecos() -> list[EnderecoModel]:
    return list(EnderecoModel.objects.all())


@transaction.atomic
def service_criar_endereco(dados: dict[str, Any]) -> EnderecoModel:
    form = EnderecoForm(dados)
    if form.is_valid():
        return form.save()
    raise ValidacaoError(form.errors)


@transaction.atomic
def service_substituir_endereco(end_id: int, dados: dict[str, Any]) -> EnderecoModel:
    end = _obter(end_id)
    form = EnderecoForm(dados, instance=end)
    if form.is_valid():
        return form.save()
    raise ValidacaoError(form.errors)


@transaction.atomic
def service_actualizar_endereco(
    end_id: int, dados_patch: dict[str, Any]
) -> EnderecoModel:
    end = _obter(end_id)
    erros: dict[str, Any] = {}

    mudou = aplicar_e_validar_patch(end, EnderecoForm, dados_patch, erros, "endereco")
    if erros:
        raise ValidacaoError(erros)

    if mudou:
        end.save()
    return end


def service_obter_endereco(end_id: int) -> EnderecoModel:
    return _obter(end_id)


def service_eliminar_endereco(end_id: int) -> None:
    _obter(end_id).delete()
