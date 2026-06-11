from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import DatabaseError

from core.excecoes import ValidacaoError
from services.transacao_service import (
    _obter_transacao_por_id,
    service_criar_transacao,
    service_eliminar_transacao,
    service_obter_todas_transacoes,
)


@pytest.mark.django_db
def test_service_obter_todas_transacoes_success():
    mock_qs = MagicMock(name="QuerySet")
    with patch("services.transacao_service.TransacaoModel") as MockTransacaoModel:
        MockTransacaoModel.objects.select_related.return_value.all.return_value = (
            mock_qs
        )
        result = service_obter_todas_transacoes()
        MockTransacaoModel.objects.select_related.assert_called_once_with("utilizador")
        MockTransacaoModel.objects.select_related.return_value.all.assert_called_once()
        assert result == mock_qs


def test_service_obter_todas_transacoes_database_error():
    with patch("services.transacao_service.TransacaoModel") as MockTransacaoModel:
        MockTransacaoModel.objects.select_related.side_effect = DatabaseError(
            "DB error"
        )
        with pytest.raises(RuntimeError) as excinfo:
            service_obter_todas_transacoes()
        assert "Erro ao obter transações da base de dados." in str(excinfo.value)


def test__obter_transacao_por_id_success():
    mock_transacao = MagicMock(name="TransacaoModelInstance")
    with patch("services.transacao_service.TransacaoModel") as MockTransacaoModel:
        MockTransacaoModel.objects.select_related.return_value.get.return_value = (
            mock_transacao
        )
        result = _obter_transacao_por_id(42)
        MockTransacaoModel.objects.select_related.assert_called_once_with("utilizador")
        MockTransacaoModel.objects.select_related.return_value.get.assert_called_once_with(
            pk=42
        )
        assert result == mock_transacao


def test__obter_transacao_por_id_not_found():
    with patch("services.transacao_service.TransacaoModel") as MockTransacaoModel:
        MockTransacaoModel.DoesNotExist = Exception  # Simulate DoesNotExist exception
        MockTransacaoModel.objects.select_related.return_value.get.side_effect = (
            MockTransacaoModel.DoesNotExist
        )
        with pytest.raises(ObjectDoesNotExist) as excinfo:
            _obter_transacao_por_id(99)
        assert "Transação com ID 99 não encontrada." in str(excinfo.value)


@pytest.mark.django_db
def test_service_criar_transacao_success(mocker):
    mock_carrinho = MagicMock(name="CarrinhoModelInstance")
    mock_item1 = MagicMock(name="ItemCarrinhoModelInstance1")
    mock_item2 = MagicMock(name="ItemCarrinhoModelInstance2")
    mock_equip1 = MagicMock(name="EquipamentoModelInstance1")
    mock_equip2 = MagicMock(name="EquipamentoModelInstance2")
    mock_equip1.status = MagicMock()
    mock_equip2.status = MagicMock()
    mock_equip1.status = mocker.sentinel.CARRINHO
    mock_equip2.status = mocker.sentinel.CARRINHO
    mock_equip1.preco_final = 100
    mock_equip2.preco_final = 200
    mock_equip1.numero_exemplar = "E1"
    mock_equip2.numero_exemplar = "E2"
    mock_item1.equipamento = mock_equip1
    mock_item2.equipamento = mock_equip2

    mock_itens_qs = MagicMock(name="ItensQuerySet")
    mock_itens_qs.exists.return_value = True
    mock_itens_qs.__iter__.return_value = [mock_item1, mock_item2]

    mock_transacao = MagicMock(name="TransacaoModelInstance")
    mock_transacao.utilizador.username = "cliente1"
    mock_transacao.id = 123

    mock_empregado = MagicMock(name="EmpregadoModelInstance")
    mock_empregado.user.email = "empregado@email.com"
    mock_empregados_qs = [mock_empregado]

    mocker.patch(
        "usados.services.transacao_service.CarrinhoModel.objects.get",
        return_value=mock_carrinho,
    )
    mocker.patch(
        "usados.services.transacao_service.ItemCarrinhoModel.objects.select_related",
        return_value=mock_itens_qs,
    )
    mocker.patch(
        "usados.services.transacao_service.TransacaoModel.objects.create",
        return_value=mock_transacao,
    )
    mocker.patch(
        "usados.services.transacao_service.EquipamentoModel.EstadoEquipamento.CARRINHO",
        mocker.sentinel.CARRINHO,
    )
    mocker.patch(
        "usados.services.transacao_service.EquipamentoModel.EstadoEquipamento.VENDIDO",
        mocker.sentinel.VENDIDO,
    )
    mock_itens_qs.filter.return_value = mock_itens_qs
    mock_itens_qs.delete = MagicMock()
    mock_transacao.equipamentos.set = MagicMock()
    mock_transacao.save = MagicMock()
    mocker.patch(
        "usados.services.transacao_service.EmpregadoModel.objects.select_related",
        return_value=MagicMock(all=lambda: mock_empregados_qs),
    )
    mock_notificacao_create = mocker.patch(
        "usados.services.transacao_service.NotificacaoModel.objects.create"
    )

    result = service_criar_transacao(utilizador_id=1)

    assert result == mock_transacao
    mock_transacao.equipamentos.set.assert_called_once_with([mock_equip1, mock_equip2])
    assert mock_transacao.preco_total == 300.0
    mock_itens_qs.delete.assert_called_once()
    mock_notificacao_create.assert_called_once()
    assert mock_notificacao_create.call_args[1]["tipo_destinatario"] == "empregado"
    assert mock_notificacao_create.call_args[1]["titulo"] == "Nova Compra Efetuada"


