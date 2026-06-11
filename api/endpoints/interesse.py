from django.http import HttpRequest
from django.shortcuts import get_object_or_404
from ninja import Router

from api.schemas.interesse_schema import InteresseIn, InteresseOut
from core.models.interesse_model import InteresseModel
from core.models.loja_model import LojaModel

router = Router()


@router.get("", response=list[InteresseOut])
def listar_interesses(request: HttpRequest):
    """Lista os interesses."""
    return InteresseModel.objects.all()


@router.post("", response=InteresseOut)
def criar_interesse(request: HttpRequest, data: InteresseIn):
    """Adiciona um interesse."""
    cliente = request.user.cliente

    # Extrai dados exceto "loja"
    data_dict = data.dict(exclude={"loja"})

    # Tratar loja separadamente
    if data.loja:
        try:
            loja = LojaModel.objects.get(id=data.loja)
            data_dict["loja"] = loja
        except LojaModel.DoesNotExist:
            return 400, {"erro": "Loja não encontrada"}
    return InteresseModel.objects.create(cliente=cliente, **data_dict)


@router.delete("{interesse_id}", response={204: None})
def apagar_interesse(request: HttpRequest, interesse_id: int):
    """Elimina um interesse."""
    interesse = get_object_or_404(InteresseModel, id=interesse_id)
    interesse.delete()
    return 204, None
