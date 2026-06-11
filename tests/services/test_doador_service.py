from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist

from core.excecoes import ValidacaoError
from services.doador_service import (
    _obter_doador_por_id,
    service_atualizar_doador,
    service_criar_substituir_doador,
    service_eliminar_doador,
    service_obter_todos_doadores,
)
from django.db import Error as DjangoDBError


@pytest.fixture
def mock_doador():
    mock = MagicMock()
    mock.id = 1
    mock.nome = "João"
    return mock


@patch("services.doador_service.DoadorModel")
def test_obter_doador_por_id_sucesso(mock_DoadorModel, mock_doador):
    # Arrange
    mock_manager = MagicMock()
    mock_manager.select_related.return_value.get.return_value = mock_doador
    mock_DoadorModel.objects = mock_manager

    # Act
    result = _obter_doador_por_id(1)

    # Assert
    mock_manager.select_related.assert_called_once_with("endereco")
    mock_manager.select_related.return_value.get.assert_called_once_with(pk=1)
    assert result == mock_doador


@patch("services.doador_service.DoadorModel")
def test_obter_doador_por_id_nao_encontrado(mock_DoadorModel):
    # Arrange
    mock_manager = MagicMock()
    mock_manager.select_related.return_value.get.side_effect = (
        mock_DoadorModel.DoesNotExist
    )
    mock_DoadorModel.objects = mock_manager

    # Act & Assert
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_doador_por_id(999)
    assert "Não foi encontrado doador com o ID 999." in str(excinfo.value)


@patch("services.doador_service.DoadorModel")
def test_service_obter_todos_doadores_sucesso(mock_DoadorModel):
    # Arrange
    mock_manager = MagicMock()
    mock_queryset = MagicMock()
    mock_manager.select_related.return_value.all.return_value = mock_queryset
    mock_DoadorModel.objects = mock_manager

    # Act
    result = service_obter_todos_doadores()

    # Assert
    mock_manager.select_related.assert_called_once_with("endereco")
    mock_manager.select_related.return_value.all.assert_called_once()
    assert result == mock_queryset


@patch("services.doador_service.DoadorModel")
def test_service_obter_todos_doadores_db_error(mock_DoadorModel):
    # Arrange
    mock_manager = MagicMock()
    mock_manager.select_related.return_value.all.side_effect = DjangoDBError("DB error")
    mock_DoadorModel.objects = mock_manager

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_doadores()
    assert (
        "Não foi possível obter todos os doadores devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.doador_service.DoadorForm")
@patch("services.doador_service.EnderecoForm")
def test_service_criar_substituir_doador_criar_sucesso(
    mock_EnderecoForm, mock_DoadorForm
):
    # Arrange
    dados_doador = {"nome": "João"}
    dados_endereco = {"rua": "Rua A"}
    doador = None

    mock_doador_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_DoadorForm.return_value = mock_doador_form
    mock_EnderecoForm.return_value = mock_endereco_form

    mock_doador_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_novo_endereco = MagicMock()
    mock_endereco_form.save.return_value = mock_novo_endereco

    mock_novo_doador = MagicMock()
    mock_doador_form.save.return_value = mock_novo_doador

    # Act
    result = service_criar_substituir_doador(dados_doador, dados_endereco, doador)

    # Assert
    mock_DoadorForm.assert_called_once_with(dados_doador, instance=None)
    mock_EnderecoForm.assert_called_once_with(dados_endereco, instance=None)
    mock_endereco_form.save.assert_called_once_with(commit=True)
    mock_doador_form.save.assert_called_once_with(commit=False)
    assert mock_novo_doador.endereco == mock_novo_endereco
    mock_novo_doador.save.assert_called_once()
    assert result == mock_novo_doador


