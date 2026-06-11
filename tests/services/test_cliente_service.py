from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from core.excecoes import ValidacaoError
from services.cliente_service import (
    _obter_cliente_por_id,
    service_atualizar_cliente,
    service_criar_substituir_cliente,
    service_eliminar_cliente,
    service_obter_todos_clientes,
)


@pytest.fixture
def mock_cliente_model():
    with patch("services.cliente_service.ClienteModel") as mock_model:
        yield mock_model


def test_obter_cliente_por_id_sucesso(mock_cliente_model):
    mock_cliente = MagicMock()
    mock_manager = mock_cliente_model.objects
    mock_manager.select_related.return_value.get.return_value = mock_cliente

    cliente_id = 1
    result = _obter_cliente_por_id(cliente_id)

    mock_manager.select_related.assert_called_once_with(
        "endereco_envio", "endereco_faturacao"
    )
    mock_manager.select_related.return_value.get.assert_called_once_with(pk=cliente_id)
    assert result == mock_cliente


def test_obter_cliente_por_id_nao_encontrado(mock_cliente_model):
    mock_manager = mock_cliente_model.objects
    mock_manager.select_related.return_value.get.side_effect = (
        mock_cliente_model.DoesNotExist
    )

    cliente_id = 999
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_cliente_por_id(cliente_id)

    assert f"Não foi encontrado cliente com o ID {cliente_id}." in str(excinfo.value)


def test_service_obter_todos_clientes_sucesso(mock_cliente_model):
    mock_manager = mock_cliente_model.objects
    mock_queryset = MagicMock()
    mock_manager.select_related.return_value.all.return_value = mock_queryset

    result = service_obter_todos_clientes()

    mock_manager.select_related.assert_called_once_with(
        "endereco_envio", "endereco_faturacao"
    )
    mock_manager.select_related.return_value.all.assert_called_once()
    assert result == mock_queryset


def test_service_obter_todos_clientes_db_error(mock_cliente_model):
    mock_manager = mock_cliente_model.objects
    mock_manager.select_related.side_effect = DjangoDBError("DB error")

    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_clientes()

    assert (
        "Não foi possível obter todos os clientes devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.cliente_service.ClienteForm")
@patch("services.cliente_service.EnderecoForm")
def test_service_criar_substituir_cliente_criar_sucesso(
    mock_endereco_form, mock_cliente_form
):
    mock_cliente_instance = MagicMock()
    mock_endereco_envio_instance = MagicMock()
    mock_endereco_faturacao_instance = MagicMock()

    # Mock forms and their methods
    mock_cliente_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.save.side_effect = [
        mock_endereco_envio_instance,
        mock_endereco_faturacao_instance,
    ]
    mock_cliente_form.return_value.save.return_value = mock_cliente_instance

    dados_cliente = {"nome": "Joao"}
    dados_endereco_envio = {"rua": "Rua 1"}
    dados_endereco_faturacao = {"rua": "Rua 2"}

    result = service_criar_substituir_cliente(
        dados_cliente, dados_endereco_envio, dados_endereco_faturacao, None
    )

    assert result == mock_cliente_instance
    assert mock_cliente_instance.endereco_envio == mock_endereco_envio_instance
    assert mock_cliente_instance.endereco_faturacao == mock_endereco_faturacao_instance
    mock_cliente_instance.save.assert_called_once()


@patch("services.cliente_service.ClienteForm")
@patch("services.cliente_service.EnderecoForm")
def test_service_criar_substituir_cliente_substituir_sucesso(
    mock_endereco_form, mock_cliente_form
):
    mock_cliente = MagicMock()
    mock_cliente.endereco_envio = MagicMock()
    mock_cliente.endereco_faturacao = MagicMock()
    mock_endereco_envio_instance = MagicMock()
    mock_endereco_faturacao_instance = MagicMock()

    mock_cliente_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.save.side_effect = [
        mock_endereco_envio_instance,
        mock_endereco_faturacao_instance,
    ]
    mock_cliente_form.return_value.save.return_value = mock_cliente

    dados_cliente = {"nome": "Maria"}
    dados_endereco_envio = {"rua": "Rua 3"}
    dados_endereco_faturacao = {"rua": "Rua 4"}

    result = service_criar_substituir_cliente(
        dados_cliente, dados_endereco_envio, dados_endereco_faturacao, mock_cliente
    )

    assert result == mock_cliente
    assert mock_cliente.endereco_envio == mock_endereco_envio_instance
    assert mock_cliente.endereco_faturacao == mock_endereco_faturacao_instance
    mock_cliente.save.assert_called_once()


