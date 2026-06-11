from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist

from services.loja_service import (
    DjangoDBError,
    ValidacaoError,
    _obter_loja_por_id,
    service_atualizar_loja,
    service_criar_substituir_loja,
    service_eliminar_loja,
    service_obter_todas_lojas,
)


@pytest.fixture
def mock_loja_model():
    with patch("services.loja_service.LojaModel") as mock_model:
        yield mock_model


def test_obter_loja_por_id_sucesso(mock_loja_model):
    mock_loja_instance = MagicMock()
    mock_manager = mock_loja_model.objects
    mock_manager.select_related.return_value.get.return_value = mock_loja_instance

    loja_id = 1
    result = _obter_loja_por_id(loja_id)

    mock_manager.select_related.assert_called_once_with("endereco")
    mock_manager.select_related.return_value.get.assert_called_once_with(pk=loja_id)
    assert result == mock_loja_instance


def test_obter_loja_por_id_nao_encontrada(mock_loja_model):
    mock_manager = mock_loja_model.objects
    mock_manager.select_related.return_value.get.side_effect = (
        mock_loja_model.DoesNotExist
    )

    loja_id = 999
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_loja_por_id(loja_id)
    assert f"Não foi encontrada loja com o ID {loja_id}." in str(excinfo.value)


def test_service_obter_todas_lojas_sucesso(mock_loja_model):
    mock_manager = mock_loja_model.objects
    mock_qs = MagicMock()
    mock_manager.select_related.return_value.all.return_value = mock_qs

    result = service_obter_todas_lojas()

    mock_manager.select_related.assert_called_once_with("endereco")
    mock_manager.select_related.return_value.all.assert_called_once()
    assert result == mock_qs


