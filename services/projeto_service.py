from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Iterable

from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.necessidade_form import NecessidadeProjetoForm
from core.forms.projeto_form import ProjetoBeneficenciaForm
from core.models.organizacao_model import OrganizacaoModel
from core.models.projeto_model import ProjetoBeneficenciaModel
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


# ---------- helpers ----------
def _obter(proj_id: int) -> ProjetoBeneficenciaModel:
    try:
        return (
            ProjetoBeneficenciaModel.objects.select_related("organizacao")
            .prefetch_related("necessidades")
            .get(pk=proj_id)
        )
    except ProjetoBeneficenciaModel.DoesNotExist as e:
        msg = f"Projecto {proj_id} não existe."
        raise ObjectDoesNotExist(msg) from e


def listar() -> list[ProjetoBeneficenciaModel]:
    return list(
        ProjetoBeneficenciaModel.objects.select_related("organizacao")
        .prefetch_related("necessidades")
        .all()
    )


# ---------- CREATE ----------
@transaction.atomic
def criar_com_necessidades(payload_dict: dict[str, Any]) -> ProjetoBeneficenciaModel:
    """Cria um projecto de beneficência com necessidades.

    Recebe o resultado de `ProjetoIn.model_dump()`:
    {
      "organizacao_id": 2,
      "nome": "...",
      ...
      "necessidades": [...]
    }.
    """
    necessidades_raw: list[dict[str, Any]] = payload_dict.pop("necessidades", [])

    # ---------- valida / obtém a organização ----------
    org_id = payload_dict.pop("organizacao_id")  # <- vem do schema
    try:
        organizacao = OrganizacaoModel.objects.get(pk=org_id)
    except OrganizacaoModel.DoesNotExist:
        raise ValidacaoError({"organizacao_id": ["Organização não existe"]})

    # injecta a FK no dicionário que vai para o ModelForm
    payload_dict["organizacao"] = organizacao.id

    # ---------- valida o projecto ----------
    proj_form = ProjetoBeneficenciaForm(payload_dict)
    if not proj_form.is_valid():
        raise ValidacaoError(proj_form.errors)

    proj = proj_form.save()

    # ---------- cria necessidades (se houver) ----------
    _criar_lote_necessidades(proj, necessidades_raw)

    # devolve objecto fresco com related-objects carregados
    return _obter(proj.id)


# ---------- util (criar lote de necessidades) ----------
def _criar_lote_necessidades(
    proj: ProjetoBeneficenciaModel, lista: Iterable[dict[str, Any]]
) -> None:
    erros: dict[str, Any] = {}
    for idx, nec_dados in enumerate(lista, 1):
        nec_dados["projeto"] = proj.id
        form = NecessidadeProjetoForm(nec_dados)
        if form.is_valid():
            form.save()
        else:
            erros[f"linha_{idx}"] = form.errors
    if erros:
        raise ValidacaoError(erros)


@transaction.atomic
def patch(proj_id: int, dados: dict[str, Any]) -> ProjetoBeneficenciaModel:
    """Actualização parcial - não trata lista de necessidades (usar endpoint de Necessidades).

    Permite alterar *estado* apenas para “concluido”.
    """
    proj = _obter(proj_id)
    dados.pop("necessidades", None)  # segurança: ignore se veio por engano

    # ---------- regra de negócio: estado só pode mudar ACTIVO → CONCLUIDO
    novo_estado = dados.get("estado")
    if novo_estado and novo_estado not in ProjetoBeneficenciaModel.Estado.values:
        raise ValidacaoError({"estado": "Valor de estado inválido."})

    erros: dict[str, Any] = {}
    mudou = aplicar_e_validar_patch(
        proj, ProjetoBeneficenciaForm, dados, erros, "projeto"
    )

    if erros:
        raise ValidacaoError(erros)
    if mudou:
        proj.save()
    return _obter(proj_id)


@transaction.atomic
def eliminar(proj_id: int) -> None:
    _obter(proj_id).delete()


# ---------- utilidade extra (cron) ----------
def marcar_concluidos_automatico() -> None:
    """Deve ser chamado diariamente por um cron/management-command.

    Marca como CONCLUIDO todos os projectos cuja data_limite já passou.
    """
    hoje = datetime.datetime.now(tz=datetime.UTC).date()
    (
        ProjetoBeneficenciaModel.objects.filter(
            data_limite__lt=hoje, estado=ProjetoBeneficenciaModel.Estado.ACTIVO
        ).update(estado=ProjetoBeneficenciaModel.Estado.CONCLUIDO)
    )
