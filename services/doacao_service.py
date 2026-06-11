import datetime

from django.shortcuts import get_object_or_404

from api.schemas.doacao_schema import DoacaoOut
from core.models.doacao_model import DoacaoModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.necessidade_model import NecessidadeProjetoModel
from core.models.projeto_model import ProjetoBeneficenciaModel


def listar() -> list[DoacaoOut]:
    doacoes = DoacaoModel.objects.select_related("projeto", "ficha_equipamento").all()

    resultado = []
    for d in doacoes:
        resultado.append(
            DoacaoOut(
                id=d.id,
                projeto_id=d.projeto.id,
                ficha_equipamento=d.ficha_equipamento.id
                if d.ficha_equipamento
                else None,
                tipo_texto=d.tipo_texto,
                quantidade=d.quantidade,
                data_doacao=d.data_doacao,
            )
        )
    return resultado


def atualizar_necessidade_apos_doacao(doacao: DoacaoModel):
    try:
        if doacao.ficha_equipamento:
            print("ola ", doacao)
            necessidade = NecessidadeProjetoModel.objects.get(
                projeto=doacao.projeto, ficha_equipamento=doacao.ficha_equipamento
            )
        else:
            necessidade = NecessidadeProjetoModel.objects.get(
                projeto=doacao.projeto, tipo_texto=doacao.tipo_texto
            )
            print("adeus ", doacao)
    except NecessidadeProjetoModel.DoesNotExist:
        print("talvez ", doacao)
        return

    nova_quantidade = necessidade.quantidade - doacao.quantidade
    necessidade.quantidade = max(nova_quantidade, 0)
    necessidade.save()


def criar(data: dict) -> DoacaoOut:
    projeto = get_object_or_404(ProjetoBeneficenciaModel, id=data["projeto_id"])
    ficha = None
    if data.get("ficha_equipamento"):
        ficha = get_object_or_404(FichaEquipamentoModel, id=data["ficha_equipamento"])

    if not ficha and not data.get("tipo_texto"):
        msg = "Deve fornecer ficha_equipamento_id ou tipo_texto"
        raise ValueError(msg)

    doacao = DoacaoModel.objects.create(
        projeto=projeto,
        ficha_equipamento=ficha,
        tipo_texto=data.get("tipo_texto"),
        quantidade=data["quantidade"],
        data_doacao=datetime.datetime.now(tz=datetime.UTC),
    )

    return DoacaoOut(
        id=doacao.id,
        projeto_id=doacao.projeto.id,
        ficha_equipamento=doacao.ficha_equipamento.id
        if doacao.ficha_equipamento
        else None,
        tipo_texto=doacao.tipo_texto,
        quantidade=doacao.quantidade,
        data_doacao=doacao.data_doacao,
    )


def eliminar(doacao_id: int):
    doacao = DoacaoModel.objects.filter(id=doacao_id).first()
    doacao.delete()
