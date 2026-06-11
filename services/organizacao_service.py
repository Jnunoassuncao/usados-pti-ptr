from __future__ import annotations
from typing import Any

from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from core.excecoes import ValidacaoError
from core.forms.endereco_form import EnderecoForm
from core.forms.organizacao_form import OrganizacaoForm
from core.models.organizacao_model import OrganizacaoModel
from core.models.endereco_model import EnderecoModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


# ---------- helpers ----------
def _obter(org_id: int) -> OrganizacaoModel:
    try:
        return OrganizacaoModel.objects.select_related("endereco").get(pk=org_id)
    except OrganizacaoModel.DoesNotExist as e:
        raise ObjectDoesNotExist(f"Organização {org_id} não existe.") from e


# ---------- API-style wrappers ----------
def service_listar_organizacoes() -> list[OrganizacaoModel]:
    return list(OrganizacaoModel.objects.select_related("endereco").all())


@transaction.atomic
def service_criar_organizacao(payload) -> OrganizacaoModel:
    dados = payload.model_dump()

    endereco_id = dados.pop("endereco", None)  # pega se existir, senão None

    endereco = None
    if endereco_id is not None:
        try:
            endereco = EnderecoModel.objects.get(pk=endereco_id)
        except EnderecoModel.DoesNotExist:
            raise ValidacaoError({"endereco": ["Endereço não existe"]})

    org_form = OrganizacaoForm(dados)
    org = org_form.save(commit=False)
    if endereco is not None:
        org.endereco = endereco
    org.save()
    return org


@transaction.atomic
def service_substituir_organizacao(org_id: int, payload) -> OrganizacaoModel:
    dados = payload.model_dump()
    endereco_id = dados.pop("endereco", None)
    return _substituir(org_id, dados, endereco_id)


@transaction.atomic
def service_actualizar_organizacao(org_id: int, payload) -> OrganizacaoModel:
    """
    PATCH – payload já vem só com campos a alterar (`exclude_unset=True` no router)
    """
    dados = payload.model_dump(exclude_unset=True)
    return _patch(org_id, dados)


def service_obter_organizacao(org_id: int) -> OrganizacaoModel:
    return _obter(org_id)


def service_remover_organizacao(org_id: int) -> None:
    _obter(org_id).delete()


def _substituir(
    org_id: int, dados_org: dict[str, Any], endereco_id: int | None
) -> OrganizacaoModel:
    org = _obter(org_id)

    endereco = None
    if endereco_id is not None:
        try:
            endereco = EnderecoModel.objects.get(pk=endereco_id)
        except EnderecoModel.DoesNotExist:
            raise ValidacaoError({"endereco": ["Endereço não existe"]})

    org_form = OrganizacaoForm(dados_org, instance=org)

    if not org_form.is_valid():
        raise ValidacaoError(org_form.errors)

    novo_org = org_form.save(commit=False)
    novo_org.endereco = endereco  # pode ser None (remove o endereço)
    novo_org.save()
    return novo_org


def _patch(org_id: int, dados: dict[str, Any]) -> OrganizacaoModel:
    org = _obter(org_id)

    endereco_id = dados.pop("endereco", None)
    erros: dict[str, Any] = {}

    mudou_org = aplicar_e_validar_patch(
        org, OrganizacaoForm, dados, erros, "organizacao"
    )

    if endereco_id is not None:
        try:
            endereco = EnderecoModel.objects.get(pk=endereco_id)
            org.endereco = endereco
            mudou_org = True
        except EnderecoModel.DoesNotExist:
            erros["endereco"] = ["Endereço não existe"]

    if erros:
        raise ValidacaoError(erros)
    if mudou_org:
        org.save()
    return org
