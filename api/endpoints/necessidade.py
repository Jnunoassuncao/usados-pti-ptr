from django.http import HttpRequest
from ninja import Router

from api.schemas.necessidade_schema import (
    NecessidadeOut,
    NecessidadeIn,
    NecessidadeInPatch,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services import necessidade_service as svc

router = Router()


@router.get(
    "",
    response={200: list[NecessidadeOut], 500: ErroRespostaSchema},
)
def listar(request: HttpRequest):
    return 200, svc.listar()


@router.post(
    "",
    response={201: NecessidadeOut, 400: ErroValidacaoRespostaSchema},
)
def criar(request: HttpRequest, payload: NecessidadeIn):
    return 201, svc.criar(payload.model_dump())


@router.patch(
    "/{nec_id}",
    response={
        200: NecessidadeOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def actualizar(request: HttpRequest, nec_id: int, payload: NecessidadeInPatch):
    return 200, svc.patch(nec_id, payload.model_dump(exclude_unset=True))


@router.delete(
    "/{nec_id}",
    response={200: SucessoRespostaSchema, 404: ErroRespostaSchema},
)
def eliminar(request: HttpRequest, nec_id: int):
    svc.eliminar(nec_id)
    return 200, {"mensagem": "Necessidade eliminada com sucesso"}