def test_service_criar_transacao_carrinho_nao_encontrado(mocker):
    mocker.patch(
        "usados.services.transacao_service.CarrinhoModel.objects.get",
        side_effect=Exception,
    )
    with pytest.raises(ObjectDoesNotExist):
        service_criar_transacao(utilizador_id=999)


def test_service_criar_transacao_carrinho_vazio(mocker):
    mock_carrinho = MagicMock(name="CarrinhoModelInstance")
    mock_itens_qs = MagicMock(name="ItensQuerySet")
    mock_itens_qs.exists.return_value = False
    mock_itens_qs.filter.return_value = mock_itens_qs
    mocker.patch(
        "usados.services.transacao_service.CarrinhoModel.objects.get",
        return_value=mock_carrinho,
    )
    mocker.patch(
        "usados.services.transacao_service.ItemCarrinhoModel.objects.select_related",
        return_value=mock_itens_qs,
    )
    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_transacao(utilizador_id=1)
    assert "Carrinho está vazio" in str(excinfo.value)


def test_service_criar_transacao_equipamento_nao_no_carrinho(mocker):
    mock_carrinho = MagicMock(name="CarrinhoModelInstance")
    mock_item = MagicMock(name="ItemCarrinhoModelInstance")
    mock_equip = MagicMock(name="EquipamentoModelInstance")
    mock_equip.status = "OUTRO_STATUS"
    mock_equip.numero_exemplar = "E1"
    mock_item.equipamento = mock_equip
    mock_itens_qs = MagicMock(name="ItensQuerySet")
    mock_itens_qs.exists.return_value = True
    mock_itens_qs.__iter__.return_value = [mock_item]
    mock_itens_qs.filter.return_value = mock_itens_qs
    mocker.patch(
        "usados.services.transacao_service.CarrinhoModel.objects.get",
        return_value=mock_carrinho,
    )
    mocker.patch(
        "usados.services.transacao_service.ItemCarrinhoModel.objects.select_related",
        return_value=mock_itens_qs,
    )
    mocker.patch(
        "usados.services.transacao_service.EquipamentoModel.EstadoEquipamento.CARRINHO",
        "CARRINHO",
    )
    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_transacao(utilizador_id=1)
    assert "não está no carrinho" in str(excinfo.value)


def test_service_eliminar_transacao_success(mocker):
    mock_transacao = MagicMock(name="TransacaoModelInstance")
    mocker.patch(
        "usados.services.transacao_service._obter_transacao_por_id",
        return_value=mock_transacao,
    )
    mock_transacao.delete = MagicMock()
    service_eliminar_transacao(10)
    mock_transacao.delete.assert_called_once()


def test_service_eliminar_transacao_database_error(mocker):
    mock_transacao = MagicMock(name="TransacaoModelInstance")
    mock_transacao.delete.side_effect = DatabaseError("DB error")
    mocker.patch(
        "usados.services.transacao_service._obter_transacao_por_id",
        return_value=mock_transacao,
    )
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_transacao(20)
    assert "Erro ao eliminar transação da base de dados." in str(excinfo.value)
