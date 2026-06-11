from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from core.excecoes import ValidacaoError
from services.empregado_service import (
    _obter_empregado_por_id,
    service_atualizar_empregado,
    service_criar_substituir_empregado,
    service_eliminar_empregado,
    service_obter_todos_empregados,
)


@pytest.fixture
def empregado_mock():
    empregado = MagicMock()
    empregado.id = 1
    empregado.nome = "João"
    return empregado


@patch("services.empregado_service.EmpregadoModel")
def test_obter_empregado_por_id_sucesso(EmpregadoModel, empregado_mock):
    # Arrange
    mock_manager = MagicMock()
    EmpregadoModel.objects.select_related.return_value = mock_manager
    mock_manager.get.return_value = empregado_mock

    # Act
    result = _obter_empregado_por_id(1)

    # Assert
    EmpregadoModel.objects.select_related.assert_called_once_with("endereco")
    mock_manager.get.assert_called_once_with(pk=1)
    assert result == empregado_mock


@patch("services.empregado_service.EmpregadoModel")
def test_obter_empregado_por_id_nao_encontrado(EmpregadoModel):
    # Arrange
    mock_manager = MagicMock()
    EmpregadoModel.objects.select_related.return_value = mock_manager
    mock_manager.get.side_effect = EmpregadoModel.DoesNotExist

    # Act & Assert
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_empregado_por_id(999)
    assert "Não foi encontrado empregado com o ID 999." in str(excinfo.value)


@patch("services.empregado_service.EmpregadoModel")
def test_service_obter_todos_empregados_sucesso(EmpregadoModel):
    # Arrange
    mock_manager = MagicMock()
    EmpregadoModel.objects.select_related.return_value = mock_manager
    mock_empregados = [MagicMock(), MagicMock()]
    mock_manager.all.return_value = mock_empregados

    # Act
    result = service_obter_todos_empregados()

    # Assert
    EmpregadoModel.objects.select_related.assert_called_once_with("endereco")
    mock_manager.all.assert_called_once()
    assert result == mock_empregados