@patch("services.doador_service.DoadorForm")
@patch("services.doador_service.EnderecoForm")
def test_service_criar_substituir_doador_substituir_sucesso(
    mock_EnderecoForm, mock_DoadorForm
):
    # Arrange
    dados_doador = {"nome": "Maria"}
    dados_endereco = {"rua": "Rua B"}
    doador = MagicMock()
    doador.endereco = MagicMock()

    mock_doador_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_DoadorForm.return_value = mock_doador_form
    mock_EnderecoForm.return_value = mock_endereco_form

    mock_doador_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_novo_endereco = MagicMock()
    mock_endereco_form.save.return_value = mock_novo_endereco

    mock_novo_doador = MagicMock()
    mock_doador_form.save.return_value = mock_novo_doador

    # Act
    result = service_criar_substituir_doador(dados_doador, dados_endereco, doador)

    # Assert
    mock_DoadorForm.assert_called_once_with(dados_doador, instance=doador)
    mock_EnderecoForm.assert_called_once_with(dados_endereco, instance=doador.endereco)
    mock_endereco_form.save.assert_called_once_with(commit=True)
    mock_doador_form.save.assert_called_once_with(commit=False)
    assert mock_novo_doador.endereco == mock_novo_endereco
    mock_novo_doador.save.assert_called_once()
    assert result == mock_novo_doador


@patch("services.doador_service.DoadorForm")
@patch("services.doador_service.EnderecoForm")
def test_service_criar_substituir_doador_validacao_error(
    mock_EnderecoForm, mock_DoadorForm
):
    # Arrange
    dados_doador = {"nome": ""}
    dados_endereco = {"rua": ""}
    doador = None

    mock_doador_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_DoadorForm.return_value = mock_doador_form
    mock_EnderecoForm.return_value = mock_endereco_form

    mock_doador_form.is_valid.return_value = False
    mock_endereco_form.is_valid.return_value = False

    mock_doador_form.errors.get_json_data.return_value = {"nome": {"error": "required"}}
    mock_endereco_form.errors.get_json_data.return_value = {
        "rua": {"error": "required"}
    }

    # Act & Assert
    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_doador(dados_doador, dados_endereco, doador)
    assert "nome" in str(excinfo.value)
    assert "rua" in str(excinfo.value)


@patch("services.doador_service.DoadorForm")
@patch("services.doador_service.EnderecoForm")
def test_service_criar_substituir_doador_db_error(mock_EnderecoForm, mock_DoadorForm):
    # Arrange
    dados_doador = {"nome": "João"}
    dados_endereco = {"rua": "Rua A"}
    doador = None

    mock_doador_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_DoadorForm.return_value = mock_doador_form
    mock_EnderecoForm.return_value = mock_endereco_form

    mock_doador_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_endereco_form.save.return_value = MagicMock()
    mock_doador_form.save.side_effect = service_criar_substituir_doador.__globals__[
        "DjangoDBError"
    ]("DB error")

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_doador(dados_doador, dados_endereco, doador)
    assert "Não foi possível criar um doador devido a um erro da base de dados." in str(
        excinfo.value
    )


