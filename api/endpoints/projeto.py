from django.http import HttpRequest
from ninja import Router

from api.schemas.projeto_schema import (
    ProjetoIn,
    ProjetoInPatch,
    ProjetoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services import projeto_service as svc

router = Router()


# ---------- LIST ----------
@router.get(
    "",
    response={200: list[ProjetoOut], 500: ErroRespostaSchema},
)
def listar(request: HttpRequest):
    return 200, svc.listar()


# ---------- CREATE ----------
@router.post(
    "",
    response={201: ProjetoOut, 400: ErroValidacaoRespostaSchema},
)
def criar(request: HttpRequest, payload: ProjetoIn):
    return 201, svc.criar_com_necessidades(payload.model_dump())


# ---------- GET ----------
@router.get(
    "/{proj_id}",
    response={200: ProjetoOut, 404: ErroRespostaSchema},
)
def obter(request: HttpRequest, proj_id: int):
    return 200, svc._obter(proj_id)  # _obter já faz select_related+prefetch


# ---------- PATCH ----------
@router.patch(
    "/{proj_id}",
    response={
        200: ProjetoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def actualizar(request: HttpRequest, proj_id: int, payload: ProjetoInPatch):
    return 200, svc.patch(proj_id, payload.model_dump(exclude_unset=True))


# ---------- DELETE ----------
@router.delete(
    "/{proj_id}",
    response={200: SucessoRespostaSchema, 404: ErroRespostaSchema},
)
def eliminar(request: HttpRequest, proj_id: int):
    svc.eliminar(proj_id)
    return 200, {"mensagem": "Projecto eliminado com sucesso"}
