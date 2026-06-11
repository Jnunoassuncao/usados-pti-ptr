from django.http import HttpRequest
from ninja import Router

from api.schemas.organizacao_schema import (
    OrganizacaoOut,
    OrganizacaoIn,
    OrganizacaoInPatch,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.organizacao_service import (
    service_criar_organizacao,
    service_listar_organizacoes,
    service_obter_organizacao,
    service_actualizar_organizacao,
    service_substituir_organizacao,
    service_remover_organizacao,
)

router = Router()


@router.get("", response={200: list[OrganizacaoOut], 500: ErroRespostaSchema})
def listar(request: HttpRequest):
    return 200, service_listar_organizacoes()


@router.post(
    "",
    response={
        201: OrganizacaoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar(request: HttpRequest, payload: OrganizacaoIn):
    return 201, service_criar_organizacao(payload)


@router.get("/{org_id}", response={200: OrganizacaoOut, 404: ErroRespostaSchema})
def obter(request: HttpRequest, org_id: int):
    return 200, service_obter_organizacao(org_id)


@router.patch(
    "/{org_id}",
    response={
        200: OrganizacaoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def patch(request: HttpRequest, org_id: int, payload: OrganizacaoInPatch):
    return 200, service_actualizar_organizacao(org_id, payload)


@router.put(
    "/{org_id}",
    response={
        200: OrganizacaoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def substituir(request: HttpRequest, org_id: int, payload: OrganizacaoIn):
    return 200, service_substituir_organizacao(org_id, payload)


@router.delete(
    "/{org_id}", response={200: SucessoRespostaSchema, 404: ErroRespostaSchema}
)
def eliminar(request: HttpRequest, org_id: int):
    service_remover_organizacao(org_id)
    return 200, {"mensagem": "Organização eliminada com sucesso"}
