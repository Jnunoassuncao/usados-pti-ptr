from django.http import HttpRequest
from ninja import Router

from api.schemas.endereco_schema import (
    EnderecoIn,
    EnderecoInPatch,
    EnderecoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.endereco_service import (
    service_listar_enderecos,
    service_criar_endereco,
    service_obter_endereco,
    service_actualizar_endereco,
    service_substituir_endereco,
    service_eliminar_endereco,
)

router = Router()


@router.get("", response={200: list[EnderecoOut], 500: ErroRespostaSchema})
def listar(request: HttpRequest):
    return 200, service_listar_enderecos()


@router.post(
    "",
    response={
        201: EnderecoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar(request: HttpRequest, payload: EnderecoIn):
    return 201, service_criar_endereco(payload.model_dump())


@router.get(
    "/{end_id}",
    response={200: EnderecoOut, 404: ErroRespostaSchema},
)
def obter(request: HttpRequest, end_id: int):
    return 200, service_obter_endereco(end_id)


@router.patch(
    "/{end_id}",
    response={
        200: EnderecoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def patch(request: HttpRequest, end_id: int, payload: EnderecoInPatch):
    return 200, service_actualizar_endereco(
        end_id, payload.model_dump(exclude_unset=True)
    )


@router.put(
    "/{end_id}",
    response={
        200: EnderecoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
    },
)
def substituir(request: HttpRequest, end_id: int, payload: EnderecoIn):
    return 200, service_substituir_endereco(end_id, payload.model_dump())


@router.delete(
    "/{end_id}",
    response={200: SucessoRespostaSchema, 404: ErroRespostaSchema},
)
def eliminar(request: HttpRequest, end_id: int):
    service_eliminar_endereco(end_id)
    return 200, {"mensagem": "Endereço eliminado com sucesso"}