@patch("services.empregado_service.EmpregadoModel")
def test_service_obter_todos_empregados_db_error(EmpregadoModel):
    # Arrange
    mock_manager = MagicMock()
    EmpregadoModel.objects.select_related.return_value = mock_manager
    mock_manager.all.side_effect = DjangoDBError("DB error")

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_empregados()
    assert (
        "Não foi possível obter todos os empregados devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
def test_service_criar_substituir_empregado_criar_sucesso(EmpregadoForm, EnderecoForm):
    # Arrange
    dados_empregado = {"nome": "João"}
    dados_endereco = {"rua": "Rua 1"}
    empregado = None

    empregado_form = MagicMock()
    endereco_form = MagicMock()
    EmpregadoForm.return_value = empregado_form
    EnderecoForm.return_value = endereco_form

    empregado_form.is_valid.return_value = True
    endereco_form.is_valid.return_value = True

    novo_endereco = MagicMock()
    novo_empregado = MagicMock()
    endereco_form.save.return_value = novo_endereco
    empregado_form.save.return_value = novo_empregado
    empregado_form.save.return_value.endereco = None

    # Act
    result = service_criar_substituir_empregado(
        dados_empregado, dados_endereco, empregado
    )

    # Assert
    EmpregadoForm.assert_called_once_with(dados_empregado, instance=None)
    EnderecoForm.assert_called_once_with(dados_endereco, instance=None)
    endereco_form.save.assert_called_once_with(commit=True)
    empregado_form.save.assert_called_once_with(commit=False)
    assert novo_empregado.endereco == novo_endereco
    novo_empregado.save.assert_called_once()
    assert result == novo_empregado


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
def test_service_criar_substituir_empregado_substituir_sucesso(
    EmpregadoForm, EnderecoForm
):
    # Arrange
    dados_empregado = {"nome": "Maria"}
    dados_endereco = {"rua": "Rua 2"}
    empregado = MagicMock()
    empregado.endereco = MagicMock()

    empregado_form = MagicMock()
    endereco_form = MagicMock()
    EmpregadoForm.return_value = empregado_form
    EnderecoForm.return_value = endereco_form

    empregado_form.is_valid.return_value = True
    endereco_form.is_valid.return_value = True

    novo_endereco = MagicMock()
    novo_empregado = MagicMock()
    endereco_form.save.return_value = novo_endereco
    empregado_form.save.return_value = novo_empregado
    empregado_form.save.return_value.endereco = None

    # Act
    result = service_criar_substituir_empregado(
        dados_empregado, dados_endereco, empregado
    )

    # Assert
    EmpregadoForm.assert_called_once_with(dados_empregado, instance=empregado)
    EnderecoForm.assert_called_once_with(dados_endereco, instance=empregado.endereco)
    endereco_form.save.assert_called_once_with(commit=True)
    empregado_form.save.assert_called_once_with(commit=False)
    assert novo_empregado.endereco == novo_endereco
    novo_empregado.save.assert_called_once()
    assert result == novo_empregado


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
def test_service_criar_substituir_empregado_validacao_error(
    EmpregadoForm, EnderecoForm
):
    # Arrange
    dados_empregado = {"nome": ""}
    dados_endereco = {"rua": ""}
    empregado = None

    empregado_form = MagicMock()
    endereco_form = MagicMock()
    EmpregadoForm.return_value = empregado_form
    EnderecoForm.return_value = endereco_form

    empregado_form.is_valid.return_value = False
    endereco_form.is_valid.return_value = False

    empregado_form.errors.get_json_data.return_value = {"nome": {"error": "required"}}
    endereco_form.errors.get_json_data.return_value = {"rua": {"error": "required"}}

    # Act & Assert
    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_empregado(dados_empregado, dados_endereco, empregado)
    assert "nome" in str(excinfo.value)
    assert "rua" in str(excinfo.value)


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
def test_service_criar_substituir_empregado_db_error(EmpregadoForm, EnderecoForm):
    # Arrange
    dados_empregado = {"nome": "João"}
    dados_endereco = {"rua": "Rua 1"}
    empregado = None

    empregado_form = MagicMock()
    endereco_form = MagicMock()
    EmpregadoForm.return_value = empregado_form
    EnderecoForm.return_value = endereco_form

    empregado_form.is_valid.return_value = True
    endereco_form.is_valid.return_value = True

    endereco_form.save.side_effect = DjangoDBError("DB error")

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_empregado(dados_empregado, dados_endereco, empregado)
    assert (
        "Não foi possível criar um empregado devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
def test_service_criar_substituir_empregado_unexpected_error(
    EmpregadoForm, EnderecoForm
):
    # Arrange
    dados_empregado = {"nome": "João"}
    dados_endereco = {"rua": "Rua 1"}
    empregado = None

    empregado_form = MagicMock()
    endereco_form = MagicMock()
    EmpregadoForm.return_value = empregado_form
    EnderecoForm.return_value = endereco_form

    empregado_form.is_valid.return_value = True
    endereco_form.is_valid.return_value = True

    endereco_form.save.return_value = MagicMock()
    empregado_form.save.side_effect = Exception("Unexpected error")

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_empregado(dados_empregado, dados_endereco, empregado)
    assert "Ocorreu um erro inesperado ao criar o empregado." in str(excinfo.value)


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
@patch("services.empregado_service.aplicar_e_validar_patch")
@patch("services.empregado_service._obter_empregado_por_id")
def test_service_atualizar_empregado_sucesso(
    mock_obter_empregado, mock_aplicar_patch, EnderecoForm, EmpregadoForm
):
    empregado = MagicMock()
    endereco = MagicMock()
    empregado.endereco = endereco
    mock_obter_empregado.return_value = empregado

    # Patch returns: empregado_mudou, endereco_mudou
    def aplicar_patch_side_effect(obj, form_cls, dados, dict_erros, prefix) -> bool:
        if obj is empregado:
            return True
        return obj is endereco

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    dados_atualizacao = {"nome": "Novo Nome", "endereco": {"rua": "Nova Rua"}}

    result = service_atualizar_empregado(1, dados_atualizacao)

    mock_obter_empregado.assert_called_once_with(1)
    assert empregado.save.called
    assert endereco.save.called
    assert result == empregado


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
@patch("services.empregado_service.aplicar_e_validar_patch")
@patch("services.empregado_service._obter_empregado_por_id")
def test_service_atualizar_empregado_validacao_error(
    mock_obter_empregado, mock_aplicar_patch, EnderecoForm, EmpregadoForm
):
    empregado = MagicMock()
    endereco = MagicMock()
    empregado.endereco = endereco
    mock_obter_empregado.return_value = empregado

    def aplicar_patch_side_effect(obj, form_cls, dados, dict_erros, prefix):
        dict_erros["empregado"] = {"nome": {"error": "required"}}
        return False

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    dados_atualizacao = {"nome": "", "endereco": {"rua": ""}}

    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_empregado(1, dados_atualizacao)
    assert "empregado" in str(excinfo.value)


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
@patch("services.empregado_service.aplicar_e_validar_patch")
@patch("services.empregado_service._obter_empregado_por_id")
def test_service_atualizar_empregado_db_error(
    mock_obter_empregado, mock_aplicar_patch, EnderecoForm, EmpregadoForm
):
    empregado = MagicMock()
    endereco = MagicMock()
    empregado.endereco = endereco
    mock_obter_empregado.return_value = empregado

    mock_aplicar_patch.side_effect = lambda *a, **kw: True

    dados_atualizacao = {"nome": "Novo Nome", "endereco": {"rua": "Nova Rua"}}
    endereco.save.side_effect = DjangoDBError("DB error")

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_empregado(1, dados_atualizacao)
    assert (
        "Não foi possível atualizar o empregado devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.empregado_service.EmpregadoForm")
@patch("services.empregado_service.EnderecoForm")
@patch("services.empregado_service.aplicar_e_validar_patch")
@patch("services.empregado_service._obter_empregado_por_id")
def test_service_atualizar_empregado_unexpected_error(
    mock_obter_empregado, mock_aplicar_patch, EnderecoForm, EmpregadoForm
):
    empregado = MagicMock()
    endereco = MagicMock()
    empregado.endereco = endereco
    mock_obter_empregado.return_value = empregado

    mock_aplicar_patch.side_effect = lambda *a, **kw: True

    dados_atualizacao = {"nome": "Novo Nome", "endereco": {"rua": "Nova Rua"}}
    endereco.save.side_effect = Exception("Unexpected error")

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_empregado(1, dados_atualizacao)
    assert "Ocorreu um erro inesperado ao atualizar o empregado." in str(excinfo.value)


@patch("services.empregado_service._obter_empregado_por_id")
def test_service_eliminar_empregado_sucesso(mock_obter_empregado):
    empregado = MagicMock()
    mock_obter_empregado.return_value = empregado

    service_eliminar_empregado(1)

    mock_obter_empregado.assert_called_once_with(1)
    empregado.delete.assert_called_once()


@patch("services.empregado_service._obter_empregado_por_id")
def test_service_eliminar_empregado_db_error(mock_obter_empregado):
    empregado = MagicMock()
    empregado.delete.side_effect = DjangoDBError("DB error")
    mock_obter_empregado.return_value = empregado

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_empregado(1)
    assert (
        "Não foi possível eliminar o empregado devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_obter_empregado.assert_called_once_with(1)
    empregado.delete.assert_called_once()


@patch("services.empregado_service._obter_empregado_por_id")
def test_service_eliminar_empregado_unexpected_error(mock_obter_empregado):
    empregado = MagicMock()
    empregado.delete.side_effect = Exception("Unexpected error")
    mock_obter_empregado.return_value = empregado

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_empregado(1)
    assert "Ocorreu um erro inesperado ao eliminar o empregado." in str(excinfo.value)
    mock_obter_empregado.assert_called_once_with(1)
    empregado.delete.assert_called_once()
