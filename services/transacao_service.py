from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import DatabaseError, transaction

from core.excecoes import ValidacaoError
from core.models.carrinho_model import CarrinhoModel
from core.models.empregado_model import EmpregadoModel
from core.models.equipamento_model import EquipamentoModel
from core.models.item_carrinho_model import ItemCarrinhoModel
from core.models.notificacao_model import NotificacaoModel
from core.models.transacao_model import TransacaoModel


def service_obter_todas_transacoes() -> QuerySet[TransacaoModel]:
    try:
        return TransacaoModel.objects.select_related("utilizador").all()
    except DatabaseError as e:
        msg = "Erro ao obter transações da base de dados."
        raise RuntimeError(msg) from e


def _obter_transacao_por_id(transacao_id: int) -> TransacaoModel:
    try:
        return TransacaoModel.objects.select_related("utilizador").get(pk=transacao_id)
    except TransacaoModel.DoesNotExist as e:
        msg = f"Transação com ID {transacao_id} não encontrada."
        raise ObjectDoesNotExist(msg) from e


@transaction.atomic
def service_criar_transacao(utilizador_id: int) -> TransacaoModel:
    try:
        carrinho = CarrinhoModel.objects.get(utilizador_id=utilizador_id)

        itens = ItemCarrinhoModel.objects.select_related(
            "equipamento__ficha_equipamento"
        ).filter(carrinho=carrinho)

        if not itens.exists():
            raise ValidacaoError({"itens": {"message": "Carrinho está vazio."}})

        transacao = TransacaoModel.objects.create(utilizador_id=utilizador_id)

        equipamentos_vendidos = []
        preco_total = 0.0

        for item in itens:
            equipamento = item.equipamento

            if equipamento.status != EquipamentoModel.EstadoEquipamento.CARRINHO:
                raise ValidacaoError(
                    {
                        "equipamento": [
                            {
                                "message": f"O equipamento {equipamento.numero_exemplar} não está no carrinho."
                            }
                        ]
                    }
                )

            # Marcar como vendido
            equipamento.status = EquipamentoModel.EstadoEquipamento.VENDIDO
            equipamento.save()

            equipamentos_vendidos.append(equipamento)
            preco_total += float(equipamento.preco_final)

        transacao.equipamentos.set(equipamentos_vendidos)
        transacao.preco_total = preco_total
        transacao.save()

        itens.delete()  # Limpar o carrinho
        empregados = EmpregadoModel.objects.select_related("user").all()

        for empregado in empregados:
            try:
                print(f"Criando notificação para empregado: {empregado.email}")
                NotificacaoModel.objects.create(
                    tipo_destinatario="empregado",
                    destinatario=empregado.user,
                    titulo="Nova Compra Efetuada",
                    mensagem=f"O cliente {transacao.utilizador.username} efetuou a transação #{transacao.id}.",
                    tipo="nova_compra",
                )
                print(f"Notificação criada para {empregado.email}")
            except Exception as e:
                print(f"Erro ao criar notificação para {empregado.email}: {e}")
    except CarrinhoModel.DoesNotExist as e:
        msg = f"Não foi encontrado carrinho para o utilizador com ID {utilizador_id}."
        raise ObjectDoesNotExist(msg) from e
    else:
        return transacao


def service_eliminar_transacao(transacao_id: int) -> None:
    transacao = _obter_transacao_por_id(transacao_id)
    try:
        transacao.delete()
    except DatabaseError as e:
        msg = "Erro ao eliminar transação da base de dados."
        raise RuntimeError(msg) from e
