from django.shortcuts import get_object_or_404
from ninja import Router

from api.schemas.favorito_schema import FavoritoIn, FavoritoOut
from core.models.favorito_model import FavoritoModel
from services.equipamento_service import _obter_equipamento_por_id

router = Router()


@router.get("", response=list[FavoritoOut])
def listar_favoritos(request):
    """Lista os favoritos."""
    return FavoritoModel.objects.all()


@router.post("", response=FavoritoOut)
def criar_favorito(request, data: FavoritoIn):
    """Adiciona um favorito."""
    if not request.user.is_authenticated:
        return 401, {"erro": "Utilizador não autenticado"}

    cliente = request.user.cliente
    equipamento = _obter_equipamento_por_id(data.equipamento_id)

    return FavoritoModel.objects.create(cliente=cliente, equipamento=equipamento)


@router.delete("/{favorito_id}", response={204: None})
def remover_favorito(request, favorito_id: int):
    """Remove um favorito."""
    favorito = get_object_or_404(FavoritoModel, id=favorito_id)
    favorito.delete()
    return 204, None
