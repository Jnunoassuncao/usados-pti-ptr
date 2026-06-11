import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from core.excecoes import ValidacaoError
from services.ficha_equipamento_service import (
    _obter_ficha_por_id,
    service_atualizar_ficha,
    service_criar_substituir_ficha,
    service_eliminar_ficha,
    service_obter_todas_fichas,
)


@pytest.fixture
def mock_ficha_model(mocker):
    return mocker.patch("services.ficha_equipamento_service.FichaEquipamentoModel")


def test_obter_ficha_por_id_encontrada(mock_ficha_model):
    ficha_mock = object()
    mock_ficha_model.objects.get.return_value = ficha_mock

    result = _obter_ficha_por_id(1)

    mock_ficha_model.objects.get.assert_called_once_with(pk=1)
    assert result is ficha_mock


def test_obter_ficha_por_id_nao_encontrada(mock_ficha_model):
    mock_ficha_model.objects.get.side_effect = mock_ficha_model.DoesNotExist

    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_ficha_por_id(999)

    assert "Ficha com ID 999 não encontrada." in str(excinfo.value)
    mock_ficha_model.objects.get.assert_called_once_with(pk=999)


def test_service_obter_todas_fichas_sucesso(mock_ficha_model):
    fichas_mock = [object(), object()]
    mock_ficha_model.objects.all.return_value = fichas_mock

    result = service_obter_todas_fichas()

    mock_ficha_model.objects.all.assert_called_once()
    assert result == fichas_mock


def test_service_obter_todas_fichas_db_error(mock_ficha_model, mocker):
    db_error = mocker.Mock()
    mock_ficha_model.objects.all.side_effect = DjangoDBError("DB error")

    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todas_fichas()

    assert "Erro ao obter fichas de equipamento." in str(excinfo.value)
    mock_ficha_model.objects.all.assert_called_once()


def test_service_criar_substituir_ficha_sucesso(mocker):
    dados_ficha = {"campo": "valor"}
    ficha = object()
    ficha_obj = object()
    mock_form = mocker.Mock()
    mock_form.is_valid.return_value = True
    mock_form.save.return_value = ficha_obj
    mocker.patch(
        "services.ficha_equipamento_service.FichaEquipamentoForm",
        return_value=mock_form,
    )

    result = service_criar_substituir_ficha(dados_ficha, ficha)

    assert result is ficha_obj
    mock_form.is_valid.assert_called_once()
    mock_form.save.assert_called_once()


def test_service_criar_substituir_ficha_db_error(mocker):
    dados_ficha = {"campo": "valor"}
    ficha = object()
    mock_form = mocker.Mock()
    mock_form.is_valid.return_value = True
    mock_form.save.side_effect = DjangoDBError("DB error")
    mocker.patch(
        "services.ficha_equipamento_service.FichaEquipamentoForm",
        return_value=mock_form,
    )

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_ficha(dados_ficha, ficha)

    assert "Erro ao guardar a ficha na base de dados." in str(excinfo.value)
    mock_form.is_valid.assert_called_once()
    mock_form.save.assert_called_once()


def test_service_criar_substituir_ficha_unexpected_error(mocker):
    dados_ficha = {"campo": "valor"}
    ficha = object()
    mock_form = mocker.Mock()
    mock_form.is_valid.return_value = True
    mock_form.save.side_effect = Exception("Unexpected error")
    mocker.patch(
        "services.ficha_equipamento_service.FichaEquipamentoForm",
        return_value=mock_form,
    )

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_ficha(dados_ficha, ficha)

    assert "Erro inesperado ao guardar a ficha." in str(excinfo.value)
    mock_form.is_valid.assert_called_once()
    mock_form.save.assert_called_once()


def test_service_criar_substituir_ficha_validacao_error(mocker):
    dados_ficha = {"campo": "valor"}
    ficha = object()
    mock_form = mocker.Mock()
    mock_form.is_valid.return_value = False
    mock_form.errors.get_json_data.return_value = {"campo": [{"message": "erro"}]}
    mocker.patch(
        "services.ficha_equipamento_service.FichaEquipamentoForm",
        return_value=mock_form,
    )

    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_ficha(dados_ficha, ficha)

    assert "campo" in str(excinfo.value)
    mock_form.is_valid.assert_called_once()
    mock_form.errors.get_json_data.assert_called_once()