def test_service_obter_todas_lojas_db_error(mock_loja_model):
    mock_manager = mock_loja_model.objects
    mock_manager.select_related.return_value.all.side_effect = DjangoDBError("db error")

    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todas_lojas()
    assert (
        "Não foi possível obter todas as lojas devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
def test_service_criar_substituir_loja_criar_sucesso(
    mock_endereco_form_cls, mock_loja_form_cls
):
    mock_loja_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_loja_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_novo_endereco = MagicMock()
    mock_nova_loja = MagicMock()
    mock_endereco_form.save.return_value = mock_novo_endereco
    mock_loja_form.save.return_value = mock_nova_loja

    mock_loja_form_cls.return_value = mock_loja_form
    mock_endereco_form_cls.return_value = mock_endereco_form

    dados_loja = {"nome": "Loja X"}
    dados_endereco = {"rua": "Rua Y"}

    result = service_criar_substituir_loja(dados_loja, dados_endereco, None)

    mock_loja_form.is_valid.assert_called_once()
    mock_endereco_form.is_valid.assert_called_once()
    mock_endereco_form.save.assert_called_once_with(commit=False)
    mock_loja_form.save.assert_called_once_with(commit=False)
    mock_novo_endereco.save.assert_called_once()
    mock_nova_loja.save.assert_called_once()
    assert result == mock_nova_loja
    assert mock_nova_loja.endereco == mock_novo_endereco


@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
def test_service_criar_substituir_loja_substituir_sucesso(
    mock_endereco_form_cls, mock_loja_form_cls
):
    mock_loja_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_loja_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_novo_endereco = MagicMock()
    mock_nova_loja = MagicMock()
    mock_endereco_form.save.return_value = mock_novo_endereco
    mock_loja_form.save.return_value = mock_nova_loja

    mock_loja_form_cls.return_value = mock_loja_form
    mock_endereco_form_cls.return_value = mock_endereco_form

    loja_existente = MagicMock()
    loja_existente.endereco = MagicMock()

    dados_loja = {"nome": "Loja Y"}
    dados_endereco = {"rua": "Rua Z"}

    result = service_criar_substituir_loja(dados_loja, dados_endereco, loja_existente)

    mock_loja_form.is_valid.assert_called_once()
    mock_endereco_form.is_valid.assert_called_once()
    mock_endereco_form.save.assert_called_once_with(commit=False)
    mock_loja_form.save.assert_called_once_with(commit=False)
    mock_novo_endereco.save.assert_called_once()
    mock_nova_loja.save.assert_called_once()
    assert result == mock_nova_loja
    assert mock_nova_loja.endereco == mock_novo_endereco


@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
def test_service_criar_substituir_loja_validacao_falha(
    mock_endereco_form_cls, mock_loja_form_cls
):
    mock_loja_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_loja_form.is_valid.return_value = False
    mock_endereco_form.is_valid.return_value = False

    mock_loja_form.errors.get_json_data.return_value = {"nome": [{"message": "erro"}]}
    mock_endereco_form.errors.get_json_data.return_value = {
        "rua": [{"message": "erro"}]
    }

    mock_loja_form_cls.return_value = mock_loja_form
    mock_endereco_form_cls.return_value = mock_endereco_form

    dados_loja = {"nome": ""}
    dados_endereco = {"rua": ""}

    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_loja(dados_loja, dados_endereco, None)
    assert "loja" in excinfo.value.args[0]
    assert "endereco" in excinfo.value.args[0]


@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
def test_service_criar_substituir_loja_db_error(
    mock_endereco_form_cls, mock_loja_form_cls
):
    mock_loja_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_loja_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_novo_endereco = MagicMock()
    mock_nova_loja = MagicMock()
    mock_endereco_form.save.return_value = mock_novo_endereco
    mock_loja_form.save.return_value = mock_nova_loja

    mock_novo_endereco.save.side_effect = DjangoDBError("db error")

    mock_loja_form_cls.return_value = mock_loja_form
    mock_endereco_form_cls.return_value = mock_endereco_form

    dados_loja = {"nome": "Loja X"}
    dados_endereco = {"rua": "Rua Y"}

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_loja(dados_loja, dados_endereco, None)
    assert "Não foi possível criar uma loja devido a um erro da base de dados." in str(
        excinfo.value
    )


@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
def test_service_criar_substituir_loja_erro_inesperado(
    mock_endereco_form_cls, mock_loja_form_cls
):
    mock_loja_form = MagicMock()
    mock_endereco_form = MagicMock()
    mock_loja_form.is_valid.return_value = True
    mock_endereco_form.is_valid.return_value = True

    mock_novo_endereco = MagicMock()
    mock_nova_loja = MagicMock()
    mock_endereco_form.save.return_value = mock_novo_endereco
    mock_loja_form.save.return_value = mock_nova_loja

    mock_nova_loja.save.side_effect = Exception("unexpected")

    mock_loja_form_cls.return_value = mock_loja_form
    mock_endereco_form_cls.return_value = mock_endereco_form

    dados_loja = {"nome": "Loja X"}
    dados_endereco = {"rua": "Rua Y"}

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_loja(dados_loja, dados_endereco, None)
    assert "Ocorreu um erro inesperado ao criar a loja." in str(excinfo.value)


@patch("services.loja_service._obter_loja_por_id")
@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
@patch("services.loja_service.aplicar_e_validar_patch")
def test_service_atualizar_loja_sucesso(
    mock_aplicar_patch, mock_endereco_form, mock_loja_form, mock_obter_loja
):
    mock_loja = MagicMock()
    mock_endereco = MagicMock()
    mock_obter_loja.return_value = mock_loja
    mock_loja.endereco = mock_endereco

    # Simula que ambos mudaram e não há erros
    def aplicar_patch_side_effect(obj, form_cls, dados, dict_erros, prefix) -> bool:
        return True

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    dados_atualizacao = {"nome": "Nova Loja", "endereco": {"rua": "Nova Rua"}}
    result = service_atualizar_loja(1, dados_atualizacao)

    mock_aplicar_patch.assert_any_call(
        mock_loja, mock_loja_form, {"nome": "Nova Loja"}, {}, "loja"
    )
    mock_aplicar_patch.assert_any_call(
        mock_endereco, mock_endereco_form, {"rua": "Nova Rua"}, {}, "endereco"
    )
    mock_endereco.save.assert_called_once()
    mock_loja.save.assert_called_once()
    assert result == mock_loja


@patch("services.loja_service._obter_loja_por_id")
@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
@patch("services.loja_service.aplicar_e_validar_patch")
def test_service_atualizar_loja_validacao_falha(
    mock_aplicar_patch, mock_endereco_form, mock_loja_form, mock_obter_loja
):
    mock_loja = MagicMock()
    mock_endereco = MagicMock()
    mock_obter_loja.return_value = mock_loja
    mock_loja.endereco = mock_endereco

    def aplicar_patch_side_effect(obj, form_cls, dados, dict_erros, prefix) -> bool:
        dict_erros[prefix] = {"campo": {"message": "erro"}}
        return False

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    dados_atualizacao = {"nome": "", "endereco": {"rua": ""}}
    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_loja(1, dados_atualizacao)
    assert "loja" in excinfo.value.args[0] or "endereco" in excinfo.value.args[0]


@patch("services.loja_service._obter_loja_por_id")
@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
@patch("services.loja_service.aplicar_e_validar_patch")
def test_service_atualizar_loja_db_error(
    mock_aplicar_patch, mock_endereco_form, mock_loja_form, mock_obter_loja
):
    mock_loja = MagicMock()
    mock_endereco = MagicMock()
    mock_obter_loja.return_value = mock_loja
    mock_loja.endereco = mock_endereco

    # Simula que só o endereço mudou
    def aplicar_patch_side_effect(obj, form_cls, dados, dict_erros, prefix) -> bool:
        return prefix == "endereco"

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    mock_endereco.save.side_effect = DjangoDBError("db error")

    dados_atualizacao = {"endereco": {"rua": "Nova Rua"}}
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_loja(1, dados_atualizacao)
    assert (
        "Não foi possível atualizar a loja devido a um erro da base de dados."
        in str(excinfo.value)
    )


@patch("services.loja_service._obter_loja_por_id")
@patch("services.loja_service.LojaForm")
@patch("services.loja_service.EnderecoForm")
@patch("services.loja_service.aplicar_e_validar_patch")
def test_service_atualizar_loja_erro_inesperado(
    mock_aplicar_patch, mock_endereco_form, mock_loja_form, mock_obter_loja
):
    mock_loja = MagicMock()
    mock_endereco = MagicMock()
    mock_obter_loja.return_value = mock_loja
    mock_loja.endereco = mock_endereco

    # Simula que só a loja mudou
    def aplicar_patch_side_effect(obj, form_cls, dados, dict_erros, prefix) -> bool:
        return prefix == "loja"

    mock_aplicar_patch.side_effect = aplicar_patch_side_effect

    mock_loja.save.side_effect = Exception("unexpected")

    dados_atualizacao = {"nome": "Nova Loja"}
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_loja(1, dados_atualizacao)
    assert "Ocorreu um erro inesperado ao atualizar a loja." in str(excinfo.value)


@patch("services.loja_service._obter_loja_por_id")
def test_service_eliminar_loja_sucesso(mock_obter_loja):
    mock_loja = MagicMock()
    mock_obter_loja.return_value = mock_loja

    loja_id = 1
    service_eliminar_loja(loja_id)

    mock_obter_loja.assert_called_once_with(loja_id)
    mock_loja.delete.assert_called_once()


@patch("services.loja_service._obter_loja_por_id")
def test_service_eliminar_loja_db_error(mock_obter_loja):
    mock_loja = MagicMock()
    mock_loja.delete.side_effect = DjangoDBError("db error")
    mock_obter_loja.return_value = mock_loja

    loja_id = 2
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_loja(loja_id)
    assert "Não foi possível eliminar a loja devido a um erro da base de dados." in str(
        excinfo.value
    )
    mock_loja.delete.assert_called_once()


@patch("services.loja_service._obter_loja_por_id")
def test_service_eliminar_loja_erro_inesperado(mock_obter_loja):
    mock_loja = MagicMock()
    mock_loja.delete.side_effect = Exception("unexpected error")
    mock_obter_loja.return_value = mock_loja

    loja_id = 3
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_loja(loja_id)
    assert "Ocorreu um erro inesperado ao eliminar a loja." in str(excinfo.value)
    mock_loja.delete.assert_called_once()
