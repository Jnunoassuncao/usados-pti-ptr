from unittest.mock import MagicMock, patch

import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from core.excecoes import ValidacaoError
from services.organizador_service import (
    _obter_organizador_por_id,
    service_atualizar_organizador,
    service_criar_substituir_organizador,
    service_eliminar_organizador,
    service_obter_todos_organizadores,
)


@pytest.fixture
def mock_organizador_model():
    with patch("services.organizador_service.OrganizadorModel") as mock_model:
        yield mock_model


def test_obter_organizador_por_id_sucesso(mock_organizador_model):
    mock_obj = MagicMock()
    mock_manager = mock_organizador_model.objects
    mock_manager.select_related.return_value.get.return_value = mock_obj

    result = _obter_organizador_por_id(42)

    mock_manager.select_related.assert_called_once_with("sede")
    mock_manager.select_related.return_value.get.assert_called_once_with(pk=42)
    assert result == mock_obj


def test_obter_organizador_por_id_nao_encontrado(mock_organizador_model):
    mock_manager = mock_organizador_model.objects
    mock_manager.select_related.return_value.get.side_effect = (
        mock_organizador_model.DoesNotExist
    )

    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_organizador_por_id(99)

    assert "Não foi encontrada organizador com o ID 99." in str(excinfo.value)


def test_service_obter_todos_organizadores_sucesso(mock_organizador_model):
    mock_manager = mock_organizador_model.objects
    mock_queryset = MagicMock()
    mock_manager.select_related.return_value.all.return_value = mock_queryset

    result = service_obter_todos_organizadores()

    mock_manager.select_related.assert_called_once_with("sede")
    mock_manager.select_related.return_value.all.assert_called_once()
    assert result == mock_queryset


def test_service_obter_todos_organizadores_db_error(mock_organizador_model):
    mock_manager = mock_organizador_model.objects
    mock_manager.select_related.return_value.all.side_effect = DjangoDBError("db error")

    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todos_organizadores()

    assert (
        "Não foi possível obter todos os organizadores devido a um erro da base de dados."
        in str(excinfo.value)
    )


@pytest.fixture
def mock_forms_and_models():
    with (
        patch("services.organizador_service.OrganizadorForm") as mock_org_form,
        patch("services.organizador_service.EnderecoForm") as mock_end_form,
    ):
        yield mock_org_form, mock_end_form


def test_service_criar_substituir_organizador_criar_sucesso(mock_forms_and_models):
    mock_org_form, mock_end_form = mock_forms_and_models

    mock_org_instance = MagicMock()
    mock_end_instance = MagicMock()
    mock_org_form.return_value = mock_org_instance
    mock_end_form.return_value = mock_end_instance

    mock_org_instance.is_valid.return_value = True
    mock_end_instance.is_valid.return_value = True

    mock_end_instance.save.return_value = "nova_sede"
    mock_org_instance.save.return_value = "novo_organizador"
    # Simulate commit=False returns the organizador instance
    mock_org_instance.save.side_effect = (
        lambda commit=True: mock_org_instance if not commit else "novo_organizador"
    )
    mock_org_instance.sede = None

    result = service_criar_substituir_organizador({"nome": "Org"}, {"rua": "Rua"}, None)

    mock_org_form.assert_called_once_with({"nome": "Org"}, instance=None)
    mock_end_form.assert_called_once_with({"rua": "Rua"}, instance=None)
    mock_end_instance.save.assert_called_once_with(commit=True)
    mock_org_instance.save.assert_any_call(commit=False)
    assert mock_org_instance.sede == "nova_sede"
    mock_org_instance.save.assert_any_call()
    assert result == mock_org_instance


