import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from services.carrinho_service import (
    _obter_carrinho_por_id,
    service_atualizar_carrinho,
    service_criar_substituir_carrinho,
    service_eliminar_carrinho,
    service_obter_todos_carrinhos,
)


@pytest.mark.django_db
def test_obter_carrinho_por_id_encontrado(mocker):
    mock_carrinho = mocker.Mock()
    mock_get = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel.objects.get",
        return_value=mock_carrinho,
    )
    carrinho_id = 1
    result = _obter_carrinho_por_id(carrinho_id)
    mock_get.assert_called_once_with(pk=carrinho_id)
    assert result == mock_carrinho


@pytest.mark.django_db
def test_obter_carrinho_por_id_nao_encontrado(mocker):
    mock_get = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel.objects.get",
        side_effect=type("DoesNotExist", (Exception,), {})(),
    )
    # Patch DoesNotExist to match the exception raised in the function
    mocker.patch(
        "core.models.carrinho_model.CarrinhoModel.DoesNotExist",
        new=type("DoesNotExist", (Exception,), {}),
    )
    carrinho_id = 999
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_carrinho_por_id(carrinho_id)
    assert f"Não foi encontrado carrinho com o ID {carrinho_id}." in str(excinfo.value)
    mock_get.assert_called_once_with(pk=carrinho_id)


@pytest.mark.django_db
def test_service_obter_todos_carrinhos_sucesso(mocker):
    mock_qs = mocker.Mock()
    mock_all = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel.objects.all", return_value=mock_qs
    )
    result = service_obter_todos_carrinhos()
    mock_all.assert_called_once_with()
    assert result == mock_qs


@pytest.mark.django_db
def test_service_obter_todos_carrinhos_db_error(mocker):
    mock_all = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel.objects.all",
        side_effect=DjangoDBError("db error"),
    )
    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_carrinhos()
    assert (
        "Não foi possível obter todos os carrinhos devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_all.assert_called_once_with()


@pytest.mark.django_db
def test_service_criar_carrinho_sucesso(mocker):
    mock_carrinho_instance = mocker.Mock()
    mock_carrinho_cls = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel", return_value=mock_carrinho_instance
    )
    dados_carrinho = {"campo1": "valor1", "campo2": "valor2"}
    result = service_criar_substituir_carrinho(dados_carrinho)
    mock_carrinho_cls.assert_called_once_with(**dados_carrinho)
    mock_carrinho_instance.full_clean.assert_called_once_with()
    mock_carrinho_instance.save.assert_called_once_with()
    assert result == mock_carrinho_instance


@pytest.mark.django_db
def test_service_substituir_carrinho_sucesso(mocker):
    mock_carrinho = mocker.Mock()
    dados_carrinho = {"campo1": "novo_valor"}
    result = service_criar_substituir_carrinho(dados_carrinho, carrinho=mock_carrinho)
    mock_carrinho.full_clean.assert_called_once_with()
    mock_carrinho.save.assert_called_once_with()
    assert mock_carrinho.campo1 == "novo_valor"
    assert result == mock_carrinho