@patch("services.cliente_service.ClienteForm")
@patch("services.cliente_service.EnderecoForm")
def test_service_criar_substituir_cliente_validacao_error(
    mock_endereco_form, mock_cliente_form
):
    mock_cliente_form.return_value.is_valid.return_value = False
    mock_endereco_form.return_value.is_valid.return_value = True

    # Mock errors
    mock_cliente_form.return_value.errors.get_json_data.return_value = {
        "nome": {"message": "erro"}
    }
    mock_endereco_form.return_value.errors.get_json_data.return_value = {}

    dados_cliente = {"nome": ""}
    dados_endereco_envio = {"rua": "Rua"}
    dados_endereco_faturacao = {"rua": "Rua"}

    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_cliente(
            dados_cliente, dados_endereco_envio, dados_endereco_faturacao, None
        )
    assert "nome" in str(excinfo.value)


@patch("services.cliente_service.ClienteForm")
@patch("services.cliente_service.EnderecoForm")
def test_service_criar_substituir_cliente_db_error(
    mock_endereco_form, mock_cliente_form
):
    mock_cliente_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.save.side_effect = [MagicMock(), MagicMock()]
    mock_cliente_form.return_value.save.side_effect = DjangoDBError("db error")

    dados_cliente = {"nome": "Joao"}
    dados_endereco_envio = {"rua": "Rua"}
    dados_endereco_faturacao = {"rua": "Rua"}

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_cliente(
            dados_cliente, dados_endereco_envio, dados_endereco_faturacao, None
        )
    assert (
        "Não foi possível criar um cliente devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.cliente_service.ClienteForm")
@patch("services.cliente_service.EnderecoForm")
def test_service_criar_substituir_cliente_unexpected_error(
    mock_endereco_form, mock_cliente_form
):
    mock_cliente_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.is_valid.return_value = True
    mock_endereco_form.return_value.save.side_effect = [MagicMock(), MagicMock()]
    mock_cliente_form.return_value.save.side_effect = Exception("unexpected")

    dados_cliente = {"nome": "Joao"}
    dados_endereco_envio = {"rua": "Rua"}
    dados_endereco_faturacao = {"rua": "Rua"}

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_cliente(
            dados_cliente, dados_endereco_envio, dados_endereco_faturacao, None
        )
    assert "Ocorreu um erro inesperado ao criar o cliente." in str(excinfo.value)


@patch("services.cliente_service.aplicar_e_validar_patch")
@patch("services.cliente_service._obter_cliente_por_id")
def test_service_atualizar_cliente_sucesso(mock_obter_cliente, mock_aplicar_patch):
    mock_cliente = MagicMock()
    mock_endereco_envio = MagicMock()
    mock_endereco_faturacao = MagicMock()
    mock_cliente.endereco_envio = mock_endereco_envio
    mock_cliente.endereco_faturacao = mock_endereco_faturacao

    mock_obter_cliente.return_value = mock_cliente
    # cliente, endereco_envio, endereco_faturacao mudam
    mock_aplicar_patch.side_effect = [True, True, True]

    dados_atualizacao = {
        "nome": "Novo Nome",
        "endereco_envio": {"rua": "Rua Nova"},
        "endereco_faturacao": {"rua": "Rua Faturacao"},
    }

    result = service_atualizar_cliente(1, dados_atualizacao)

    assert result == mock_cliente
    mock_aplicar_patch.assert_any_call(
        mock_cliente, pytest.mock.ANY, {"nome": "Novo Nome"}, {}, "cliente"
    )
    mock_aplicar_patch.assert_any_call(
        mock_endereco_envio, pytest.mock.ANY, {"rua": "Rua Nova"}, {}, "endereco_envio"
    )
    mock_aplicar_patch.assert_any_call(
        mock_endereco_faturacao,
        pytest.mock.ANY,
        {"rua": "Rua Faturacao"},
        {},
        "endereco_faturacao",
    )
    mock_endereco_envio.save.assert_called_once()
    mock_endereco_faturacao.save.assert_called_once()
    mock_cliente.save.assert_called_once()


@patch("services.cliente_service.aplicar_e_validar_patch")
@patch("services.cliente_service._obter_cliente_por_id")
def test_service_atualizar_cliente_validacao_error(
    mock_obter_cliente, mock_aplicar_patch
):
    mock_cliente = MagicMock()
    mock_cliente.endereco_envio = MagicMock()
    mock_cliente.endereco_faturacao = MagicMock()
    mock_obter_cliente.return_value = mock_cliente

    # Simula erro de validação
    def patch_side_effect(*args, **kwargs) -> bool:
        dict_erros = args[3]
        dict_erros["cliente"] = {"nome": {"message": "erro"}}
        return False

    mock_aplicar_patch.side_effect = patch_side_effect

    dados_atualizacao = {"nome": ""}

    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_cliente(1, dados_atualizacao)
    assert "cliente" in str(excinfo.value)


