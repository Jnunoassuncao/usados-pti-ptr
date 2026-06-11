from django.http import HttpRequest
from ninja import Router

from api.schemas.doacao_schema import DoacaoIn, DoacaoOut
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services import doacao_service as svc

router = Router()


@router.get(
    "",
    response={
        200: list[DoacaoOut],
        500: ErroRespostaSchema,
    },
)
def listar_doacoes(request: HttpRequest):
    try:
        doacoes = svc.listar()
    except Exception as e:
        return 500, {"erro": "Erro interno do servidor"}
    else:
        return 200, doacoes


@router.post(
    "",
    response={
        201: DoacaoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def criar_doacao(request: HttpRequest, payload: DoacaoIn):
    try:
        doacao = svc.criar(payload.model_dump())
    except ValueError as e:
        return 400, {"erro": str(e)}
    except svc.NotFoundError as e:
        return 404, {"erro": str(e)}
    else:
        return 201, doacao


@router.delete(
    "/{doacao_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def eliminar_doacao(request: HttpRequest, doacao_id: int):
    try:
        svc.eliminar(doacao_id)
    except svc.NotFoundError as e:
        return 404, {"erro": str(e)}
    else:
        return 200, {"mensagem": "Doação eliminada com sucesso"}