def test_service_criar_substituir_organizador_substituir_sucesso(mock_forms_and_models):
    mock_org_form, mock_end_form = mock_forms_and_models

    mock_org_instance = MagicMock()
    mock_end_instance = MagicMock()
    mock_org_form.return_value = mock_org_instance
    mock_end_form.return_value = mock_end_instance

    mock_org_instance.is_valid.return_value = True
    mock_end_instance.is_valid.return_value = True

    mock_end_instance.save.return_value = "nova_sede"
    mock_org_instance.save.return_value = "novo_organizador"
    mock_org_instance.save.side_effect = (
        lambda commit=True: mock_org_instance if not commit else "novo_organizador"
    )
    mock_org_instance.sede = None

    organizador_existente = MagicMock()
    organizador_existente.sede = "sede_antiga"

    result = service_criar_substituir_organizador(
        {"nome": "Org"}, {"rua": "Rua"}, organizador_existente
    )

    mock_org_form.assert_called_once_with(
        {"nome": "Org"}, instance=organizador_existente
    )
    mock_end_form.assert_called_once_with({"rua": "Rua"}, instance="sede_antiga")
    mock_end_instance.save.assert_called_once_with(commit=True)
    mock_org_instance.save.assert_any_call(commit=False)
    assert mock_org_instance.sede == "nova_sede"
    mock_org_instance.save.assert_any_call()
    assert result == mock_org_instance


def test_service_criar_substituir_organizador_validacao_error(mock_forms_and_models):
    mock_org_form, mock_end_form = mock_forms_and_models

    mock_org_instance = MagicMock()
    mock_end_instance = MagicMock()
    mock_org_form.return_value = mock_org_instance
    mock_end_form.return_value = mock_end_instance

    mock_org_instance.is_valid.return_value = False
    mock_end_instance.is_valid.return_value = False

    mock_org_instance.errors.get_json_data.return_value = {"nome": {"error": "invalid"}}
    mock_end_instance.errors.get_json_data.return_value = {"rua": {"error": "invalid"}}

    with pytest.raises(ValidacaoError) as excinfo:
        service_criar_substituir_organizador({"nome": ""}, {"rua": ""}, None)

    assert "nome" in str(excinfo.value)
    assert "rua" in str(excinfo.value)


def test_service_criar_substituir_organizador_db_error(mock_forms_and_models):
    mock_org_form, mock_end_form = mock_forms_and_models

    mock_org_instance = MagicMock()
    mock_end_instance = MagicMock()
    mock_org_form.return_value = mock_org_instance
    mock_end_form.return_value = mock_end_instance

    mock_org_instance.is_valid.return_value = True
    mock_end_instance.is_valid.return_value = True

    mock_end_instance.save.side_effect = DjangoDBError("db error")

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_organizador({"nome": "Org"}, {"rua": "Rua"}, None)

    assert (
        "Não foi possível criar um organizador devido a um erro da base de dados."
        in str(excinfo.value)
    )


def test_service_criar_substituir_organizador_unexpected_error(mock_forms_and_models):
    mock_org_form, mock_end_form = mock_forms_and_models

    mock_org_instance = MagicMock()
    mock_end_instance = MagicMock()
    mock_org_form.return_value = mock_org_instance
    mock_end_form.return_value = mock_end_instance

    mock_org_instance.is_valid.return_value = True
    mock_end_instance.is_valid.return_value = True

    mock_end_instance.save.return_value = "nova_sede"
    mock_org_instance.save.side_effect = Exception("unexpected")

    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_organizador({"nome": "Org"}, {"rua": "Rua"}, None)

    assert "Ocorreu um erro inesperado ao criar o organizador." in str(excinfo.value)


@pytest.fixture
def mock_patch_and_forms():
    with (
        patch("services.organizador_service._obter_organizador_por_id") as mock_obter,
        patch("services.organizador_service.aplicar_e_validar_patch") as mock_aplicar,
        patch("services.organizador_service.OrganizadorForm"),
        patch("services.organizador_service.EnderecoForm"),
    ):
        yield mock_obter, mock_aplicar


def test_service_atualizar_organizador_sucesso(mock_patch_and_forms):
    mock_obter, mock_aplicar = mock_patch_and_forms
    mock_organizador = MagicMock()
    mock_sede = MagicMock()
    mock_obter.return_value = mock_organizador
    mock_organizador.sede = mock_sede

    # organizador_mudou, sede_mudou
    mock_aplicar.side_effect = [True, True]

    dados = {"nome": "Novo Nome", "sede": {"rua": "Nova Rua"}}
    result = service_atualizar_organizador(1, dados)

    assert result == mock_organizador
    mock_sede.save.assert_called_once()
    mock_organizador.save.assert_called_once()


