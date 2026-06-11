from django.http import HttpRequest
from ninja import Router

from api.schemas.reparacao_schema import (
    ReparacaoIn,
    ReparacaoInPatch,
    ReparacaoOut,
)
from api.schemas.respostas_schema import (
    ErroRespostaSchema,
    ErroValidacaoRespostaSchema,
    SucessoRespostaSchema,
)
from services.reparacao_service import (
    _obter_reparacao_por_id,
    service_atualizar_reparacao,
    service_criar_substituir_reparacao,
    service_eliminar_reparacao,
    service_obter_todas_reparacoes,
)

router = Router()


@router.get("", response={200: list[ReparacaoOut], 500: ErroRespostaSchema})
def obter_todas_reparacoes(request: HttpRequest):
    """Devolve a lista de todas as reparações."""
    return 200, service_obter_todas_reparacoes()


@router.get(
    "{reparacao_id}",
    response={200: ReparacaoOut, 404: ErroRespostaSchema},
)
def obter_reparacao_por_id(request: HttpRequest, reparacao_id: int):
    """Devolve a reparacao com o ID especificado."""
    return 200, _obter_reparacao_por_id(reparacao_id)


@router.post(
    "",
    response={
        201: ReparacaoOut,
        400: ErroValidacaoRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def criar_reparacao(request: HttpRequest, payload: ReparacaoIn):
    """Cria uma nova reparacao."""
    reparacao = service_criar_substituir_reparacao(payload.model_dump(), None)
    return 201, reparacao


@router.put(
    "{reparacao_id}",
    response={
        200: ReparacaoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def substituir_reparacao(
    request: HttpRequest,
    reparacao_id: int,
    payload: ReparacaoIn,
):
    """Substitui completamente uma reparacao existente."""
    reparacao_existente = _obter_reparacao_por_id(reparacao_id)
    reparacao = service_criar_substituir_reparacao(
        payload.model_dump(), reparacao_existente
    )
    return 200, reparacao


@router.patch(
    "{reparacao_id}",
    response={
        200: ReparacaoOut,
        400: ErroValidacaoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def atualizar_reparacao(
    request: HttpRequest,
    reparacao_id: int,
    payload: ReparacaoInPatch,
):
    """Atualiza parcialmente uma reparacao."""
    dados_atualizacao = payload.model_dump(exclude_unset=True)

    if not dados_atualizacao:
        msg = "Campo desconhecido ou nenhum campo fornecido."
        raise RuntimeError(msg)

    return 200, service_atualizar_reparacao(reparacao_id, dados_atualizacao)


@router.delete(
    "{reparacao_id}",
    response={
        200: SucessoRespostaSchema,
        404: ErroRespostaSchema,
        500: ErroRespostaSchema,
    },
)
def eliminar_reparacao(request: HttpRequest, reparacao_id: int):
    """Elimina a reparacao com o ID especificado."""
    service_eliminar_reparacao(reparacao_id)
    return 200, {"mensagem": "Reparacao eliminada com sucesso"}
