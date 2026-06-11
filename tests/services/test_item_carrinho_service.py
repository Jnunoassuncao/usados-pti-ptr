import pytest
from django.core.exceptions import ObjectDoesNotExist

from services.item_carrinho_service import (
    _obter_item_por_id,
    service_atualizar_item,
    service_criar_substituir_item,
    service_eliminar_item,
    service_obter_todos_itens,
)


@pytest.mark.django_db
def test_obter_item_por_id_retorna_item(mocker):
    mock_item = mocker.Mock()
    mock_get = mocker.patch(
        "core.models.item_carrinho_model.ItemCarrinhoModel.objects.get",
        return_value=mock_item,
    )
    item_id = 1
    result = _obter_item_por_id(item_id)
    mock_get.assert_called_once_with(pk=item_id)
    assert result == mock_item


@pytest.mark.django_db
def test_obter_item_por_id_nao_encontrado(mocker):
    mock_get = mocker.patch(
        "core.models.item_carrinho_model.ItemCarrinhoModel.objects.get",
        side_effect=type("DoesNotExist", (Exception,), {})(),
    )
    # Patch DoesNotExist to match the raised exception
    mocker.patch(
        "core.models.item_carrinho_model.ItemCarrinhoModel.DoesNotExist",
        new=type(mock_get.side_effect),
    )
    item_id = 42
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_item_por_id(item_id)
    assert f"Ficha com ID {item_id} não encontrada." in str(excinfo.value)


@pytest.mark.django_db
def test_service_obter_todos_itens_retorna_itens(mocker):
    mock_qs = mocker.Mock()
    mock_all = mocker.patch(
        "core.models.item_carrinho_model.ItemCarrinhoModel.objects.all",
        return_value=mock_qs,
    )
    result = service_obter_todos_itens()
    mock_all.assert_called_once()
    assert result == mock_qs


@pytest.mark.django_db
def test_service_obter_todos_itens_erro_db(mocker):
    db_error = Exception("DB error")
    mock_all = mocker.patch(
        "core.models.item_carrinho_model.ItemCarrinhoModel.objects.all",
        side_effect=db_error,
    )
    mocker.patch("services.item_carrinho_service.DjangoDBError", new=type(db_error))
    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_itens()
    assert "Erro ao obter fichas de equipamento." in str(excinfo.value)


@pytest.mark.django_db
def test_service_criar_substituir_item_sucesso(mocker):
    mock_form = mocker.Mock()
    mock_item = mocker.Mock()
    dados_item = {"campo": "valor"}
    item_instance = None

    mock_form_class = mocker.patch(
        "services.item_carrinho_service.ItemCarrinhoForm", return_value=mock_form
    )
    mock_form.is_valid.return_value = True
    mock_form.save.return_value = mock_item

    result = service_criar_substituir_item(dados_item, item_instance)

    mock_form_class.assert_called_once_with(dados_item, instance=item_instance)
    mock_form.is_valid.assert_called_once()
    mock_form.save.assert_called_once()
    assert result == mock_item


@pytest.mark.django_db
def test_service_criar_substituir_item_db_error(mocker):
    mock_form = mocker.Mock()
    dados_item = {"campo": "valor"}
    item_instance = None
    db_error = Exception("DB error")

    mocker.patch(
        "services.item_carrinho_service.ItemCarrinhoForm", return_value=mock_form
    )
    mock_form.is_valid.return_value = True
    mock_form.save.side_effect = db_error
    mocker.patch("services.item_carrinho_service.DjangoDBError", new=type(db_error))

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_item(dados_item, item_instance)
    assert "Erro ao guardar a ficha na base de dados." in str(excinfo.value)


@pytest.mark.django_db
def test_service_criar_substituir_item_erro_inesperado(mocker):
    mock_form = mocker.Mock()
    dados_item = {"campo": "valor"}
    item_instance = None
    unexpected_error = ValueError("Unexpected error")

    mocker.patch(
        "services.item_carrinho_service.ItemCarrinhoForm", return_value=mock_form
    )
    mock_form.is_valid.return_value = True
    mock_form.save.side_effect = unexpected_error
    # Patch DjangoDBError to not match the error type
    mocker.patch("services.item_carrinho_service.DjangoDBError", new=Exception)

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_item(dados_item, item_instance)
    assert "Erro inesperado ao guardar a ficha." in str(excinfo.value)


@pytest.mark.django_db
def test_service_criar_substituir_item_validacao_error(mocker):
    mock_form = mocker.Mock()
    dados_item = {"campo": "valor"}
    item_instance = None
    mock_errors = {"campo": {"message": "erro"}}
    mock_json_data = {"campo": [{"message": "erro"}]}

    mocker.patch(
        "services.item_carrinho_service.ItemCarrinhoForm", return_value=mock_form
    )
    mock_form.is_valid.return_value = False
    mock_form.errors.get_json_data.return_value = mock_json_data
    mock_validacao_error = mocker.patch(
        "services.item_carrinho_service.ValidacaoError",
        side_effect=Exception("validação"),
    )

    with pytest.raises(Exception) as excinfo:
        service_criar_substituir_item(dados_item, item_instance)
    mock_form.errors.get_json_data.assert_called_once()
    mock_validacao_error.assert_called_once_with(mock_json_data)
    assert "validação" in str(excinfo.value)