def test_service_atualizar_organizador_sem_mudancas(mock_patch_and_forms):
    mock_obter, mock_aplicar = mock_patch_and_forms
    mock_organizador = MagicMock()
    mock_sede = MagicMock()
    mock_obter.return_value = mock_organizador
    mock_organizador.sede = mock_sede

    # organizador_mudou, sede_mudou
    mock_aplicar.side_effect = [False, False]

    dados = {"nome": "Nome Igual", "sede": {"rua": "Rua Igual"}}
    result = service_atualizar_organizador(2, dados)

    assert result == mock_organizador
    mock_sede.save.assert_not_called()
    mock_organizador.save.assert_not_called()


def test_service_atualizar_organizador_validacao_error(mock_patch_and_forms):
    mock_obter, mock_aplicar = mock_patch_and_forms
    mock_organizador = MagicMock()
    mock_sede = MagicMock()
    mock_obter.return_value = mock_organizador
    mock_organizador.sede = mock_sede

    # Simulate patch functions
    def aplicar_side_effect(*args, **kwargs) -> bool:
        dict_erros = args[3]
        dict_erros["organizador"] = {"nome": {"error": "invalid"}}
        return False

    mock_aplicar.side_effect = aplicar_side_effect

    with pytest.raises(ValidacaoError) as excinfo:
        service_atualizar_organizador(3, {"nome": "", "sede": {}})
    assert "organizador" in str(excinfo.value)


def test_service_atualizar_organizador_db_error(mock_patch_and_forms):
    mock_obter, mock_aplicar = mock_patch_and_forms
    mock_organizador = MagicMock()
    mock_sede = MagicMock()
    mock_obter.return_value = mock_organizador
    mock_organizador.sede = mock_sede

    mock_aplicar.side_effect = [False, True]
    mock_sede.save.side_effect = DjangoDBError("db error")

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_organizador(4, {"sede": {"rua": "Nova"}})
    assert (
        "Não foi possível atualizar a loja devido a um erro da base de dados."
        in str(excinfo.value)
    )


def test_service_atualizar_organizador_unexpected_error(mock_patch_and_forms):
    mock_obter, mock_aplicar = mock_patch_and_forms
    mock_organizador = MagicMock()
    mock_sede = MagicMock()
    mock_obter.return_value = mock_organizador
    mock_organizador.sede = mock_sede

    mock_aplicar.side_effect = [True, False]
    mock_organizador.save.side_effect = Exception("unexpected")

    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_organizador(5, {"nome": "Novo"})
    assert "Ocorreu um erro inesperado ao atualizar a loja." in str(excinfo.value)


@pytest.fixture
def mock_obter_organizador():
    with patch("services.organizador_service._obter_organizador_por_id") as mock_obter:
        yield mock_obter


def test_service_eliminar_organizador_sucesso(mock_obter_organizador):
    mock_organizador = MagicMock()
    mock_obter_organizador.return_value = mock_organizador

    service_eliminar_organizador(10)

    mock_obter_organizador.assert_called_once_with(10)
    mock_organizador.delete.assert_called_once()


def test_service_eliminar_organizador_db_error(mock_obter_organizador):
    mock_organizador = MagicMock()
    mock_organizador.delete.side_effect = DjangoDBError("db error")
    mock_obter_organizador.return_value = mock_organizador

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_organizador(20)
    assert (
        "Não foi possível eliminar o organizador devido a um erro da base de dados."
        in str(excinfo.value)
    )


def test_service_eliminar_organizador_unexpected_error(mock_obter_organizador):
    mock_organizador = MagicMock()
    mock_organizador.delete.side_effect = Exception("unexpected")
    mock_obter_organizador.return_value = mock_organizador

    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_organizador(30)
    assert "Ocorreu um erro inesperado ao eliminar o organizador." in str(excinfo.value)
