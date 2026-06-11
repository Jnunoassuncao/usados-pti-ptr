from django.http import HttpRequest
from ninja import Router

from api.schemas.venda_schema import VendaIn, VendaOut
from core.models.cliente_model import ClienteModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.venda_model import VendaModel

router = Router()


@router.get("/", response=list[VendaOut])
def listar_vendas(request: HttpRequest):
    """Lista todas as propostas de venda."""
    return VendaModel.objects.select_related(
        "ficha_equipamento", "avaliado_por"
    ).order_by("-data_submissao")


@router.post("/", response={201: VendaOut, 400: dict})
def criar_venda(request: HttpRequest, payload: VendaIn):
    """Cria uma nova proposta de venda (manual ou com ficha)."""
    if not payload.ficha_equipamento_id:
        campos_obrigatorios = [
            payload.marca,
            payload.modelo,
            payload.tipo,
            payload.imagem_upload,
        ]
        if not all(campos_obrigatorios):
            return 400, {
                "erro": "Se não for usada uma ficha, é obrigatório preencher marca, modelo, tipo e imagem."
            }

    ficha = None
    if payload.ficha_equipamento_id:
        try:
            ficha = FichaEquipamentoModel.objects.get(id=payload.ficha_equipamento_id)
        except FichaEquipamentoModel.DoesNotExist:
            return 400, {"erro": "Ficha de equipamento não encontrada."}

    try:
        cliente = ClienteModel.objects.get(auth0_id=payload.submetido_por.auth0_id)
    except ClienteModel.DoesNotExist:
        return 400, {"erro": "Cliente não encontrado."}

    venda = VendaModel.objects.create(
        ficha_equipamento=ficha,
        marca=(payload.marca or ficha.marca) if ficha else payload.marca,
        modelo=(payload.modelo or ficha.modelo) if ficha else payload.modelo,
        tipo=(payload.tipo or ficha.tipo) if ficha else payload.tipo,
        ano_lancamento=(payload.ano_lancamento or ficha.ano_lancamento)
        if ficha
        else payload.ano_lancamento,
        estado_conservacao=payload.estado_conservacao,
        preco_pretendido=payload.preco_pretendido,
        imagem_upload=payload.imagem_upload if payload.origem_manual else None,
        origem_manual=payload.origem_manual,
        submetido_por=cliente,  # <<< aqui está a correção
    )

    return 201, venda


@router.delete("/{venda_id}", response={204: None, 404: dict})
def apagar_venda(request: HttpRequest, venda_id: int):
    """Remove uma proposta de venda."""
    try:
        venda = VendaModel.objects.get(id=venda_id)
        venda.delete()
    except VendaModel.DoesNotExist:
        return 404, {"erro": "Venda não encontrada."}
    else:
        return 204, None
