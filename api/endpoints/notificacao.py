from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

from ninja import Router

from api.schemas.notificacao_schema import NotificacaoIn, NotificacaoOut
from core.models.notificacao_model import NotificacaoModel

router = Router()


@router.get("/", response=list[NotificacaoOut])
def listar_notificacoes(request: HttpRequest):
    """Lista notificações do utilizador atual (cliente ou empregado)."""
    return NotificacaoModel.objects.order_by("-data_criada")


@router.post("/", response={201: NotificacaoOut})
def criar_notificacao(request: HttpRequest, payload: NotificacaoIn):
    """Cria uma nova notificação (ex: sistema, para empregado ou cliente)."""
    noti = NotificacaoModel.objects.create(
        tipo_destinatario=payload.tipo_destinatario,
        destinatario_id=payload.destinatario_id,
        titulo=payload.titulo,
        mensagem=payload.mensagem,
        tipo=payload.tipo,
    )
    return 201, noti


@router.delete("/{notificacao_id}", response={200: dict, 404: dict})
def eliminar_notificacao(request, notificacao_id: int):
    """Elimina uma notificação específica do utilizador autenticado."""
    try:
        notificacao = NotificacaoModel.objects.get(
            id=notificacao_id, destinatario=request.user
        )
        notificacao.delete()
    except NotificacaoModel.DoesNotExist:
        return 404, {"erro": "Notificação não encontrada"}
    else:
        return 200, {"mensagem": "Notificação eliminada com sucesso"}
