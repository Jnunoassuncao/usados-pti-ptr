import pytest
from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError

from services.reparacao_service import (
    _obter_reparacao_por_id,
    service_atualizar_reparacao,
    service_criar_substituir_reparacao,
    service_eliminar_reparacao,
    service_obter_todas_reparacoes,
)


@pytest.mark.django_db
def test_obter_reparacao_por_id_encontra_reparacao(mocker):
    # Arrange
    reparacao_id = 1
    mock_reparacao = mocker.Mock()
    mock_get = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel.objects.get",
        return_value=mock_reparacao,
    )

    # Act
    result = _obter_reparacao_por_id(reparacao_id)

    # Assert
    mock_get.assert_called_once_with(pk=reparacao_id)
    assert result == mock_reparacao


@pytest.mark.django_db
def test_obter_reparacao_por_id_nao_encontrado(mocker):
    # Arrange
    reparacao_id = 999
    does_not_exist = type("DoesNotExist", (Exception,), {})
    mock_get = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel.objects.get",
        side_effect=does_not_exist(),
    )
    mocker.patch(
        "core.models.reparacao_model.ReparacaoModel.DoesNotExist", does_not_exist
    )

    # Act & Assert
    with pytest.raises(ObjectDoesNotExist) as excinfo:
        _obter_reparacao_por_id(reparacao_id)
    assert f"Não foi encontrado reparação com o ID {reparacao_id}." in str(
        excinfo.value
    )
    mock_get.assert_called_once_with(pk=reparacao_id)


@pytest.mark.django_db
def test_service_obter_todas_reparacoes_retorna_lista_serializada(mocker):
    # Arrange
    mock_cliente = mocker.Mock()
    mock_cliente.nome_completo = "João Silva"
    mock_cliente.contacto = "912345678"
    mock_reparacao = mocker.Mock()
    mock_reparacao.cliente = mock_cliente
    mock_reparacao.marca = "Samsung"
    mock_reparacao.modelo = "Galaxy S21"
    mock_reparacao.tipo = "Smartphone"
    mock_reparacao.descricao_problema = "Ecrã partido"
    mock_reparacao.diagnostico = "Substituição de ecrã"
    mock_reparacao.pecas_substituir = "Ecrã"
    mock_reparacao.custo_reparacao = 150.0

    mock_qs = [mock_reparacao]
    mock_select_related = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel.objects.select_related",
        return_value=mocker.Mock(all=mocker.Mock(return_value=mock_qs)),
    )

    # Act
    resultado = service_obter_todas_reparacoes()

    # Assert
    mock_select_related.assert_called_once_with("cliente")
    assert resultado == [
        {
            "cliente": "João Silva",
            "contacto_cliente": "912345678",
            "marca": "Samsung",
            "modelo": "Galaxy S21",
            "tipo": "Smartphone",
            "descricao_problema": "Ecrã partido",
            "diagnostico": "Substituição de ecrã",
            "pecas_substituir": "Ecrã",
            "custo_reparacao": 150.0,
        }
    ]


@pytest.mark.django_db
def test_service_obter_todas_reparacoes_db_error(mocker):
    # Arrange
    mock_select_related = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel.objects.select_related",
        side_effect=DjangoDBError("DB error"),
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_obter_todas_reparacoes()
    assert (
        "Não foi possível obter todas as reparações devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_select_related.assert_called_once_with("cliente")


@pytest.mark.django_db
def test_service_criar_substituir_reparacao_cria_nova(mocker):
    # Arrange
    dados_reparacao = {
        "campo1": "valor1",
        "campo2": "valor2",
    }
    mock_reparacao_instance = mocker.Mock()
    mock_model = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel",
        return_value=mock_reparacao_instance,
    )

    # Act
    result = service_criar_substituir_reparacao(dados_reparacao)

    # Assert
    mock_model.assert_called_once_with(**dados_reparacao)
    mock_reparacao_instance.full_clean.assert_called_once()
    mock_reparacao_instance.save.assert_called_once()
    assert result == mock_reparacao_instance


@pytest.mark.django_db
def test_service_criar_substituir_reparacao_substitui_existente(mocker):
    # Arrange
    dados_reparacao = {
        "campo1": "novo_valor1",
        "campo2": "novo_valor2",
    }
    mock_reparacao_instance = mocker.Mock()
    # Act
    result = service_criar_substituir_reparacao(
        dados_reparacao, reparacao=mock_reparacao_instance
    )

    # Assert
    assert mock_reparacao_instance.campo1 == "novo_valor1"
    assert mock_reparacao_instance.campo2 == "novo_valor2"
    mock_reparacao_instance.full_clean.assert_called_once()
    mock_reparacao_instance.save.assert_called_once()
    assert result == mock_reparacao_instance


