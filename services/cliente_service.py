from __future__ import annotations

from typing import TYPE_CHECKING, Any

from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch

if TYPE_CHECKING:
    from django.db.models import QuerySet

from django.core.exceptions import ObjectDoesNotExist
from django.db import Error as DjangoDBError
from django.db import transaction

from core.excecoes import ValidacaoError
from core.forms.cliente_form import ClienteForm
from core.forms.endereco_form import EnderecoForm
from core.models.cliente_model import ClienteModel


def _obter_cliente_por_id(cliente_id: int) -> ClienteModel:
    """Obtém um cliente pelo ID.

    Args:
        cliente_id (int): ID do cliente.

    Raises:
        ObjectDoesNotExist: Se o cliente com o ID fornecido não for encontrado.

    Returns:
        ClienteModel: Objeto do cliente encontrado.
    """
    try:
        # Usa select_related para carregar os endereços numa única consulta
        return ClienteModel.objects.select_related(
            "endereco_envio", "endereco_faturacao"
        ).get(pk=cliente_id)
    except ClienteModel.DoesNotExist as e:
        msg = f"Não foi encontrado cliente com o ID {cliente_id}."
        raise ObjectDoesNotExist(msg) from e


def service_obter_todos_clientes() -> QuerySet[ClienteModel]:
    """Obtém todos os registos de clientes.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados.

    Returns:
        QuerySet[ClienteModel]: Uma lista com todos os clientes

    """
    try:
        # Usa select_related para carregar os endereços numa única consulta
        return ClienteModel.objects.select_related(
            "endereco_envio", "endereco_faturacao"
        ).all()
    except DjangoDBError as db_err:
        msg = "Não foi possível obter todos os clientes devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err


@transaction.atomic
def service_criar_substituir_cliente(
    dados_cliente: dict[str, Any],
    dados_endereco_envio: dict[str, Any],
    dados_endereco_faturacao: dict[str, Any],
    cliente: ClienteModel | None,
) -> ClienteModel:
    """Cria um novo cliente ou substitui um existente com os dados fornecidos.

    Args:
        dados_cliente (dict[str, Any]): Dados do cliente a ser criado/atualizado.
        dados_endereco_envio (dict[str, Any]): Dados do endereço de envio do cliente.
        dados_endereco_faturacao (dict[str, Any]): Dados do endereço de faturação do cliente.
        cliente (ClienteModel | None): Instância do cliente se for para substituir os dados,
                   None se for para criar um novo cliente.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de criação/substituição.
        ValidacaoError: Se os dados do cliente ou endereços não passarem na validação.

    Returns:
        ClienteModel: O objeto cliente criado ou substituído.
    """
    endereco_envio = None
    endereco_faturacao = None
    if cliente:
        if hasattr(cliente, "endereco_envio"):
            endereco_envio = cliente.endereco_envio
        elif hasattr(cliente, "endereco_faturacao"):
            endereco_faturacao = cliente.endereco_faturacao

    cliente_form = ClienteForm(dados_cliente, instance=cliente)
    endereco_envio_form = EnderecoForm(dados_endereco_envio, instance=endereco_envio)
    endereco_faturacao_form = EnderecoForm(
        dados_endereco_faturacao, instance=endereco_faturacao
    )

    cliente_valido = cliente_form.is_valid()
    endereco_envio_valido = endereco_envio_form.is_valid()
    endereco_faturacao_valido = endereco_faturacao_form.is_valid()

    op = "substituir" if cliente else "criar"
    if cliente_valido:
        try:
            if endereco_envio_valido:
                novo_endereco_envio = endereco_envio_form.save(commit=True)
            if endereco_faturacao_valido:
                novo_endereco_faturacao = endereco_faturacao_form.save(commit=True)
            novo_cliente = cliente_form.save(commit=True)
            novo_cliente.endereco_envio = novo_endereco_envio
            novo_cliente.endereco_faturacao = novo_endereco_faturacao
            novo_cliente.save()
        except DjangoDBError as db_err:
            msg = f"Não foi possível {op} um cliente devido a um erro da base de dados."
            raise RuntimeError(msg) from db_err
        except Exception as e:
            msg = f"Ocorreu um erro inesperado ao {op} o cliente."
            raise RuntimeError(msg) from e
        else:
            return novo_cliente
    else:
        erros_todos = {}
        erros_todos.update(cliente_form.errors.get_json_data())
        erros_todos.update(endereco_envio_form.errors.get_json_data())
        erros_todos.update(endereco_faturacao_form.errors.get_json_data())
        raise ValidacaoError(erros_todos)


