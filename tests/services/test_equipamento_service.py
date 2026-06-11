from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from core.excecoes import ValidacaoError
from services.equipamento_service import (
    _obter_equipamento_por_id,
    service_atualizar_equipamento,
    service_criar_substituir_equipamento,
    service_eliminar_equipamento,
    service_obter_todos_equipamentos,
)


@pytest.fixture
def mock_equipamento_model():
    with patch("services.equipamento_service.EquipamentoModel") as mock_model:
        yield mock_model


def test_obter_equipamento_por_id_sucesso(mock_equipamento_model):
    mock_obj = MagicMock()
    mock_manager = mock_equipamento_model.objects
    mock_manager.select_related.return_value.get.return_value = mock_obj

    result = _obter_equipamento_por_id(1)

    mock_manager.select_related.assert_called_once_with("ficha_equipamento")
    mock_manager.select_related.return_value.get.assert_called_once_with(pk=1)
    assert result == mock_obj


def test_obter_equipamento_por_id_nao_encontrado(mock_equipamento_model):
    mock_manager = mock_equipamento_model.objects
    mock_manager.select_related.return_value.get.side_effect = (
        mock_equipamento_model.DoesNotExist
    )

    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_equipamento_por_id(999)

    assert "Equipamento com ID 999 não encontrado." in str(excinfo.value)


def test_service_obter_todos_equipamentos_sucesso(mock_equipamento_model):
    mock_qs = MagicMock()
    mock_manager = mock_equipamento_model.objects
    mock_manager.select_related.return_value.all.return_value = mock_qs

    result = service_obter_todos_equipamentos()

    mock_manager.select_related.assert_called_once_with("ficha_equipamento")
    mock_manager.select_related.return_value.all.assert_called_once()
    assert result == mock_qs


def test_service_obter_todos_equipamentos_db_error(mock_equipamento_model):
    mock_manager = mock_equipamento_model.objects
    mock_manager.select_related.return_value.all.side_effect = DjangoDBError("db error")

    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_equipamentos()

    assert "Erro ao obter os equipamentos." in str(excinfo.value)


@patch("services.equipamento_service.EquipamentoForm")
def test_service_criar_substituir_equipamento_sucesso(
    mock_form_class, mock_equipamento_model
):
    mock_form = MagicMock()
    mock_form.is_valid.return_value = True
    mock_saved = MagicMock()
    mock_form.save.return_value = mock_saved
    mock_form_class.return_value = mock_form

    dados = {"nome": "equipamento"}
    equipamento = None

    result = service_criar_substituir_equipamento(dados, equipamento)

    mock_form_class.assert_called_once_with(dados, instance=equipamento)
    mock_form.is_valid.assert_called_once()
    mock_form.save.assert_called_once()
    assert result == mock_saved


@patch("services.equipamento_service.EquipamentoForm")
def test_service_criar_substituir_equipamento_db_error(
    mock_form_class, mock_equipamento_model
):
    mock_form = MagicMock()
    mock_form.is_valid.return_value = True
    mock_form.save.side_effect = DjangoDBError("db error")
    mock_form_class.return_value = mock_form

    dados = {"nome": "equipamento"}
    equipamento = None

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_equipamento(dados, equipamento)

    assert "Erro ao guardar o equipamento." in str(excinfo.value)


@patch("services.equipamento_service.EquipamentoForm")
def test_service_criar_substituir_equipamento_unexpected_error(
    mock_form_class, mock_equipamento_model
):
    mock_form = MagicMock()
    mock_form.is_valid.return_value = True
    mock_form.save.side_effect = Exception("unexpected")
    mock_form_class.return_value = mock_form

    dados = {"nome": "equipamento"}
    equipamento = None

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_equipamento(dados, equipamento)

    assert "Erro inesperado ao guardar o equipamento." in str(excinfo.value)