@pytest.mark.django_db
def test_service_criar_substituir_reparacao_db_error_on_save(mocker):
    # Arrange
    dados_reparacao = {"campo": "valor"}
    mock_reparacao_instance = mocker.Mock()
    mock_reparacao_instance.full_clean.return_value = None
    mock_reparacao_instance.save.side_effect = DjangoDBError("DB error")
    mock_model = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel",
        return_value=mock_reparacao_instance,
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_reparacao(dados_reparacao)
    assert (
        "Não foi possível criar uma reparação devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_model.assert_called_once_with(**dados_reparacao)
    mock_reparacao_instance.full_clean.assert_called_once()
    mock_reparacao_instance.save.assert_called_once()


@pytest.mark.django_db
def test_service_criar_substituir_reparacao_unexpected_error_on_full_clean(mocker):
    # Arrange
    dados_reparacao = {"campo": "valor"}
    mock_reparacao_instance = mocker.Mock()
    mock_reparacao_instance.full_clean.side_effect = ValueError("Erro inesperado")
    mock_model = mocker.patch(
        "core.models.reparacao_model.ReparacaoModel",
        return_value=mock_reparacao_instance,
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_criar_substituir_reparacao(dados_reparacao)
    assert "Ocorreu um erro inesperado ao criar a reparação." in str(excinfo.value)
    mock_model.assert_called_once_with(**dados_reparacao)
    mock_reparacao_instance.full_clean.assert_called_once()


@pytest.mark.django_db
def test_service_atualizar_reparacao_sucesso(mocker):
    # Arrange
    reparacao_id = 42
    dados_atualizacao = {"campo1": "novo_valor1", "campo2": "novo_valor2"}
    mock_reparacao = mocker.Mock()
    mock_obter = mocker.patch(
        "usados.services.reparacao_service._obter_reparacao_por_id",
        return_value=mock_reparacao,
    )

    # Act
    result = service_atualizar_reparacao(reparacao_id, dados_atualizacao)

    # Assert
    mock_obter.assert_called_once_with(reparacao_id)
    assert mock_reparacao.campo1 == "novo_valor1"
    assert mock_reparacao.campo2 == "novo_valor2"
    mock_reparacao.full_clean.assert_called_once()
    mock_reparacao.save.assert_called_once()
    assert result == mock_reparacao


@pytest.mark.django_db
def test_service_atualizar_reparacao_db_error(mocker):
    # Arrange
    reparacao_id = 42
    dados_atualizacao = {"campo": "valor"}
    mock_reparacao = mocker.Mock()
    mock_reparacao.full_clean.return_value = None
    mock_reparacao.save.side_effect = DjangoDBError("DB error")
    mocker.patch(
        "usados.services.reparacao_service._obter_reparacao_por_id",
        return_value=mock_reparacao,
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_reparacao(reparacao_id, dados_atualizacao)
    assert (
        "Não foi possível atualizar a reparação devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_reparacao.full_clean.assert_called_once()
    mock_reparacao.save.assert_called_once()


@pytest.mark.django_db
def test_service_atualizar_reparacao_unexpected_error_on_full_clean(mocker):
    # Arrange
    reparacao_id = 42
    dados_atualizacao = {"campo": "valor"}
    mock_reparacao = mocker.Mock()
    mock_reparacao.full_clean.side_effect = ValueError("Erro inesperado")
    mocker.patch(
        "usados.services.reparacao_service._obter_reparacao_por_id",
        return_value=mock_reparacao,
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_atualizar_reparacao(reparacao_id, dados_atualizacao)
    assert "Ocorreu um erro inesperado ao atualizar a reparação." in str(excinfo.value)
    mock_reparacao.full_clean.assert_called_once()
    mock_reparacao.save.assert_not_called()


@pytest.mark.django_db
def test_service_eliminar_reparacao_sucesso(mocker):
    # Arrange
    reparacao_id = 123
    mock_reparacao = mocker.Mock()
    mock_obter = mocker.patch(
        "usados.services.reparacao_service._obter_reparacao_por_id",
        return_value=mock_reparacao,
    )

    # Act
    service_eliminar_reparacao(reparacao_id)

    # Assert
    mock_obter.assert_called_once_with(reparacao_id)
    mock_reparacao.delete.assert_called_once()


@pytest.mark.django_db
def test_service_eliminar_reparacao_db_error(mocker):
    # Arrange
    reparacao_id = 456
    mock_reparacao = mocker.Mock()
    mock_reparacao.delete.side_effect = DjangoDBError("DB error")
    mocker.patch(
        "usados.services.reparacao_service._obter_reparacao_por_id",
        return_value=mock_reparacao,
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_reparacao(reparacao_id)
    assert (
        "Não foi possível eliminar a reparação devido a um erro da base de dados."
        in str(excinfo.value)
    )
    mock_reparacao.delete.assert_called_once()


@pytest.mark.django_db
def test_service_eliminar_reparacao_unexpected_error(mocker):
    # Arrange
    reparacao_id = 789
    mock_reparacao = mocker.Mock()
    mock_reparacao.delete.side_effect = ValueError("Erro inesperado")
    mocker.patch(
        "usados.services.reparacao_service._obter_reparacao_por_id",
        return_value=mock_reparacao,
    )

    # Act & Assert
    with pytest.raises(RuntimeError) as excinfo:
        service_eliminar_reparacao(reparacao_id)
    assert "Ocorreu um erro inesperado ao eliminar a reparação." in str(excinfo.value)
    mock_reparacao.delete.assert_called_once()