@pytest.mark.django_db
def test_service_criar_carrinho_db_error(mocker):
    mock_carrinho_instance = mocker.Mock()
    mock_carrinho_instance.full_clean.side_effect = DjangoDBError("db error")
    mock_carrinho_cls = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel", return_value=mock_carrinho_instance
    )
    dados_carrinho = {"campo1": "valor1"}
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_carrinho(dados_carrinho)
    assert (
        "Não foi possível criar um carrinho devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_carrinho_cls.assert_called_once_with(**dados_carrinho)
    mock_carrinho_instance.full_clean.assert_called_once_with()


@pytest.mark.django_db
def test_service_criar_carrinho_unexpected_error(mocker):
    mock_carrinho_instance = mocker.Mock()
    mock_carrinho_instance.full_clean.side_effect = Exception("unexpected")
    mock_carrinho_cls = mocker.patch(
        "core.models.carrinho_model.CarrinhoModel", return_value=mock_carrinho_instance
    )
    dados_carrinho = {"campo1": "valor1"}
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_carrinho(dados_carrinho)
    assert "Ocorreu um erro inesperado ao criar o carrinho." in str(excinfo.value)
    mock_carrinho_cls.assert_called_once_with(**dados_carrinho)
    mock_carrinho_instance.full_clean.assert_called_once_with()


@pytest.mark.django_db
def test_service_atualizar_carrinho_sucesso(mocker):
    mock_carrinho = mocker.Mock()
    carrinho_id = 42
    dados_atualizacao = {"campo1": "novo_valor", "campo2": 123}
    mock_obter = mocker.patch(
        "usados.services.carrinho_service._obter_carrinho_por_id",
        return_value=mock_carrinho,
    )
    result = service_atualizar_carrinho(carrinho_id, dados_atualizacao)
    mock_obter.assert_called_once_with(carrinho_id)
    assert mock_carrinho.campo1 == "novo_valor"
    assert mock_carrinho.campo2 == 123
    mock_carrinho.full_clean.assert_called_once_with()
    mock_carrinho.save.assert_called_once_with()
    assert result == mock_carrinho


@pytest.mark.django_db
def test_service_atualizar_carrinho_db_error(mocker):
    mock_carrinho = mocker.Mock()
    mock_carrinho.full_clean.side_effect = DjangoDBError("db error")
    carrinho_id = 42
    dados_atualizacao = {"campo1": "novo_valor"}
    mock_obter = mocker.patch(
        "usados.services.carrinho_service._obter_carrinho_por_id",
        return_value=mock_carrinho,
    )
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_carrinho(carrinho_id, dados_atualizacao)
    assert (
        "Não foi possível atualizar o carrinho devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_obter.assert_called_once_with(carrinho_id)
    mock_carrinho.full_clean.assert_called_once_with()
    mock_carrinho.save.assert_not_called()


@pytest.mark.django_db
def test_service_atualizar_carrinho_unexpected_error(mocker):
    mock_carrinho = mocker.Mock()
    mock_carrinho.full_clean.side_effect = Exception("unexpected error")
    carrinho_id = 42
    dados_atualizacao = {"campo1": "novo_valor"}
    mock_obter = mocker.patch(
        "usados.services.carrinho_service._obter_carrinho_por_id",
        return_value=mock_carrinho,
    )
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_carrinho(carrinho_id, dados_atualizacao)
    assert "Ocorreu um erro inesperado ao atualizar o carrinho." in str(excinfo.value)
    mock_obter.assert_called_once_with(carrinho_id)
    mock_carrinho.full_clean.assert_called_once_with()
    mock_carrinho.save.assert_not_called()


@pytest.mark.django_db
def test_service_eliminar_carrinho_sucesso(mocker):
    mock_carrinho = mocker.Mock()
    carrinho_id = 123
    mock_obter = mocker.patch(
        "usados.services.carrinho_service._obter_carrinho_por_id",
        return_value=mock_carrinho,
    )
    service_eliminar_carrinho(carrinho_id)
    mock_obter.assert_called_once_with(carrinho_id)
    mock_carrinho.delete.assert_called_once_with()


@pytest.mark.django_db
def test_service_eliminar_carrinho_db_error(mocker):
    mock_carrinho = mocker.Mock()
    mock_carrinho.delete.side_effect = DjangoDBError("db error")
    carrinho_id = 123
    mock_obter = mocker.patch(
        "usados.services.carrinho_service._obter_carrinho_por_id",
        return_value=mock_carrinho,
    )
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_carrinho(carrinho_id)
    assert (
        "Não foi possível eliminar o carrinho devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_obter.assert_called_once_with(carrinho_id)
    mock_carrinho.delete.assert_called_once_with()


@pytest.mark.django_db
def test_service_eliminar_carrinho_unexpected_error(mocker):
    mock_carrinho = mocker.Mock()
    mock_carrinho.delete.side_effect = Exception("unexpected error")
    carrinho_id = 123
    mock_obter = mocker.patch(
        "usados.services.carrinho_service._obter_carrinho_por_id",
        return_value=mock_carrinho,
    )
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_carrinho(carrinho_id)
    assert "Ocorreu um erro inesperado ao eliminar o carrinho." in str(excinfo.value)
    mock_obter.assert_called_once_with(carrinho_id)
    mock_carrinho.delete.assert_called_once_with()