@patch("services.equipamento_service.EquipamentoForm")
def test_service_criar_substituir_equipamento_validacao_error(
    mock_form_class, mock_equipamento_model
):
    mock_form = MagicMock()
    mock_form.is_valid.return_value = False
    mock_form.errors.get_json_data.return_value = {"field": [{"message": "erro"}]}
    mock_form_class.return_value = mock_form

    dados = {"nome": "equipamento"}
    equipamento = None

    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_equipamento(dados, equipamento)

    assert "field" in str(excinfo.value)


@patch("services.equipamento_service._obter_equipamento_por_id")
@patch("services.equipamento_service.aplicar_e_validar_patch")
def test_service_atualizar_equipamento_sucesso(mock_aplicar_patch, mock_obter):
    mock_equipamento = MagicMock()
    mock_obter.return_value = mock_equipamento
    mock_aplicar_patch.return_value = True  # mudou=True

    dados = {"nome": "novo_nome"}
    result = service_atualizar_equipamento(1, dados)

    mock_obter.assert_called_once_with(1)
    mock_aplicar_patch.assert_called_once()
    mock_equipamento.save.assert_called_once()
    assert result == mock_equipamento


@patch("services.equipamento_service._obter_equipamento_por_id")
@patch("services.equipamento_service.aplicar_e_validar_patch")
def test_service_atualizar_equipamento_sem_mudanca(mock_aplicar_patch, mock_obter):
    mock_equipamento = MagicMock()
    mock_obter.return_value = mock_equipamento
    mock_aplicar_patch.return_value = False  # mudou=False

    dados = {"nome": "igual"}
    result = service_atualizar_equipamento(2, dados)

    mock_obter.assert_called_once_with(2)
    mock_aplicar_patch.assert_called_once()
    mock_equipamento.save.assert_not_called()
    assert result == mock_equipamento


@patch("services.equipamento_service._obter_equipamento_por_id")
@patch("services.equipamento_service.aplicar_e_validar_patch")
def test_service_atualizar_equipamento_validacao_error(mock_aplicar_patch, mock_obter):
    mock_equipamento = MagicMock()
    mock_obter.return_value = mock_equipamento

    def aplicar_patch_side_effect(
        equipamento, form_class, dados, dict_erros, prefix
    ) -> bool:
        dict_erros["equipamento"] = {"field": {"message": "erro"}}
        return False

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    dados = {"nome": ""}
    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_equipamento(3, dados)

    assert "equipamento" in str(excinfo.value)
    mock_equipamento.save.assert_not_called()


@patch("services.equipamento_service._obter_equipamento_por_id")
@patch("services.equipamento_service.aplicar_e_validar_patch")
def test_service_atualizar_equipamento_db_error(mock_aplicar_patch, mock_obter):
    mock_equipamento = MagicMock()
    mock_obter.return_value = mock_equipamento
    mock_aplicar_patch.return_value = True  # mudou=True
    mock_equipamento.save.side_effect = DjangoDBError("db error")

    dados = {"nome": "novo_nome"}
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_equipamento(4, dados)

    assert "Erro ao atualizar o equipamento." in str(excinfo.value)


@patch("services.equipamento_service._obter_equipamento_por_id")
def test_service_eliminar_equipamento_sucesso(mock_obter):
    mock_equipamento = MagicMock()
    mock_obter.return_value = mock_equipamento

    service_eliminar_equipamento(10)

    mock_obter.assert_called_once_with(10)
    mock_equipamento.delete.assert_called_once()


@patch("services.equipamento_service._obter_equipamento_por_id")
def test_service_eliminar_equipamento_db_error(mock_obter):
    mock_equipamento = MagicMock()
    mock_equipamento.delete.side_effect = DjangoDBError("db error")
    mock_obter.return_value = mock_equipamento

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_equipamento(20)

    assert "Erro ao eliminar o equipamento." in str(excinfo.value)
    mock_obter.assert_called_once_with(20)
    mock_equipamento.delete.assert_called_once()