@patch("services.cliente_service.aplicar_e_validar_patch")
@patch("services.cliente_service._obter_cliente_por_id")
def test_service_atualizar_cliente_db_error(mock_obter_cliente, mock_aplicar_patch):
    mock_cliente = MagicMock()
    mock_endereco_envio = MagicMock()
    mock_endereco_faturacao = MagicMock()
    mock_cliente.endereco_envio = mock_endereco_envio
    mock_cliente.endereco_faturacao = mock_endereco_faturacao
    mock_obter_cliente.return_value = mock_cliente
    mock_aplicar_patch.side_effect = [True, True, True]

    # Simula erro do banco de dados ao salvar
    mock_endereco_envio.save.side_effect = DjangoDBError("db error")

    dados_atualizacao = {
        "nome": "Novo Nome",
        "endereco_envio": {"rua": "Rua Nova"},
        "endereco_faturacao": {"rua": "Rua Faturacao"},
    }

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_cliente(1, dados_atualizacao)
    assert (
        "Não foi possível atualizar o cliente devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.cliente_service.aplicar_e_validar_patch")
@patch("services.cliente_service._obter_cliente_por_id")
def test_service_atualizar_cliente_unexpected_error(
    mock_obter_cliente, mock_aplicar_patch
):
    mock_cliente = MagicMock()
    mock_endereco_envio = MagicMock()
    mock_endereco_faturacao = MagicMock()
    mock_cliente.endereco_envio = mock_endereco_envio
    mock_cliente.endereco_faturacao = mock_endereco_faturacao
    mock_obter_cliente.return_value = mock_cliente
    mock_aplicar_patch.side_effect = [True, True, True]

    # Simula erro inesperado ao salvar cliente
    mock_endereco_envio.save.side_effect = None
    mock_endereco_faturacao.save.side_effect = None
    mock_cliente.save.side_effect = Exception("unexpected")

    dados_atualizacao = {
        "nome": "Novo Nome",
        "endereco_envio": {"rua": "Rua Nova"},
        "endereco_faturacao": {"rua": "Rua Faturacao"},
    }

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_cliente(1, dados_atualizacao)
    assert "Ocorreu um erro inesperado ao cliente o empregado." in str(excinfo.value)


@patch("services.cliente_service.aplicar_e_validar_patch")
@patch("services.cliente_service._obter_cliente_por_id")
def test_service_atualizar_cliente_sem_enderecos(
    mock_obter_cliente, mock_aplicar_patch
):
    mock_cliente = MagicMock()
    mock_cliente.endereco_envio = None
    mock_cliente.endereco_faturacao = None
    mock_obter_cliente.return_value = mock_cliente
    mock_aplicar_patch.side_effect = [True]

    dados_atualizacao = {"nome": "Novo Nome"}

    result = service_atualizar_cliente(1, dados_atualizacao)
    assert result == mock_cliente
    mock_cliente.save.assert_called_once()


@patch("services.cliente_service._obter_cliente_por_id")
def test_service_eliminar_cliente_sucesso(mock_obter_cliente):
    mock_cliente = MagicMock()
    mock_obter_cliente.return_value = mock_cliente

    service_eliminar_cliente(1)

    mock_obter_cliente.assert_called_once_with(1)
    mock_cliente.delete.assert_called_once()


@patch("services.cliente_service._obter_cliente_por_id")
def test_service_eliminar_cliente_db_error(mock_obter_cliente):
    mock_cliente = MagicMock()
    mock_cliente.delete.side_effect = DjangoDBError("db error")
    mock_obter_cliente.return_value = mock_cliente

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_cliente(1)
    assert (
        "Não foi possível eliminar o cliente devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_cliente.delete.assert_called_once()


@patch("services.cliente_service._obter_cliente_por_id")
def test_service_eliminar_cliente_unexpected_error(mock_obter_cliente):
    mock_cliente = MagicMock()
    mock_cliente.delete.side_effect = Exception("unexpected")
    mock_obter_cliente.return_value = mock_cliente

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_cliente(1)
    assert "Ocorreu um erro inesperado ao eliminar o cliente." in str(excinfo.value)
    mock_cliente.delete.assert_called_once()