@transaction.atomic
def service_atualizar_cliente(
    cliente_id: int, dados_atualizacao: dict[str, Any]
) -> ClienteModel:
    """Atualiza um cliente existente com novos dados.

    Args:
        cliente_id (int): ID do cliente a ser atualizado.
        dados_atualizacao (dict[str, Any]): Contém os campos a serem atualizados

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de atualização.
        ValidacaoError: Se os dados do empregado ou endereço não passarem na validação.

    Returns:
        ClienteModel: O objeto Cliente atualizado.
    """
    cliente = _obter_cliente_por_id(cliente_id)
    endereco_envio = cliente.endereco_envio
    endereco_faturacao = cliente.endereco_faturacao

    cliente_dados_atualizacao = {
        chave: valor
        for chave, valor in dados_atualizacao.items()
        if chave not in {"endereco_envio", "endereco_faturacao"}
    }

    endereco_envio_dados_atualizacao = dados_atualizacao.get("endereco_envio", {})
    endereco_faturacao_dados_atualizacao = dados_atualizacao.get(
        "endereco_faturacao", {}
    )

    dict_erros: dict[str, dict[str, dict[str, str]]] = {}
    cliente_mudou = aplicar_e_validar_patch(
        cliente, ClienteForm, cliente_dados_atualizacao, dict_erros, "cliente"
    )
    if endereco_envio:
        endereco_envio_mudou = aplicar_e_validar_patch(
            endereco_envio,
            EnderecoForm,
            endereco_envio_dados_atualizacao,
            dict_erros,
            "endereco_envio",
        )
    if endereco_faturacao:
        endereco_faturacao_mudou = aplicar_e_validar_patch(
            endereco_faturacao,
            EnderecoForm,
            endereco_faturacao_dados_atualizacao,
            dict_erros,
            "endereco_faturacao",
        )

    if dict_erros:
        raise ValidacaoError(dict_erros)

    try:
        if endereco_envio and endereco_envio_mudou:
            endereco_envio.save()
        if endereco_faturacao and endereco_faturacao_mudou:
            endereco_faturacao.save()
        if cliente_mudou:
            cliente.save()
    except DjangoDBError as db_err:
        msg = "Não foi possível atualizar o cliente devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao cliente o empregado."
        raise RuntimeError(msg) from e
    else:
        return cliente


def service_eliminar_cliente(cliente_id: int) -> None:
    """Elimina um cliente da base de dados pelo ID.

    Args:
        cliente_id (int): O ID do cliente a eliminar.

    Raises:
        RuntimeError: Se ocorrer um erro ao consultar a base de dados ou qualquer outro erro
                      inesperado durante o processo de eliminação.

    Returns:
        bool: True se o cliente foi eliminado, False se o cliente não foi encontrado.
    """
    cliente = _obter_cliente_por_id(cliente_id)
    try:
        cliente.delete()
    except DjangoDBError as db_err:
        msg = "Não foi possível eliminar o cliente devido a um erro da base de dados."
        raise RuntimeError(msg) from db_err
    except Exception as e:
        msg = "Ocorreu um erro inesperado ao eliminar o cliente."
        raise RuntimeError(msg) from e