@pytest.mark.django_db
def test_service_atualizar_item_sucesso(mocker):
    item_id = 1
    dados_atualizacao = {"campo": "novo_valor"}
    mock_item = mocker.Mock()
    mock_obter = mocker.patch(
        "services.item_carrinho_service._obter_item_por_id", return_value=mock_item
    )
    mock_aplicar = mocker.patch(
        "services.item_carrinho_service.aplicar_e_validar_patch", return_value=True
    )
    mock_item.save = mocker.Mock()
    result = service_atualizar_item(item_id, dados_atualizacao)
    mock_obter.assert_called_once_with(item_id)
    mock_aplicar.assert_called_once_with(
        mock_item,
        mocker.ANY,  # ItemCarrinhoForm
        dados_atualizacao,
        {},  # dict_erros
        "item",
    )
    mock_item.save.assert_called_once()
    assert result == mock_item


@pytest.mark.django_db
def test_service_atualizar_item_sem_mudanca(mocker):
    item_id = 2
    dados_atualizacao = {"campo": "valor"}
    mock_item = mocker.Mock()
    mock_obter = mocker.patch(
        "services.item_carrinho_service._obter_item_por_id", return_value=mock_item
    )
    mock_aplicar = mocker.patch(
        "services.item_carrinho_service.aplicar_e_validar_patch", return_value=False
    )
    mock_item.save = mocker.Mock()
    result = service_atualizar_item(item_id, dados_atualizacao)
    mock_obter.assert_called_once_with(item_id)
    mock_aplicar.assert_called_once()
    mock_item.save.assert_not_called()
    assert result == mock_item


@pytest.mark.django_db
def test_service_atualizar_item_validacao_error(mocker):
    item_id = 3
    dados_atualizacao = {"campo": "valor_invalido"}
    mock_item = mocker.Mock()
    mock_obter = mocker.patch(
        "services.item_carrinho_service._obter_item_por_id", return_value=mock_item
    )

    # Patch aplicar_e_validar_patch to mutate dict_erros
    def aplicar_patch_side_effect(item, form_class, dados, dict_erros, prefix):
        dict_erros["campo"] = {"error": {"message": "erro"}}
        return False

    mock_aplicar = mocker.patch(
        "services.item_carrinho_service.aplicar_e_validar_patch",
        side_effect=aplicar_patch_side_effect,
    )
    mock_validacao_error = mocker.patch(
        "services.item_carrinho_service.ValidacaoError",
        side_effect=Exception("validação"),
    )
    with pytest.raises(Exception) as excinfo:
        service_atualizar_item(item_id, dados_atualizacao)
    mock_validacao_error.assert_called_once()
    assert "validação" in str(excinfo.value)


@pytest.mark.django_db
def test_service_atualizar_item_db_error(mocker):
    item_id = 4
    dados_atualizacao = {"campo": "novo_valor"}
    mock_item = mocker.Mock()
    mock_obter = mocker.patch(
        "services.item_carrinho_service._obter_item_por_id", return_value=mock_item
    )
    mock_aplicar = mocker.patch(
        "services.item_carrinho_service.aplicar_e_validar_patch", return_value=True
    )
    db_error = Exception("DB error")
    mock_item.save.side_effect = db_error
    mocker.patch("services.item_carrinho_service.DjangoDBError", new=type(db_error))
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_item(item_id, dados_atualizacao)
    assert "Erro ao atualizar a ficha." in str(excinfo.value)


@pytest.mark.django_db
def test_service_eliminar_item_sucesso(mocker):
    item_id = 10
    mock_item = mocker.Mock()
    mock_obter = mocker.patch(
        "services.item_carrinho_service._obter_item_por_id", return_value=mock_item
    )
    result = service_eliminar_item(item_id)
    mock_obter.assert_called_once_with(item_id)
    mock_item.delete.assert_called_once()
    assert result is None


@pytest.mark.django_db
def test_service_eliminar_item_db_error(mocker):
    item_id = 20
    mock_item = mocker.Mock()
    db_error = Exception("DB error")
    mock_item.delete.side_effect = db_error
    mocker.patch(
        "services.item_carrinho_service._obter_item_por_id", return_value=mock_item
    )
    mocker.patch("services.item_carrinho_service.DjangoDBError", new=type(db_error))
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_item(item_id)
    assert "Erro ao eliminar a ficha." in str(excinfo.value)