@patch("services.doador_service.DoadorForm")
@patch("services.doador_service.EnderecoForm")
def test_service_criar_substituir_doador_unexpected_error(
    mock_EnderecoForm, mock_DoadorForm
):
    # Arrange
    dados_doador = {"nome": "João"}
    dados_endereco = {"rua": "Rua A"}
    doador = None

    mock_doador_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_DoadorForm.return_value = mock_doador_form
    mock_EnderecoForm.return_value = mock_endereco_form

    mock_doador_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_endereco_form.save.return_value = MagicMock()
    mock_doador_form.save.side_effect = Exception("Unexpected error")

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_doador(dados_doador, dados_endereco, doador)
    assert "Ocorreu um erro inesperado ao criar o doador." in str(excinfo.value)


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_sucesso(mock_obter_doador, mock_aplicar_patch):
    # Arrange
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    # Simula que ambos mudaram e não há erros
    mock_aplicar_patch.side_effect = [True, True]

    dados_atualizacao = {"nome": "Novo Nome", "endereco": {"rua": "Nova Rua"}}

    # Act
    result = service_atualizar_doador(1, dados_atualizacao)

    # Assert
    mock_obter_doador.assert_called_once_with(1)
    assert mock_aplicar_patch.call_count == 2
    mock_endereco.save.assert_called_once()
    mock_doador.save.assert_called_once()
    assert result == mock_doador


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_somente_doador_salvo(
    mock_obter_doador, mock_aplicar_patch
):
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    # Apenas doador mudou
    mock_aplicar_patch.side_effect = [True, False]

    dados_atualizacao = {"nome": "Novo Nome"}

    result = service_atualizar_doador(2, dados_atualizacao)

    mock_endereco.save.assert_not_called()
    mock_doador.save.assert_called_once()
    assert result == mock_doador


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_somente_endereco_salvo(
    mock_obter_doador, mock_aplicar_patch
):
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    # Apenas endereço mudou
    mock_aplicar_patch.side_effect = [False, True]

    dados_atualizacao = {"endereco": {"rua": "Nova Rua"}}

    result = service_atualizar_doador(3, dados_atualizacao)

    mock_endereco.save.assert_called_once()
    mock_doador.save.assert_not_called()
    assert result == mock_doador


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_nada_mudou(mock_obter_doador, mock_aplicar_patch):
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    # Nada mudou
    mock_aplicar_patch.side_effect = [False, False]

    dados_atualizacao = {}

    result = service_atualizar_doador(4, dados_atualizacao)

    mock_endereco.save.assert_not_called()
    mock_doador.save.assert_not_called()
    assert result == mock_doador


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_validacao_error(
    mock_obter_doador, mock_aplicar_patch
):
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    # Simula erro de validação
    def aplicar_patch_side_effect(*args, **kwargs):
        dict_erros = args[3]
        dict_erros["doador"] = {"nome": {"error": "required"}}
        return False

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    dados_atualizacao = {"nome": ""}

    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_doador(5, dados_atualizacao)
    assert "doador" in str(excinfo.value)


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_db_error(mock_obter_doador, mock_aplicar_patch):
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    mock_aplicar_patch.side_effect = [True, True]
    mock_endereco.save.side_effect = DjangoDBError("DB error")

    dados_atualizacao = {"nome": "Novo Nome", "endereco": {"rua": "Nova Rua"}}

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_doador(6, dados_atualizacao)
    assert (
        "Não foi possível atualizar o doador devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.doador_service.aplicar_e_validar_patch")
@patch("services.doador_service._obter_doador_por_id")
def test_service_atualizar_doador_unexpected_error(
    mock_obter_doador, mock_aplicar_patch
):
    mock_doador = MagicMock()
    mock_endereco = MagicMock()
    mock_doador.endereco = mock_endereco
    mock_obter_doador.return_value = mock_doador

    mock_aplicar_patch.side_effect = [True, True]
    mock_endereco.save.side_effect = Exception("Unexpected error")

    dados_atualizacao = {"nome": "Novo Nome", "endereco": {"rua": "Nova Rua"}}

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_doador(7, dados_atualizacao)
    assert "Ocorreu um erro inesperado ao atualizar o doador." in str(excinfo.value)


@patch("services.doador_service._obter_doador_por_id")
def test_service_eliminar_doador_sucesso(mock_obter_doador):
    mock_doador = MagicMock()
    mock_obter_doador.return_value = mock_doador

    service_eliminar_doador(1)

    mock_obter_doador.assert_called_once_with(1)
    mock_doador.delete.assert_called_once()


@patch("services.doador_service._obter_doador_por_id")
def test_service_eliminar_doador_db_error(mock_obter_doador):
    mock_doador = MagicMock()
    mock_doador.delete.side_effect = DjangoDBError("DB error")
    mock_obter_doador.return_value = mock_doador

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_doador(2)
    assert (
        "Não foi possível eliminar o doador devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_obter_doador.assert_called_once_with(2)
    mock_doador.delete.assert_called_once()


@patch("services.doador_service._obter_doador_por_id")
def test_service_eliminar_doador_unexpected_error(mock_obter_doador):
    mock_doador = MagicMock()
    mock_doador.delete.side_effect = Exception("Unexpected error")
    mock_obter_doador.return_value = mock_doador

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_doador(3)
    assert "Ocorreu um erro inesperado ao eliminar o doador." in str(excinfo.value)
    mock_obter_doador.assert_called_once_with(3)
    mock_doador.delete.assert_called_once()