def test_service_atualizar_ficha_sucesso(mocker):
    ficha_id = 1
    dados_atualizacao = {"campo": "novo_valor"}
    ficha_mock = mocker.Mock()
    mock_obter = mocker.patch(
        "services.ficha_equipamento_service._obter_ficha_por_id",
        return_value=ficha_mock,
    )
    mock_aplicar_patch = mocker.patch(
        "services.ficha_equipamento_service.aplicar_e_validar_patch", return_value=True
    )
    mock_form = mocker.patch("services.ficha_equipamento_service.FichaEquipamentoForm")

    result = service_atualizar_ficha(ficha_id, dados_atualizacao)

    mock_obter.assert_called_once_with(ficha_id)
    mock_aplicar_patch.assert_called_once()
    ficha_mock.save.assert_called_once()
    assert result is ficha_mock


def test_service_atualizar_ficha_sem_mudanca(mocker):
    ficha_id = 2
    dados_atualizacao = {"campo": "valor"}
    ficha_mock = mocker.Mock()
    mock_obter = mocker.patch(
        "services.ficha_equipamento_service._obter_ficha_por_id",
        return_value=ficha_mock,
    )
    mock_aplicar_patch = mocker.patch(
        "services.ficha_equipamento_service.aplicar_e_validar_patch", return_value=False
    )
    mock_form = mocker.patch("services.ficha_equipamento_service.FichaEquipamentoForm")

    result = service_atualizar_ficha(ficha_id, dados_atualizacao)

    mock_obter.assert_called_once_with(ficha_id)
    mock_aplicar_patch.assert_called_once()
    ficha_mock.save.assert_not_called()
    assert result is ficha_mock


def test_service_atualizar_ficha_validacao_error(mocker):
    ficha_id = 3
    dados_atualizacao = {"campo": "valor_invalido"}
    ficha_mock = mocker.Mock()
    mock_obter = mocker.patch(
        "services.ficha_equipamento_service._obter_ficha_por_id",
        return_value=ficha_mock,
    )

    # Simula que aplicar_e_validar_patch preenche dict_erros
    def aplicar_patch_side_effect(ficha, form_class, dados, dict_erros, prefix):
        dict_erros["campo"] = {"error": {"message": "erro"}}
        return False

    mock_aplicar_patch = mocker.patch(
        "services.ficha_equipamento_service.aplicar_e_validar_patch",
        side_effect=aplicar_patch_side_effect,
    )
    mock_form = mocker.patch("services.ficha_equipamento_service.FichaEquipamentoForm")

    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_ficha(ficha_id, dados_atualizacao)

    mock_obter.assert_called_once_with(ficha_id)
    mock_aplicar_patch.assert_called_once()
    ficha_mock.save.assert_not_called()
    assert "campo" in str(excinfo.value)


def test_service_atualizar_ficha_db_error(mocker):
    ficha_id = 4
    dados_atualizacao = {"campo": "novo_valor"}
    ficha_mock = mocker.Mock()
    ficha_mock.save.side_effect = DjangoDBError("DB error")
    mock_obter = mocker.patch(
        "services.ficha_equipamento_service._obter_ficha_por_id",
        return_value=ficha_mock,
    )
    mock_aplicar_patch = mocker.patch(
        "services.ficha_equipamento_service.aplicar_e_validar_patch", return_value=True
    )
    mock_form = mocker.patch("services.ficha_equipamento_service.FichaEquipamentoForm")

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_ficha(ficha_id, dados_atualizacao)

    mock_obter.assert_called_once_with(ficha_id)
    mock_aplicar_patch.assert_called_once()
    ficha_mock.save.assert_called_once()
    assert "Erro ao atualizar a ficha." in str(excinfo.value)


def test_service_eliminar_ficha_sucesso(mocker):
    ficha_id = 10
    ficha_mock = mocker.Mock()
    mock_obter = mocker.patch(
        "services.ficha_equipamento_service._obter_ficha_por_id",
        return_value=ficha_mock,
    )

    service_eliminar_ficha(ficha_id)

    mock_obter.assert_called_once_with(ficha_id)
    ficha_mock.delete.assert_called_once()


def test_service_eliminar_ficha_db_error(mocker):
    ficha_id = 20
    ficha_mock = mocker.Mock()
    ficha_mock.delete.side_effect = DjangoDBError("DB error")
    mock_obter = mocker.patch(
        "services.ficha_equipamento_service._obter_ficha_por_id",
        return_value=ficha_mock,
    )

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_ficha(ficha_id)

    mock_obter.assert_called_once_with(ficha_id)
    ficha_mock.delete.assert_called_once()
    assert "Erro ao eliminar a ficha." in str(excinfo.value)
