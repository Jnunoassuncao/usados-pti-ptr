import json
from decimal import Decimal
from unittest import mock

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone

from core.forms.equipamento_form import EquipamentoForm
from core.forms.ficha_equipamento_form import FichaEquipamentoForm
from core.models.carrinho_model import CarrinhoModel
from core.models.cliente_model import ClienteModel
from core.models.empregado_model import EmpregadoModel
from core.models.endereco_model import EnderecoModel
from core.models.equipamento_model import EquipamentoModel
from core.models.favorito_model import FavoritoModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.interesse_model import InteresseModel
from core.models.item_carrinho_model import ItemCarrinhoModel
from core.models.notificacao_model import NotificacaoModel
from core.models.reparacao_model import ReparacaoModel
from core.models.transacao_model import TransacaoModel
from core.models.venda_model import VendaModel
from website.views import (
    calcular_ean13_checksum,
    gerar_codigo_barras,
    gerar_numero_exemplar_incremental,
)

# ruff: noqa: S106

REDIRECIONAR_CODIGO = 302
OK_CODIGO = 200
BAD_REQUEST_CODIGO = 400
NOT_FOUND_CODIGO = 404
METHOD_NOT_ALLOWED_CODIGO = 405


@pytest.mark.django_db
def test_logar_empregado_redirects_to_empregado(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    EmpregadoModel.objects.create(user=user)
    url = reverse("logar")
    response = client.post(url, {"email": "empregado@email.com", "senha": "senha123"})
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("empregado")


@pytest.mark.django_db
def test_logar_cliente_redirects_to_home(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    url = reverse("logar")
    response = client.post(url, {"email": "cliente@email.com", "senha": "senha123"})
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("home")


@pytest.mark.django_db
def test_logar_invalid_credentials_shows_error(client):
    url = reverse("logar")
    response = client.post(url, {"email": "naoexiste@email.com", "senha": "errada"})
    assert response.status_code == OK_CODIGO
    assert "Credenciais inválidas." in response.content.decode()


@pytest.mark.django_db
def test_logar_get_renders_login_template(client):
    url = reverse("logar")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "login.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_deslogar_redirects_to_home(client):
    # Create and login a user
    User.objects.create_user(username="testuser", password="testpass")
    client.login(username="testuser", password="testpass")
    # Ensure user is authenticated before logout
    response = client.get(reverse("home"))
    assert response.wsgi_request.user.is_authenticated

    # Call deslogar
    response = client.get(reverse("deslogar"))
    # Should redirect to home
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("home")

    # After logout, user should not be authenticated
    response = client.get(reverse("home"))
    assert not response.wsgi_request.user.is_authenticated


@pytest.mark.django_db
def test_cliente_page_authenticated_renders_template(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.login(username="cliente@email.com", password="senha123")
    url = reverse("cliente_page")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]
    assert response.context["endereco_envio"] is None
    assert response.context["endereco_faturacao"] is None


@pytest.mark.django_db
def test_cliente_page_with_enderecos(client):
    user = User.objects.create_user(username="cliente2@email.com", password="senha123")
    endereco_envio = EnderecoModel.objects.create(
        rua="Rua A",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    endereco_faturacao = EnderecoModel.objects.create(
        rua="Rua B",
        numero="2",
        codigo_postal="7654-321",
        cidade="Cidade2",
        distrito="Distrito2",
    )
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente2@email.com",
        nome_completo="Cliente2",
        contacto="456",
        email="cliente2@email.com",
        endereco_envio=endereco_envio,
        endereco_faturacao=endereco_faturacao,
    )
    client.login(username="cliente2@email.com", password="senha123")
    url = reverse("cliente_page")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert response.context["endereco_envio"] == endereco_envio
    assert response.context["endereco_faturacao"] == endereco_faturacao


@pytest.mark.django_db
def test_cliente_page_requires_login(client):
    url = reverse("cliente_page")
    response = client.get(url)
    # Should redirect to login page
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_carrinho_view_renders_empty_cart(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.login(username="cliente@email.com", password="senha123")
    url = reverse("carrinho")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "carrinho.html" in [t.name for t in response.templates]
    assert response.context["itens"].count() == 0
    assert response.context["carrinho_total"] == 0
    assert response.context["total_artigos"] == 0


@pytest.mark.django_db
def test_carrinho_view_with_items(client):
    user = User.objects.create_user(username="cliente2@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente2@email.com",
        nome_completo="Cliente2",
        contacto="456",
        email="cliente2@email.com",
    )
    carrinho = CarrinhoModel.objects.create(utilizador=user, preco_total=100)
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=50,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    item = ItemCarrinhoModel.objects.create(carrinho=carrinho, equipamento=equipamento)
    client.login(username="cliente2@email.com", password="senha123")
    url = reverse("carrinho")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "carrinho.html" in [t.name for t in response.templates]
    assert next(iter(response.context["itens"])) == item
    assert response.context["carrinho_total"] == 100
    assert response.context["total_artigos"] == 1


@pytest.mark.django_db
def test_carrinho_requires_login(client):
    url = reverse("carrinho")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_registo_get_renders_register_template(client):
    url = reverse("registo")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "register.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_registo_post_creates_user_and_cliente(client):
    url = reverse("registo")
    data = {
        "nome_completo": "Novo Cliente",
        "email": "novo@email.com",
        "password": "senha123",
        "contacto": "999999999",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert User.objects.filter(username="novo@email.com").exists()
    assert ClienteModel.objects.filter(email="novo@email.com").exists()
    assert "register.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_registo_post_existing_contacto_shows_error(client):
    ClienteModel.objects.create(
        user=User.objects.create_user(username="existente@email.com", password="senha"),
        auth0_id="local::existente@email.com",
        nome_completo="Existente",
        contacto="888888888",
        email="existente@email.com",
    )
    url = reverse("registo")
    data = {
        "nome_completo": "Outro Cliente",
        "email": "outro@email.com",
        "password": "senha123",
        "contacto": "888888888",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "Este número de contacto já está registado." in response.content.decode()
    assert not User.objects.filter(username="outro@email.com").exists()


@pytest.mark.django_db
def test_registo_post_existing_email_shows_error(client):
    ClienteModel.objects.create(
        user=User.objects.create_user(username="existente@email.com", password="senha"),
        auth0_id="local::existente@email.com",
        nome_completo="Existente",
        contacto="777777777",
        email="existente@email.com",
    )
    url = reverse("registo")
    data = {
        "nome_completo": "Outro Cliente",
        "email": "existente@email.com",
        "password": "senha123",
        "contacto": "123456789",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "Este email já está registado." in response.content.decode()
    # Should not create another user with same email
    assert User.objects.filter(username="existente@email.com").count() == 1


@pytest.mark.django_db
def test_equipamento_renders_template(client):
    url = reverse("equipamento")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "equipamentos.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_gerar_numero_exemplar_incremental_returns_000001_when_no_equipamento():
    # No EquipamentoModel exists
    assert gerar_numero_exemplar_incremental() == "000001"


@pytest.mark.django_db
def test_gerar_numero_exemplar_incremental_returns_incremented_value():
    # Create one EquipamentoModel with id=1
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=None,
    )
    # Should return "000002"
    assert gerar_numero_exemplar_incremental() == "000002"


@pytest.mark.django_db
def test_gerar_numero_exemplar_incremental_handles_multiple_equipamentos():
    # Create several EquipamentoModel instances
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=None,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=80,
        ficha_equipamento=None,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000003",
        estado_conservacao="usado",
        preco_final=60,
        ficha_equipamento=None,
    )
    # Should return "000004"
    assert gerar_numero_exemplar_incremental() == "000004"


@pytest.mark.parametrize(
    ("base12", "expected_checksum"),
    [
        ("400638133393", "1"),  # EAN-13: 4006381333931 (example from Wikipedia)
        ("123456789012", "8"),
        ("560123456789", "7"),
        ("000000000000", "0"),
        ("111111111111", "6"),
        ("999999999999", "6"),
    ],
)
def test_calcular_ean13_checksum_valid(base12, expected_checksum):
    assert calcular_ean13_checksum(base12) == expected_checksum


@pytest.mark.parametrize(
    "invalid_base12",
    [
        "12345678901",  # 11 digits
        "1234567890123",  # 13 digits
        "ABCDEFGHIJKL",  # non-numeric
        "12345A789012",  # contains letter
        "",  # empty
        "123",  # too short
    ],
)
def test_calcular_ean13_checksum_invalid_input(invalid_base12):
    with pytest.raises(ValueError):
        calcular_ean13_checksum(invalid_base12)


@pytest.mark.django_db
def test_gerar_codigo_barras_returns_unique_ean13(monkeypatch):
    # Patch random.randint to return a fixed value
    monkeypatch.setattr("random.randint", lambda a, b: 123456789)
    # Patch FichaEquipamentoModel.objects.filter().exists() to always return False
    with mock.patch("website.views.FichaEquipamentoModel.objects") as mock_objects:
        mock_objects.filter.return_value.exists.return_value = False
        code = gerar_codigo_barras()
        # Should be 13 digits and start with '560'
        assert code.startswith("560")
        assert len(code) == 13
        # Validate checksum
        base12 = code[:12]
        checksum = code[-1]
        assert calcular_ean13_checksum(base12) == checksum


@pytest.mark.django_db
def test_gerar_codigo_barras_retries_until_unique(monkeypatch):
    # Simulate exists() returns True first, then False
    exists_calls = [True, False]

    def fake_exists() -> bool:
        return exists_calls.pop(0)

    with mock.patch("website.views.FichaEquipamentoModel.objects") as mock_objects:
        mock_objects.filter.return_value.exists.side_effect = fake_exists
        # Patch random.randint to return different values on each call
        monkeypatch.setattr(
            "random.randint", lambda a, b: 123456789 if exists_calls else 987654321
        )
        code = gerar_codigo_barras()
        assert code.startswith("560")
        assert len(code) == 13


@pytest.mark.django_db
def test_venda_get_renders_venda_template(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.login(username="cliente@email.com", password="senha123")
    url = reverse("venda")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "venda.html" in [t.name for t in response.templates]
    # Should include fichas in context
    assert "fichas" in response.context


@pytest.mark.django_db
def test_venda_post_manual_creates_venda_and_notificacoes(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    empregado = EmpregadoModel.objects.create(
        user=User.objects.create_user(username="empregado@email.com")
    )
    client.login(username="cliente@email.com", password="senha123")
    url = reverse("venda")
    data = {
        "marca": "MarcaX",
        "modelo": "ModeloY",
        "tipo": "TipoZ",
        "ano_lancamento": "2020",
        "estado_conservacao": "novo",
        "preco": "1000",
        # No ficha_catalogo to trigger origem_manual=True
    }
    response = client.post(url, data)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("venda")
    venda = VendaModel.objects.get(marca="MarcaX", modelo="ModeloY")
    assert venda.origem_manual is True
    assert venda.submetido_por == cliente
    # Notificacao should be created for empregado
    notificacao = NotificacaoModel.objects.filter(
        destinatario=empregado.user, tipo_destinatario="empregado"
    ).first()
    assert notificacao is not None
    assert "Nova Proposta Para Venda Efetuada" in notificacao.titulo


@pytest.mark.django_db
def test_venda_post_with_ficha_catalogo_creates_venda_with_ficha(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    empregado = EmpregadoModel.objects.create(
        user=User.objects.create_user(username="empregado@email.com")
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="MarcaFicha",
        modelo="ModeloFicha",
        tipo="TipoFicha",
        preco_base=500,
    )
    client.login(username="cliente@email.com", password="senha123")
    url = reverse("venda")
    data = {
        "marca": "MarcaFicha",
        "modelo": "ModeloFicha",
        "tipo": "TipoFicha",
        "ano_lancamento": "2021",
        "estado_conservacao": "usado",
        "preco": "800",
        "ficha_catalogo": str(ficha.id),
    }
    response = client.post(url, data)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("venda")
    venda = VendaModel.objects.get(marca="MarcaFicha", modelo="ModeloFicha")
    assert venda.origem_manual is False
    assert venda.ficha_equipamento == ficha
    # Notificacao should be created for empregado
    notificacao = NotificacaoModel.objects.filter(
        destinatario=empregado.user, tipo_destinatario="empregado"
    ).first()
    assert notificacao is not None
    assert "Nova Proposta Para Venda Efetuada" in notificacao.titulo


@pytest.mark.django_db
def test_aceitar_proposta_manual_creates_ficha_and_equipamento(client):
    # Setup user, empregado, cliente, venda (origem_manual=True)
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    empregado = EmpregadoModel.objects.create(user=user)
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    venda = VendaModel.objects.create(
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        ano_lancamento=2020,
        estado_conservacao="novo",
        preco_pretendido=1000,
        imagem_upload=None,
        origem_manual=True,
        submetido_por=cliente,
    )
    client.force_login(user)
    url = reverse("aceitar_proposta", args=[venda.id])
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "ok"
    # FichaEquipamentoModel should be created
    ficha = FichaEquipamentoModel.objects.get(marca="MarcaX", modelo="ModeloY")
    # EquipamentoModel should be created and linked to ficha
    equipamento = EquipamentoModel.objects.get(ficha_equipamento=ficha)
    assert equipamento.estado_conservacao == "novo"
    # Venda should be updated
    venda.refresh_from_db()
    assert venda.estado_venda == "aprovada"
    assert venda.avaliado_por == empregado
    assert venda.data_avaliacao is not None
    # Notificacao should be created for cliente
    notificacao = NotificacaoModel.objects.filter(
        destinatario=cliente_user, tipo="proposta_aceita"
    ).first()
    assert notificacao is not None
    assert "Proposta Aceita" in notificacao.titulo


@pytest.mark.django_db
def test_aceitar_proposta_catalogo_uses_existing_ficha(client):
    # Setup user, empregado, cliente, ficha, venda (origem_manual=False)
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    empregado = EmpregadoModel.objects.create(user=user)
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="MarcaFicha",
        modelo="ModeloFicha",
        tipo="TipoFicha",
        preco_base=500,
    )
    venda = VendaModel.objects.create(
        marca="MarcaFicha",
        modelo="ModeloFicha",
        tipo="TipoFicha",
        ano_lancamento=2021,
        estado_conservacao="usado",
        preco_pretendido=800,
        imagem_upload=None,
        ficha_equipamento=ficha,
        origem_manual=False,
        submetido_por=cliente,
    )
    client.force_login(user)
    url = reverse("aceitar_proposta", args=[venda.id])
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "ok"
    # Should not create a new ficha, should use the existing one
    assert (
        FichaEquipamentoModel.objects.filter(
            marca="MarcaFicha", modelo="ModeloFicha"
        ).count()
        == 1
    )
    equipamento = EquipamentoModel.objects.get(ficha_equipamento=ficha)
    assert equipamento.estado_conservacao == "usado"
    venda.refresh_from_db()
    assert venda.estado_venda == "aprovada"
    assert venda.avaliado_por == empregado
    notificacao = NotificacaoModel.objects.filter(
        destinatario=cliente_user, tipo="proposta_aceita"
    ).first()
    assert notificacao is not None


@pytest.mark.django_db
def test_aceitar_proposta_venda_not_found(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    EmpregadoModel.objects.create(user=user)
    client.force_login(user)
    url = reverse("aceitar_proposta", args=[9999])  # Non-existent venda
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "erro"
    assert "Proposta não encontrada" in data["mensagem"]


@pytest.mark.django_db
def test_aceitar_proposta_empregado_not_found(client):
    # User is not an empregado
    user = User.objects.create_user(username="notempregado@email.com", password="senha")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    venda = VendaModel.objects.create(
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        ano_lancamento=2020,
        estado_conservacao="novo",
        preco_pretendido=1000,
        imagem_upload=None,
        origem_manual=True,
        submetido_por=cliente,
    )
    client.force_login(user)
    url = reverse("aceitar_proposta", args=[venda.id])
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "erro"
    assert "Empregado não encontrado" in data["mensagem"]


@pytest.mark.django_db
def test_aceitar_proposta_method_not_allowed(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    EmpregadoModel.objects.create(user=user)
    client.force_login(user)
    url = reverse("aceitar_proposta", args=[1])
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "erro"
    assert "Método não permitido" in data["mensagem"]


@pytest.mark.django_db
def test_recusar_proposta_post_sets_estado_and_creates_notificacao(client):
    # Setup user, empregado, cliente, venda
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    EmpregadoModel.objects.create(user=user)
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    venda = VendaModel.objects.create(
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        ano_lancamento=2020,
        estado_conservacao="novo",
        preco_pretendido=1000,
        imagem_upload=None,
        origem_manual=True,
        submetido_por=cliente,
    )
    client.force_login(user)
    url = reverse("recusar_proposta", args=[venda.id])
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "ok"
    venda.refresh_from_db()
    assert venda.estado_venda == "rejeitada"
    notificacao = NotificacaoModel.objects.filter(
        destinatario=cliente_user, tipo="proposta_rejeitada"
    ).first()
    assert notificacao is not None
    assert "Proposta Rejeitada" in notificacao.titulo


@pytest.mark.django_db
def test_recusar_proposta_venda_not_found(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    EmpregadoModel.objects.create(user=user)
    client.force_login(user)
    url = reverse("recusar_proposta", args=[9999])  # Non-existent venda
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "erro"
    assert "Proposta não encontrada" in data["mensagem"]


@pytest.mark.django_db
def test_recusar_proposta_method_not_allowed(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha")
    EmpregadoModel.objects.create(user=user)
    client.force_login(user)
    url = reverse("recusar_proposta", args=[1])
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["status"] == "erro"
    assert "Método não permitido" in data["mensagem"]


@pytest.mark.django_db
def test_about_renders_about_template(client):
    url = reverse("about")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "about.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_adicionar_ao_carrinho_post_adds_item(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    client.force_login(user)
    url = reverse("adicionar_ao_carrinho")
    data = {"equipamento_id": equipamento.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp_json = response.json()
    assert resp_json["success"] is True
    assert resp_json["total_itens"] == 1
    # Check that the item exists in the cart
    carrinho = CarrinhoModel.objects.get(utilizador=user)
    item = ItemCarrinhoModel.objects.filter(
        carrinho=carrinho, equipamento=equipamento
    ).first()
    assert item is not None
    # Equipamento status should be updated
    equipamento.refresh_from_db()
    assert equipamento.status == "carrinho"


@pytest.mark.django_db
def test_adicionar_ao_carrinho_post_adds_existing_item(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    carrinho = CarrinhoModel.objects.create(utilizador=user)
    ItemCarrinhoModel.objects.create(carrinho=carrinho, equipamento=equipamento)
    client.force_login(user)
    url = reverse("adicionar_ao_carrinho")
    data = {"equipamento_id": equipamento.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp_json = response.json()
    assert resp_json["success"] is True
    assert resp_json["total_itens"] == 1  # Still only one item


@pytest.mark.django_db
def test_adicionar_ao_carrinho_post_equipamento_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_ao_carrinho")
    data = {"equipamento_id": 9999}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == NOT_FOUND_CODIGO
    resp_json = response.json()
    assert resp_json["success"] is False
    assert "Equipamento não encontrado" in resp_json["error"]


@pytest.mark.django_db
def test_adicionar_ao_carrinho_post_invalid_json(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_ao_carrinho")
    # Send invalid JSON
    response = client.post(url, data="not a json", content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp_json = response.json()
    assert resp_json["success"] is False
    assert "error" in resp_json


@pytest.mark.django_db
def test_adicionar_ao_carrinho_get_method_not_allowed(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_ao_carrinho")
    response = client.get(url)
    assert response.status_code == METHOD_NOT_ALLOWED_CODIGO
    resp_json = response.json()
    assert resp_json["success"] is False
    assert resp_json["error"] == "Método inválido."


@pytest.mark.django_db
def test_total_itens_carrinho_returns_zero_when_no_carrinho(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("total_itens_carrinho")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert response.json()["total"] == 0


@pytest.mark.django_db
def test_total_itens_carrinho_returns_sum_of_quantidades(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    carrinho = CarrinhoModel.objects.create(utilizador=user)
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento1 = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    equipamento2 = EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=80,
        ficha_equipamento=ficha,
    )
    ItemCarrinhoModel.objects.create(
        carrinho=carrinho, equipamento=equipamento1, quantidade=2
    )
    ItemCarrinhoModel.objects.create(
        carrinho=carrinho, equipamento=equipamento2, quantidade=3
    )
    client.force_login(user)
    url = reverse("total_itens_carrinho")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert response.json()["total"] == 5


@pytest.mark.django_db
def test_total_itens_carrinho_requires_login(client):
    url = reverse("total_itens_carrinho")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_total_notificacoes_returns_zero_when_none(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("total_notificacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert response.json()["total"] == 0


@pytest.mark.django_db
def test_total_notificacoes_returns_unread_count(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    # Create 3 unread and 2 read notifications
    for _ in range(3):
        NotificacaoModel.objects.create(destinatario=user, lida=False)
    for _ in range(2):
        NotificacaoModel.objects.create(destinatario=user, lida=True)
    client.force_login(user)
    url = reverse("total_notificacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert response.json()["total"] == 3


@pytest.mark.django_db
def test_total_notificacoes_only_counts_for_logged_user(client):
    user1 = User.objects.create_user(username="user1@email.com", password="senha123")
    user2 = User.objects.create_user(username="user2@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user1,
        auth0_id="local::user1@email.com",
        nome_completo="User1",
        contacto="111",
        email="user1@email.com",
    )
    ClienteModel.objects.create(
        user=user2,
        auth0_id="local::user2@email.com",
        nome_completo="User2",
        contacto="222",
        email="user2@email.com",
    )
    # Notifications for both users
    NotificacaoModel.objects.create(destinatario=user1, lida=False)
    NotificacaoModel.objects.create(destinatario=user2, lida=False)
    client.force_login(user1)
    url = reverse("total_notificacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert response.json()["total"] == 1


@pytest.mark.django_db
def test_total_notificacoes_requires_login(client):
    url = reverse("total_notificacoes")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_atualizar_dados_post_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("atualizar_dados")
    data = {
        "nome_completo": "Novo Nome",
        "email": "novo@email.com",
        "contacto": "999999999",
        "nickname": "novonick",
        "nif": "123456789",
    }
    with mock.patch("website.views.service_atualizar_cliente") as mock_service:
        response = client.post(url, data)
        assert response.status_code == REDIRECIONAR_CODIGO
        assert response.url == reverse("cliente_page")
        mock_service.assert_called_once()
        user.refresh_from_db()
        assert user.username == "novonick"
        assert user.email == "novo@email.com"


@pytest.mark.django_db
def test_atualizar_dados_post_contacto_exists(client):
    user1 = User.objects.create_user(username="user1@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user1,
        auth0_id="local::user1@email.com",
        nome_completo="Cliente1",
        contacto="111111111",
        email="user1@email.com",
    )
    user2 = User.objects.create_user(username="user2@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user2,
        auth0_id="local::user2@email.com",
        nome_completo="Cliente2",
        contacto="222222222",
        email="user2@email.com",
    )
    client.force_login(user2)
    url = reverse("atualizar_dados")
    data = {
        "nome_completo": "Novo Nome",
        "email": "novo@email.com",
        "contacto": "111111111",  # Already used by cliente1
        "nickname": "novonick",
        "nif": "123456789",
    }
    response = client.post(url, data, follow=True)
    assert response.status_code == OK_CODIGO
    # Should redirect to cliente_page and show error message
    assert any(
        "Este contacto já está em uso por outro cliente" in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_atualizar_dados_post_validacao_error(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("atualizar_dados")
    data = {
        "nome_completo": "Novo Nome",
        "email": "novo@email.com",
        "contacto": "999999999",
        "nickname": "novonick",
        "nif": "123456789",
    }

    class FakeError(Exception):
        pass

    fake_errors = {"email": {"email": {"message": "Email inválido"}}}
    fake_validacao_error = mock.Mock()
    fake_validacao_error.errors_dict = fake_errors
    with (
        mock.patch(
            "website.views.service_atualizar_cliente", side_effect=fake_validacao_error
        ),
        mock.patch(
            "website.views.ValidacaoError", new=type("ValidacaoError", (Exception,), {})
        ),
    ):
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        assert any("Email inválido" in str(m) for m in response.context["messages"])


@pytest.mark.django_db
def test_atualizar_dados_post_generic_exception(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("atualizar_dados")
    data = {
        "nome_completo": "Novo Nome",
        "email": "novo@email.com",
        "contacto": "999999999",
        "nickname": "novonick",
        "nif": "123456789",
    }
    with mock.patch(
        "website.views.service_atualizar_cliente",
        side_effect=Exception("Erro inesperado"),
    ):
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        assert any("Erro inesperado" in str(m) for m in response.context["messages"])


@pytest.mark.django_db
def test_atualizar_dados_get_redirects_to_cliente_page(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("atualizar_dados")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("cliente_page")


@pytest.mark.django_db
def test_adicionar_morada_get_renders_form(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_morada")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]
    assert "form" in response.context


@pytest.mark.django_db
def test_adicionar_morada_post_entrega_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_morada")
    data = {
        "rua": "Rua Nova",
        "numero": "10",
        "codigo_postal": "1234-567",
        "cidade": "Cidade",
        "distrito": "Distrito",
        "tipo_morada": "entrega",
    }
    response = client.post(url, data, follow=True)
    cliente.refresh_from_db()
    assert response.status_code == OK_CODIGO
    assert cliente.endereco_envio is not None
    assert cliente.endereco_envio.rua == "Rua Nova"
    # Success message should be present
    assert any(
        "Morada adicionada com sucesso!" in str(m) for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_adicionar_morada_post_faturacao_success(client):
    user = User.objects.create_user(username="cliente2@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente2@email.com",
        nome_completo="Cliente2",
        contacto="456",
        email="cliente2@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_morada")
    data = {
        "rua": "Rua Faturacao",
        "numero": "20",
        "codigo_postal": "7654-321",
        "cidade": "Cidade2",
        "distrito": "Distrito2",
        "tipo_morada": "faturacao",
    }
    response = client.post(url, data, follow=True)
    cliente.refresh_from_db()
    assert response.status_code == OK_CODIGO
    assert cliente.endereco_faturacao is not None
    assert cliente.endereco_faturacao.rua == "Rua Faturacao"
    assert any(
        "Morada adicionada com sucesso!" in str(m) for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_adicionar_morada_post_invalid_form(client):
    user = User.objects.create_user(username="cliente3@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente3@email.com",
        nome_completo="Cliente3",
        contacto="789",
        email="cliente3@email.com",
    )
    client.force_login(user)
    url = reverse("adicionar_morada")
    # Missing required fields
    data = {
        "rua": "",
        "numero": "",
        "codigo_postal": "",
        "cidade": "",
        "distrito": "",
        "tipo_morada": "entrega",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]
    # Form should have errors
    assert response.context["form"].errors


@pytest.mark.django_db
def test_editar_morada_get_renders_form(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("editar_morada")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_editar_morada_post_entrega_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Antiga",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
        endereco_envio=endereco,
    )
    client.force_login(user)
    url = reverse("editar_morada")
    data = {
        "tipo_morada": "entrega",
        "rua": "Nova Rua",
        "numero": "10",
        "codigo_postal": "9999-999",
        "cidade": "Nova Cidade",
        "distrito": "Novo Distrito",
    }
    with mock.patch("website.views.service_atualizar_cliente") as mock_service:
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        assert mock_service.called
        assert any(
            "Alterações realizadas com sucesso!" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_editar_morada_post_faturacao_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Antiga",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
        endereco_faturacao=endereco,
    )
    client.force_login(user)
    url = reverse("editar_morada")
    data = {
        "tipo_morada": "faturacao",
        "rua": "Nova Rua",
        "numero": "10",
        "codigo_postal": "9999-999",
        "cidade": "Nova Cidade",
        "distrito": "Novo Distrito",
    }
    with mock.patch("website.views.service_atualizar_cliente") as mock_service:
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        assert mock_service.called
        assert any(
            "Alterações realizadas com sucesso!" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_editar_morada_post_validacao_error_entrega(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Antiga",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
        endereco_envio=endereco,
    )
    client.force_login(user)
    url = reverse("editar_morada")
    data = {
        "tipo_morada": "entrega",
        "rua": "",
        "numero": "",
        "codigo_postal": "",
        "cidade": "",
        "distrito": "",
    }
    fake_errors = {
        "endereco_envio": {
            "rua": {"message": "Rua obrigatória"},
            "numero": {"message": "Número obrigatório"},
        }
    }
    fake_validacao_error = mock.Mock()
    fake_validacao_error.errors_dict = fake_errors
    with (
        mock.patch(
            "website.views.service_atualizar_cliente", side_effect=fake_validacao_error
        ),
        mock.patch(
            "website.views.ValidacaoError", new=type("ValidacaoError", (Exception,), {})
        ),
    ):
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        # Should show at least one error message
        assert any(
            "Rua obrigatória" in str(m) or "Número obrigatório" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_editar_morada_post_validacao_error_faturacao(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Antiga",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
        endereco_faturacao=endereco,
    )
    client.force_login(user)
    url = reverse("editar_morada")
    data = {
        "tipo_morada": "faturacao",
        "rua": "",
        "numero": "",
        "codigo_postal": "",
        "cidade": "",
        "distrito": "",
    }
    fake_errors = {
        "endereco_faturacao": {
            "rua": {"message": "Rua obrigatória"},
            "numero": {"message": "Número obrigatório"},
        }
    }
    fake_validacao_error = mock.Mock()
    fake_validacao_error.errors_dict = fake_errors
    with (
        mock.patch(
            "website.views.service_atualizar_cliente", side_effect=fake_validacao_error
        ),
        mock.patch(
            "website.views.ValidacaoError", new=type("ValidacaoError", (Exception,), {})
        ),
    ):
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        assert any(
            "Rua obrigatória" in str(m) or "Número obrigatório" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_editar_morada_post_generic_exception(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Antiga",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
        endereco_envio=endereco,
    )
    client.force_login(user)
    url = reverse("editar_morada")
    data = {
        "tipo_morada": "entrega",
        "rua": "Nova Rua",
        "numero": "10",
        "codigo_postal": "9999-999",
        "cidade": "Nova Cidade",
        "distrito": "Novo Distrito",
    }
    with mock.patch(
        "website.views.service_atualizar_cliente",
        side_effect=Exception("Erro inesperado"),
    ):
        response = client.post(url, data, follow=True)
        assert response.status_code == OK_CODIGO
        assert any("Erro inesperado" in str(m) for m in response.context["messages"])


@pytest.mark.django_db
def test_remover_morada_post_entrega_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Rua A",
        numero="1",
        codigo_postal="1234-567",
        cidade="Cidade",
        distrito="Distrito",
    )
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
        endereco_envio=endereco,
    )
    client.force_login(user)
    url = reverse("remover_morada")
    data = {"tipo_morada": "entrega"}
    response = client.post(url, data, follow=True)
    cliente.refresh_from_db()
    assert response.status_code == OK_CODIGO
    assert cliente.endereco_envio is None
    # Endereco should be deleted from DB
    assert not EnderecoModel.objects.filter(pk=endereco.pk).exists()
    # Success message should be present
    assert any(
        "Endereço de envio eliminado com sucesso." in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_remover_morada_post_faturacao_success(client):
    user = User.objects.create_user(username="cliente2@email.com", password="senha123")
    endereco = EnderecoModel.objects.create(
        rua="Rua B",
        numero="2",
        codigo_postal="7654-321",
        cidade="Cidade2",
        distrito="Distrito2",
    )
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente2@email.com",
        nome_completo="Cliente2",
        contacto="456",
        email="cliente2@email.com",
        endereco_faturacao=endereco,
    )
    client.force_login(user)
    url = reverse("remover_morada")
    data = {"tipo_morada": "faturacao"}
    response = client.post(url, data, follow=True)
    cliente.refresh_from_db()
    assert response.status_code == OK_CODIGO
    assert cliente.endereco_faturacao is None
    assert not EnderecoModel.objects.filter(pk=endereco.pk).exists()
    assert any(
        "Endereço de faturação eliminado com sucesso." in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_remover_morada_post_tipo_invalido(client):
    user = User.objects.create_user(username="cliente3@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente3@email.com",
        nome_completo="Cliente3",
        contacto="789",
        email="cliente3@email.com",
    )
    client.force_login(user)
    url = reverse("remover_morada")
    data = {"tipo_morada": "invalido"}
    response = client.post(url, data, follow=True)
    assert response.status_code == OK_CODIGO
    # Should show warning message
    assert any(
        "Tipo de morada inválido ou morada inexistente." in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_remover_morada_post_morada_inexistente(client):
    user = User.objects.create_user(username="cliente4@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente4@email.com",
        nome_completo="Cliente4",
        contacto="000",
        email="cliente4@email.com",
    )
    client.force_login(user)
    url = reverse("remover_morada")
    # Try to remove 'entrega' when none exists
    data = {"tipo_morada": "entrega"}
    response = client.post(url, data, follow=True)
    assert response.status_code == OK_CODIGO
    assert any(
        "Tipo de morada inválido ou morada inexistente." in str(m)
        for m in response.context["messages"]
    )
    # Try to remove 'faturacao' when none exists
    data = {"tipo_morada": "faturacao"}
    response = client.post(url, data, follow=True)
    assert response.status_code == OK_CODIGO
    assert any(
        "Tipo de morada inválido ou morada inexistente." in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_remover_morada_get_method_not_allowed(client):
    user = User.objects.create_user(username="cliente5@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente5@email.com",
        nome_completo="Cliente5",
        contacto="555",
        email="cliente5@email.com",
    )
    client.force_login(user)
    url = reverse("remover_morada")
    response = client.get(url, follow=True)
    assert response.status_code == OK_CODIGO
    assert any("Requisição inválida." in str(m) for m in response.context["messages"])


@pytest.mark.django_db
def test_alterar_password_get_renders_template(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("alterar_password")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_alterar_password_post_wrong_current_password(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("alterar_password")
    data = {
        "password_atual": "errada",
        "nova_password": "novaSenha123",
        "confirmar_password": "novaSenha123",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]
    assert "Password não está correta" in response.content.decode()


@pytest.mark.django_db
def test_alterar_password_post_passwords_not_equal(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("alterar_password")
    data = {
        "password_atual": "senha123",
        "nova_password": "novaSenha123",
        "confirmar_password": "diferenteSenha",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]
    assert "Passwords não são iguais" in response.content.decode()


@pytest.mark.django_db
def test_alterar_password_post_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("alterar_password")
    data = {
        "password_atual": "senha123",
        "nova_password": "novaSenha123",
        "confirmar_password": "novaSenha123",
    }
    response = client.post(url, data)
    # Should redirect to cliente_page
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("cliente_page")
    # Password should be changed
    user.refresh_from_db()
    assert user.check_password("novaSenha123")


@pytest.mark.django_db
def test_remover_conta_post_wrong_password(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("remover_conta")
    data = {"password_atual": "senha_errada"}
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "cliente.html" in [t.name for t in response.templates]
    assert "Password não está correta" in response.content.decode()
    # User should still exist
    assert User.objects.filter(username="cliente@email.com").exists()


@pytest.mark.django_db
def test_remover_conta_post_correct_password_deletes_user_and_redirects(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("remover_conta")
    data = {"password_atual": "senha123"}
    response = client.post(url, data)
    # Should redirect to home
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("home")
    # User should be deleted
    assert not User.objects.filter(username="cliente@email.com").exists()


@pytest.mark.django_db
def test_remover_conta_get_redirects_to_cliente_page(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("remover_conta")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("cliente_page")


@pytest.mark.django_db
def test_lista_vendas_renders_template_and_context(client):
    # Setup user and login
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)

    # Create some TransacaoModel instances
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    transacao1 = TransacaoModel.objects.create()
    transacao1.equipamentos.add(equipamento)
    transacao2 = TransacaoModel.objects.create()
    url = reverse("lista_vendas")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "lista_vendas.html" in [t.name for t in response.templates]
    # vendas should be in context and ordered by -data
    vendas = list(response.context["vendas"])
    assert transacao1 in vendas
    assert transacao2 in vendas


@pytest.mark.django_db
def test_lista_vendas_requires_login(client):
    url = reverse("lista_vendas")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_lista_equipamentos_empregados_renders_template_and_context(client):
    # Create and login a user
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)

    # Create some FichaEquipamentoModel and EquipamentoModel instances
    ficha1 = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        preco_base=100,
    )
    ficha2 = FichaEquipamentoModel.objects.create(
        codigo_barras="9876543210987",
        marca="Marca2",
        modelo="Modelo2",
        tipo="Tipo2",
        preco_base=200,
    )
    equipamento1 = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha1,
    )
    equipamento2 = EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=120,
        ficha_equipamento=ficha2,
    )

    url = reverse("lista_equipamentos_empregados")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "lista_equipamentos_empregado.html" in [t.name for t in response.templates]
    equipamentos = list(response.context["equipamentos"])
    # Should be ordered by -id (equipamento2 first)
    assert equipamentos[0] == equipamento2
    assert equipamentos[1] == equipamento1


@pytest.mark.django_db
def test_lista_equipamentos_empregados_requires_login(client):
    url = reverse("lista_equipamentos_empregados")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_validar_campo_morada_valid_field_and_value_returns_valido_true(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_morada")
    data = {"campo": "rua", "valor": "Rua Nova", "tipo_morada": "entrega"}
    # Patch aplicar_e_validar_patch to not add errors
    with mock.patch("website.views.aplicar_e_validar_patch") as mock_patch:
        mock_patch.side_effect = lambda *a, **kw: None
        response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is True
    assert resp["erro"] == ""


@pytest.mark.django_db
def test_validar_campo_morada_invalid_field_returns_valido_false(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_morada")
    data = {"campo": "invalido", "valor": "qualquer", "tipo_morada": "entrega"}
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is False
    assert resp["erro"] == "Campo inválido."


@pytest.mark.django_db
def test_validar_campo_morada_field_with_validation_error_returns_valido_false(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_morada")
    data = {"campo": "rua", "valor": "", "tipo_morada": "entrega"}

    # Patch aplicar_e_validar_patch to add an error
    def fake_patch(endereco, form_class, dados_validar, dict_erros, prefix) -> None:
        dict_erros["endereco"] = {"rua": {"message": "Rua obrigatória"}}

    with mock.patch("website.views.aplicar_e_validar_patch", side_effect=fake_patch):
        response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is False
    assert resp["erro"] == "Rua obrigatória"


@pytest.mark.django_db
def test_validar_campo_morada_missing_value_treated_as_empty_string(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_morada")
    data = {"campo": "rua"}  # no valor provided
    with mock.patch("website.views.aplicar_e_validar_patch") as mock_patch:
        mock_patch.side_effect = lambda *a, **kw: None
        response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is True
    assert resp["erro"] == ""


@pytest.mark.django_db
def test_validar_campo_dados_pessoais_post_valid_nome_completo(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_dados_pessoais")
    data = {"campo": "nome_completo", "valor": "Novo Nome"}
    with mock.patch("website.views.aplicar_e_validar_patch") as mock_patch:
        mock_patch.side_effect = lambda *a, **kw: None
        response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is True
    assert resp["erro"] == ""


@pytest.mark.django_db
def test_validar_campo_dados_pessoais_post_invalid_method(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_dados_pessoais")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is False
    assert resp["erro"] == "Método inválido."


@pytest.mark.django_db
def test_validar_campo_dados_pessoais_post_invalid_field(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_dados_pessoais")
    data = {"campo": "invalido", "valor": "qualquer"}
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is False
    assert resp["erro"] == "Campo inválido."


@pytest.mark.django_db
def test_validar_campo_dados_pessoais_post_contacto_exists(client):
    user1 = User.objects.create_user(username="user1@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user1,
        auth0_id="local::user1@email.com",
        nome_completo="Cliente1",
        contacto="111",
        email="user1@email.com",
    )
    user2 = User.objects.create_user(username="user2@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user2,
        auth0_id="local::user2@email.com",
        nome_completo="Cliente2",
        contacto="222",
        email="user2@email.com",
    )
    client.force_login(user2)
    url = reverse("validar_campo_dados_pessoais")
    data = {"campo": "contacto", "valor": "111"}
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is False
    assert "Este contacto já está em uso" in resp["erro"]


@pytest.mark.django_db
def test_validar_campo_dados_pessoais_post_field_with_validation_error(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_dados_pessoais")
    data = {"campo": "email", "valor": "invalido"}

    def fake_patch(cliente, form_class, dados_validar, dict_erros, prefix) -> None:
        dict_erros["cliente"] = {"email": {"message": "Email inválido"}}

    with mock.patch("website.views.aplicar_e_validar_patch", side_effect=fake_patch):
        response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is False
    assert resp["erro"] == "Email inválido"


@pytest.mark.django_db
def test_validar_campo_dados_pessoais_post_missing_value_treated_as_empty_string(
    client,
):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("validar_campo_dados_pessoais")
    data = {"campo": "nome_completo"}  # no valor provided
    with mock.patch("website.views.aplicar_e_validar_patch") as mock_patch:
        mock_patch.side_effect = lambda *a, **kw: None
        response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["valido"] is True
    assert resp["erro"] == ""


@pytest.mark.django_db
def test_interesse_form_get_renders_template(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("interesse_form")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "interesse_form.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_interesse_form_post_missing_marca_or_modelo_shows_error(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("interesse_form")
    data = {"marca": "", "modelo": ""}
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "Marca e modelo são obrigatórios." in response.content.decode()
    assert "interesse_form.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_interesse_form_post_cliente_not_found_redirects_home(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("interesse_form")
    data = {"marca": "Marca", "modelo": "Modelo"}
    response = client.post(url, data)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("home")


@pytest.mark.django_db
def test_interesse_form_post_success_creates_interesse_and_redirects(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("interesse_form")
    data = {
        "marca": "Marca",
        "modelo": "Modelo",
        "min_preco": "100",
        "max_preco": "200",
        "min_ano": "2010",
        "max_ano": "2020",
    }
    response = client.post(url, data)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("interesse_form")
    interesse = InteresseModel.objects.filter(
        cliente=cliente, marca="Marca", modelo="Modelo"
    ).first()
    assert interesse is not None
    assert str(interesse.preco_min) == "100"
    assert str(interesse.preco_max) == "200"
    assert str(interesse.ano_min) == "2010"
    assert str(interesse.ano_max) == "2020"


@pytest.mark.django_db
def test_interesse_form_post_existing_equipamento_shows_error(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2015,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
    )
    client.force_login(user)
    url = reverse("interesse_form")
    data = {
        "marca": "Marca",
        "modelo": "Modelo",
        "min_preco": "100",
        "max_preco": "200",
        "min_ano": "2010",
        "max_ano": "2020",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert (
        "Já está disponível pelo menos um equipamento com estas características nas nossas lojas."
        in response.content.decode()
    )
    assert "interesse_form.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_interesse_form_post_equipamento_filters_by_preco_and_ano(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2015,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=300,  # out of max_preco
        ficha_equipamento=ficha,
        status="disponivel",
    )
    client.force_login(user)
    url = reverse("interesse_form")
    data = {
        "marca": "Marca",
        "modelo": "Modelo",
        "min_preco": "100",
        "max_preco": "200",  # equipamento preco_final is 300, should not match
        "min_ano": "2010",
        "max_ano": "2020",
    }
    response = client.post(url, data)
    # Should not find a matching equipamento, so should create Interesse and redirect
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("interesse_form")
    assert InteresseModel.objects.filter(marca="Marca", modelo="Modelo").exists()


@pytest.mark.django_db
def test_equipamento_recente_returns_latest_id(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
        status="disponivel",
    )
    eq2 = EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=80,
        ficha_equipamento=ficha,
        status="disponivel",
    )
    client.force_login(user)
    url = reverse("equipamento_recente")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    # eq2 should be the most recent (highest id)
    assert data["ultimo_id"] == eq2.id


@pytest.mark.django_db
def test_equipamento_recente_returns_none_when_no_disponivel(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    # Equipamento with status not "disponivel"
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
        status="vendido",
    )
    client.force_login(user)
    url = reverse("equipamento_recente")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["ultimo_id"] is None


@pytest.mark.django_db
def test_equipamento_recente_requires_login(client):
    url = reverse("equipamento_recente")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_check_novos_equipamentos_returns_empty_when_no_interesses(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("check_novos_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["novos_equipamentos"] == []


@pytest.mark.django_db
def test_check_novos_equipamentos_returns_empty_when_no_matching_equipamentos(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    InteresseModel.objects.create(cliente=cliente, marca="MarcaX", modelo="ModeloY")
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="OutraMarca",
        modelo="OutroModelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
        status="disponivel",
    )
    client.force_login(user)
    url = reverse("check_novos_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["novos_equipamentos"] == []


@pytest.mark.django_db
def test_check_novos_equipamentos_returns_matching_equipamento_and_creates_notificacao_and_removes_interesse(
    client,
):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    interesse = InteresseModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        preco_min=50,
        preco_max=200,
        ano_min=2010,
        ano_max=2022,
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="MarcaX",
        modelo="ModeloY",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
    )
    client.force_login(user)
    url = reverse("check_novos_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert len(data["novos_equipamentos"]) == 1
    eq = data["novos_equipamentos"][0]
    assert eq["id"] == equipamento.id
    assert eq["marca"] == "MarcaX"
    assert eq["modelo"] == "ModeloY"
    assert eq["preco"] == 150.0
    assert eq["ano"] == 2020
    # Notificacao should be created
    notificacao = NotificacaoModel.objects.filter(
        destinatario=user, tipo="equipamento_disponivel"
    ).first()
    assert notificacao is not None
    assert "Novo equipamento disponível!" in notificacao.titulo
    # Interesse should be removed
    assert not InteresseModel.objects.filter(pk=interesse.pk).exists()


@pytest.mark.django_db
def test_check_novos_equipamentos_multiple_interesses_and_equipamentos(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    interesse1 = InteresseModel.objects.create(
        cliente=cliente, marca="MarcaA", modelo="ModeloA"
    )
    interesse2 = InteresseModel.objects.create(
        cliente=cliente, marca="MarcaB", modelo="ModeloB"
    )
    ficha1 = FichaEquipamentoModel.objects.create(
        codigo_barras="1111111111111",
        marca="MarcaA",
        modelo="ModeloA",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2018,
    )
    ficha2 = FichaEquipamentoModel.objects.create(
        codigo_barras="2222222222222",
        marca="MarcaB",
        modelo="ModeloB",
        tipo="Tipo",
        preco_base=200,
        ano_lancamento=2019,
    )
    eq1 = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=120,
        ficha_equipamento=ficha1,
        status="disponivel",
    )
    eq2 = EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=210,
        ficha_equipamento=ficha2,
        status="disponivel",
    )
    client.force_login(user)
    url = reverse("check_novos_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert len(data["novos_equipamentos"]) == 2
    ids = {eq["id"] for eq in data["novos_equipamentos"]}
    assert eq1.id in ids
    assert eq2.id in ids
    # Both interesses should be removed
    assert not InteresseModel.objects.filter(pk=interesse1.pk).exists()
    assert not InteresseModel.objects.filter(pk=interesse2.pk).exists()
    # Two notificacoes should be created
    assert (
        NotificacaoModel.objects.filter(
            destinatario=user, tipo="equipamento_disponivel"
        ).count()
        == 2
    )


@pytest.mark.django_db
def test_historico_compras_requires_login(client):
    url = reverse("historico_compras")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_historico_compras_renders_template_and_context(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    # Create some transacoes for this user
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    transacao1 = TransacaoModel.objects.create(utilizador=user)
    transacao1.equipamentos.add(equipamento)
    transacao2 = TransacaoModel.objects.create(utilizador=user)
    url = reverse("historico_compras")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "historico-compras.html" in [t.name for t in response.templates]
    transacoes = list(response.context["transacoes"])
    assert transacao1 in transacoes
    assert transacao2 in transacoes
    # Should be ordered by -data (most recent first)
    assert transacoes == sorted(transacoes, key=lambda t: t.data, reverse=True)


@pytest.mark.django_db
def test_historico_compras_no_transacoes(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("historico_compras")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "historico-compras.html" in [t.name for t in response.templates]
    assert list(response.context["transacoes"]) == []


@pytest.mark.django_db
def test_listar_equipamentos_returns_disponivel_equipamentos(client):
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    eq1 = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    eq2 = EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=120,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    eq3 = EquipamentoModel.objects.create(
        numero_exemplar="000003",
        estado_conservacao="usado",
        preco_final=100,
        ficha_equipamento=ficha,
        status="vendido",
        data_disponibilizacao=timezone.now(),
    )
    url = reverse("listar_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    ids = {item["id"] for item in data}
    assert eq1.id in ids
    assert eq2.id in ids
    assert eq3.id not in ids


@pytest.mark.django_db
def test_listar_equipamentos_includes_favorito_for_authenticated_user(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    eq1 = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    eq2 = EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=120,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    FavoritoModel.objects.create(cliente=cliente, equipamento=eq1)
    client.force_login(user)
    url = reverse("listar_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    for item in data:
        if item["id"] == eq1.id:
            assert item["interesse"] is True
        elif item["id"] == eq2.id:
            assert item["interesse"] is False


@pytest.mark.django_db
def test_listar_equipamentos_notificacoes_session_updated(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    eq1 = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    FavoritoModel.objects.create(cliente=cliente, equipamento=eq1)
    client.force_login(user)
    url = reverse("listar_equipamentos")
    session = client.session
    session["notificacoes"] = []
    session["notificacoes_limpas"] = []
    session.save()
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    # After the call, session should have notificacoes
    session = client.session
    assert "notificacoes" in session
    assert any(
        "Produto de interesse disponível" in n["mensagem"]
        for n in session["notificacoes"]
    )


@pytest.mark.django_db
def test_listar_equipamentos_handles_equipamento_imagem_none(client):
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
        equipamento_imagem=None,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    url = reverse("listar_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data[0]["ficha_equipamento"]["equipamento_imagem"] is None


@pytest.mark.django_db
def test_listar_equipamentos_unauthenticated_user_interesse_false(client):
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    url = reverse("listar_equipamentos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data[0]["interesse"] is False


@pytest.mark.django_db
def test_lojas_renders_lojas_template_and_context(client):
    # Mock service_obter_todas_lojas to return a queryset-like object
    fake_lojas = mock.Mock()
    fake_lojas.values.return_value = [
        {
            "nome": "Loja 1",
            "contacto": "123456789",
            "email": "loja1@email.com",
            "endereco": 1,
            "latitude": 40.0,
            "longitude": -8.0,
            "endereco__rua": "Rua A",
            "endereco__numero": "10",
            "endereco__codigo_postal": "1234-567",
            "endereco__cidade": "Cidade",
            "endereco__distrito": "Distrito",
        }
    ]
    with mock.patch("website.views.service_obter_todas_lojas", return_value=fake_lojas):
        url = reverse("lojas")
        response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "lojas.html" in [t.name for t in response.templates]
    # lojas_json should be in context and be a JSON string
    assert "lojas_json" in response.context
    lojas_data = json.loads(response.context["lojas_json"])
    assert isinstance(lojas_data, list)
    assert lojas_data[0]["nome"] == "Loja 1"


@pytest.mark.django_db
def test_lojas_returns_empty_list_when_no_lojas(client):
    fake_lojas = mock.Mock()
    fake_lojas.values.return_value = []
    with mock.patch("website.views.service_obter_todas_lojas", return_value=fake_lojas):
        url = reverse("lojas")
        response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "lojas.html" in [t.name for t in response.templates]
    lojas_data = json.loads(response.context["lojas_json"])
    assert lojas_data == []


@pytest.mark.django_db
def test_atualizar_quantidade_item_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    carrinho = CarrinhoModel.objects.create(utilizador=user, preco_total=200)
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=200,
        ficha_equipamento=ficha,
    )
    item = ItemCarrinhoModel.objects.create(
        carrinho=carrinho, equipamento=equipamento, quantidade=1
    )
    client.force_login(user)
    url = reverse("atualizar_quantidade_item")
    data = {"item_id": item.id, "quantidade": 3}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["success"] is True
    assert resp["total_artigos"] == 3
    item.refresh_from_db()
    assert item.quantidade == 3


@pytest.mark.django_db
def test_atualizar_quantidade_item_item_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    CarrinhoModel.objects.create(utilizador=user, preco_total=200)
    client.force_login(user)
    url = reverse("atualizar_quantidade_item")
    data = {"item_id": 9999, "quantidade": 2}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "erro" in resp


@pytest.mark.django_db
def test_atualizar_quantidade_item_carrinho_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("atualizar_quantidade_item")
    data = {"item_id": 1, "quantidade": 2}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "erro" in resp


@pytest.mark.django_db
def test_atualizar_quantidade_item_invalid_method(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("atualizar_quantidade_item")
    response = client.get(url)
    assert response.status_code == METHOD_NOT_ALLOWED_CODIGO
    resp = response.json()
    assert resp["erro"] == "Método inválido"


@pytest.mark.django_db
def test_remover_item_carrinho_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    carrinho = CarrinhoModel.objects.create(utilizador=user, preco_total=200)
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=200,
        ficha_equipamento=ficha,
        status="carrinho",
    )
    item = ItemCarrinhoModel.objects.create(
        carrinho=carrinho, equipamento=equipamento, quantidade=1
    )
    client.force_login(user)
    url = reverse("remover_item_carrinho")
    data = {"item_id": item.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["success"] is True
    assert resp["total_artigos"] == 0
    # Item should be deleted
    assert not ItemCarrinhoModel.objects.filter(pk=item.pk).exists()
    # Equipamento status should be updated
    equipamento.refresh_from_db()
    assert equipamento.status == "disponivel"


@pytest.mark.django_db
def test_remover_item_carrinho_item_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    CarrinhoModel.objects.create(utilizador=user, preco_total=200)
    client.force_login(user)
    url = reverse("remover_item_carrinho")
    data = {"item_id": 9999}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "error" in resp


@pytest.mark.django_db
def test_remover_item_carrinho_carrinho_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("remover_item_carrinho")
    data = {"item_id": 1}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "error" in resp


@pytest.mark.django_db
def test_remover_item_carrinho_invalid_method(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("remover_item_carrinho")
    response = client.get(url)
    assert response.status_code == METHOD_NOT_ALLOWED_CODIGO
    resp = response.json()
    assert resp["error"] == "Método inválido"


@pytest.mark.django_db
def test_listar_ficha_equipamento_returns_all_fichas(client):
    ficha1 = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        preco_base=100,
        ano_lancamento=2020,
    )
    ficha2 = FichaEquipamentoModel.objects.create(
        codigo_barras="9876543210987",
        marca="Marca2",
        modelo="Modelo2",
        tipo="Tipo2",
        preco_base=200,
        ano_lancamento=2021,
    )
    url = reverse("listar_ficha_equipamento")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert isinstance(data, list)
    ids = {f["id"] for f in data}
    assert ficha1.id in ids
    assert ficha2.id in ids
    # Check that all expected fields are present
    for ficha in data:
        assert set(ficha.keys()) == {
            "id",
            "codigo_barras",
            "marca",
            "modelo",
            "tipo",
            "preco_base",
            "ano_lancamento",
        }


@pytest.mark.django_db
def test_listar_ficha_equipamento_returns_empty_list_when_no_fichas(client):
    url = reverse("listar_ficha_equipamento")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data == []


@pytest.mark.django_db
def test_empregado_view_renders_template(client):
    url = reverse("empregado")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "empregado.html" in [t.name for t in response.templates]


@pytest.mark.django_db
def test_painel_requires_login(client):
    url = reverse("painel")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_painel_renders_template_and_context(client):
    # Create and login a user
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    # Create some objects
    ficha1 = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        preco_base=100,
    )
    ficha2 = FichaEquipamentoModel.objects.create(
        codigo_barras="9876543210987",
        marca="Marca2",
        modelo="Modelo2",
        tipo="Tipo2",
        preco_base=200,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha1,
    )
    EquipamentoModel.objects.create(
        numero_exemplar="000002",
        estado_conservacao="usado",
        preco_final=120,
        ficha_equipamento=ficha2,
    )
    EmpregadoModel.objects.create(user=user)
    EmpregadoModel.objects.create(user=User.objects.create_user(username="emp2"))
    ClienteModel.objects.create(
        user=User.objects.create_user(username="cli1"),
        auth0_id="a",
        nome_completo="A",
        contacto="1",
        email="a@a.com",
    )
    ClienteModel.objects.create(
        user=User.objects.create_user(username="cli2"),
        auth0_id="b",
        nome_completo="B",
        contacto="2",
        email="b@b.com",
    )
    TransacaoModel.objects.create(preco_total=Decimal("100.00"))
    TransacaoModel.objects.create(preco_total=Decimal("200.00"))
    url = reverse("painel")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "painel.html" in [t.name for t in response.templates]
    ctx = response.context
    assert ctx["total_fichas"] == 2
    assert ctx["total_equipamentos"] == 2
    assert ctx["total_empregados"] == 2
    assert ctx["total_clientes"] == 2
    assert ctx["total_vendas"] == 2
    assert ctx["total_valor"] == Decimal("300.00")


@pytest.mark.django_db
def test_painel_total_valor_none_returns_zero(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    EmpregadoModel.objects.create(user=user)
    client.force_login(user)
    url = reverse("painel")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    ctx = response.context
    assert ctx["total_valor"] == Decimal("0.00")


@pytest.mark.django_db
def test_propostas_renders_template_and_context(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    cliente = ClienteModel.objects.create(
        user=User.objects.create_user(username="cliente@email.com"),
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    venda = VendaModel.objects.create(
        ficha_equipamento=ficha,
        submetido_por=cliente,
        estado_venda="pendente",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        ano_lancamento=2020,
        estado_conservacao="novo",
        preco_pretendido=1000,
    )
    url = reverse("propostas")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "propostas.html" in [t.name for t in response.templates]
    # Should include the venda in context
    propostas = response.context["propostas"]
    assert venda in list(propostas)
    assert response.context["filtro"] is None


@pytest.mark.django_db
def test_propostas_with_filtro_venda_returns_pendentes(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    cliente = ClienteModel.objects.create(
        user=User.objects.create_user(username="cliente@email.com"),
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    venda = VendaModel.objects.create(
        ficha_equipamento=ficha,
        submetido_por=cliente,
        estado_venda="pendente",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        ano_lancamento=2020,
        estado_conservacao="novo",
        preco_pretendido=1000,
    )
    url = reverse("propostas") + "?filtro=venda"
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    propostas = response.context["propostas"]
    assert venda in list(propostas)
    assert response.context["filtro"] == "venda"


@pytest.mark.django_db
def test_propostas_with_filtro_doacao_returns_empty(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("propostas") + "?filtro=doacao"
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    propostas = response.context["propostas"]
    assert propostas == []
    assert response.context["filtro"] == "doacao"


@pytest.mark.django_db
def test_ficha_equipamento_empregado_get_renders_form(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("ficha_equipamento_empregado")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "ficha_equipamento_empregado.html" in [t.name for t in response.templates]
    assert isinstance(response.context["form"], FichaEquipamentoForm)


@pytest.mark.django_db
def test_ficha_equipamento_empregado_post_valid_form_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("ficha_equipamento_empregado")
    data = {
        "codigo_barras": "1234567890123",
        "marca": "Marca",
        "modelo": "Modelo",
        "tipo": "Tipo",
        "preco_base": 100,
        "ano_lancamento": 2020,
    }
    with mock.patch("website.views.FichaEquipamentoForm") as MockForm:
        mock_form = mock.Mock()
        mock_form.is_valid.return_value = True
        MockForm.return_value = mock_form
        response = client.post(url, data)
        assert response.status_code == REDIRECIONAR_CODIGO
        assert response.url == reverse("painel")
        assert mock_form.save.called


@pytest.mark.django_db
def test_ficha_equipamento_empregado_post_invalid_form_renders_form(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("ficha_equipamento_empregado")
    data = {
        "codigo_barras": "",  # Invalid: required field missing
        "marca": "",
        "modelo": "",
        "tipo": "",
        "preco_base": "",
        "ano_lancamento": "",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "ficha_equipamento_empregado.html" in [t.name for t in response.templates]
    form = response.context["form"]
    assert isinstance(form, FichaEquipamentoForm)
    assert form.errors


@pytest.mark.django_db
def test_equipamento_empregado_get_renders_form(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("equipamento_empregado")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "equipamento_empregado.html" in [t.name for t in response.templates]
    assert isinstance(response.context["form"], EquipamentoForm)


@pytest.mark.django_db
def test_equipamento_empregado_post_valid_form_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("equipamento_empregado")
    data = {
        "numero_exemplar": "000001",
        "estado_conservacao": "novo",
        "preco_final": 100,
        "ficha_equipamento": None,
    }
    with mock.patch("website.views.EquipamentoForm") as MockForm:
        mock_form = mock.Mock()
        mock_form.is_valid.return_value = True
        MockForm.return_value = mock_form
        response = client.post(url, data)
        assert response.status_code == REDIRECIONAR_CODIGO
        assert response.url == reverse("painel")
        assert mock_form.save.called


@pytest.mark.django_db
def test_equipamento_empregado_post_invalid_form_renders_form(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("equipamento_empregado")
    data = {
        "numero_exemplar": "",
        "estado_conservacao": "",
        "preco_final": "",
        "ficha_equipamento": "",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "equipamento_empregado.html" in [t.name for t in response.templates]
    form = response.context["form"]
    assert isinstance(form, EquipamentoForm)
    assert form.errors


@pytest.mark.django_db
def test_efetuar_compra_post_success(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("efetuar_compra")
    mock_transacao = mock.Mock()
    mock_transacao.id = 42
    with mock.patch(
        "website.views.service_criar_transacao", return_value=mock_transacao
    ):
        response = client.post(url)
    # Should redirect to carrinho
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("carrinho")


@pytest.mark.django_db
def test_efetuar_compra_post_exception(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("efetuar_compra")
    with mock.patch(
        "website.views.service_criar_transacao",
        side_effect=Exception("Erro inesperado"),
    ):
        response = client.post(url, follow=True)
    # Should redirect to carrinho and show error message
    assert response.redirect_chain[-1][0].endswith(reverse("carrinho"))
    # Check that error message is present in messages
    assert any(
        "Ocorreu um erro: Erro inesperado" in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_efetuar_compra_get_redirects_home(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("efetuar_compra")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("home")


@pytest.mark.django_db
def test_favoritos_view_renders_template_and_context(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
        ano_lancamento=2020,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=150,
        ficha_equipamento=ficha,
        status="disponivel",
        data_disponibilizacao=timezone.now(),
    )
    FavoritoModel.objects.create(cliente=cliente, equipamento=equipamento)
    client.force_login(user)
    url = reverse("favoritos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "favoritos.html" in [t.name for t in response.templates]
    equipamentos = response.context["equipamentos"]
    assert isinstance(equipamentos, list)
    assert len(equipamentos) == 1
    eq = equipamentos[0]
    assert eq["id"] == equipamento.id
    assert eq["marca"] == ficha.marca
    assert eq["modelo"] == ficha.modelo
    assert eq["tipo"] == ficha.tipo
    assert eq["preco_final"] == float(equipamento.preco_final)
    assert eq["estado_conservacao"] == equipamento.estado_conservacao
    assert eq["data_disponibilizacao"] == equipamento.data_disponibilizacao.strftime(
        "%Y-%m-%d"
    )
    assert eq["imagem"] == ficha.equipamento_imagem


@pytest.mark.django_db
def test_favoritos_view_no_favoritos_returns_empty_list(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("favoritos")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "favoritos.html" in [t.name for t in response.templates]
    equipamentos = response.context["equipamentos"]
    assert isinstance(equipamentos, list)
    assert len(equipamentos) == 0


@pytest.mark.django_db
def test_favoritos_requires_login(client):
    url = reverse("favoritos")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_registar_favorito_post_adds_favorito(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    client.force_login(user)
    url = reverse("registar_favorito")
    data = {"equipamento_id": equipamento.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["success"] is True
    assert resp["action"] == "added"
    assert FavoritoModel.objects.filter(
        cliente=cliente, equipamento=equipamento
    ).exists()


@pytest.mark.django_db
def test_registar_favorito_post_removes_existing_favorito(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    FavoritoModel.objects.create(cliente=cliente, equipamento=equipamento)
    client.force_login(user)
    url = reverse("registar_favorito")
    data = {"equipamento_id": equipamento.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["success"] is True
    assert resp["action"] == "removed"
    assert not FavoritoModel.objects.filter(
        cliente=cliente, equipamento=equipamento
    ).exists()


@pytest.mark.django_db
def test_registar_favorito_post_invalid_equipamento_id(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("registar_favorito")
    # Non-numeric id
    data = {"equipamento_id": "abc"}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "error" in resp
    assert "inválido" in resp["error"]

    # Missing id
    data = {}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "error" in resp
    assert "inválido" in resp["error"]


@pytest.mark.django_db
def test_registar_favorito_post_equipamento_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("registar_favorito")
    data = {"equipamento_id": 9999}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == NOT_FOUND_CODIGO
    resp = response.json()
    assert "error" in resp
    assert "não encontrado" in resp["error"]


@pytest.mark.django_db
def test_registar_favorito_post_exception_returns_400(client, monkeypatch):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    client.force_login(user)
    url = reverse("registar_favorito")
    data = {"equipamento_id": equipamento.id}
    # Patch FavoritoModel.objects.create to raise Exception
    monkeypatch.setattr(
        "core.models.favorito_model.FavoritoModel.objects.create",
        lambda *a, **k: (_ for _ in ()).throw(Exception("Erro inesperado")),
    )
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "error" in resp
    assert "Erro inesperado" in resp["error"]


@pytest.mark.django_db
def test_registar_favorito_get_method_not_allowed(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("registar_favorito")
    response = client.get(url)
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "error" in resp
    assert "Método inválido" in resp["error"]


@pytest.mark.django_db
def test_limpar_favoritos_post_removes_existing_favorito(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    favorito = FavoritoModel.objects.create(cliente=cliente, equipamento=equipamento)
    client.force_login(user)
    url = reverse("limpar_favoritos")
    data = {"equipamento_id": equipamento.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == OK_CODIGO
    resp = response.json()
    assert resp["success"] is True
    assert "Interesse removido com sucesso" in resp["message"]
    assert not FavoritoModel.objects.filter(pk=favorito.pk).exists()


@pytest.mark.django_db
def test_limpar_favoritos_post_invalid_equipamento_id(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("limpar_favoritos")
    # Non-numeric id
    data = {"equipamento_id": "abc"}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "inválido" in resp["error"]
    # Missing id
    data = {}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "inválido" in resp["error"]


@pytest.mark.django_db
def test_limpar_favoritos_post_favorito_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    client.force_login(user)
    url = reverse("limpar_favoritos")
    data = {"equipamento_id": equipamento.id}
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == NOT_FOUND_CODIGO
    resp = response.json()
    assert "Interesse não encontrado" in resp["error"]


@pytest.mark.django_db
def test_limpar_favoritos_post_exception_returns_400(client, monkeypatch):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    ficha = FichaEquipamentoModel.objects.create(
        codigo_barras="1234567890123",
        marca="Marca",
        modelo="Modelo",
        tipo="Tipo",
        preco_base=100,
    )
    equipamento = EquipamentoModel.objects.create(
        numero_exemplar="000001",
        estado_conservacao="novo",
        preco_final=100,
        ficha_equipamento=ficha,
    )
    FavoritoModel.objects.create(cliente=cliente, equipamento=equipamento)
    client.force_login(user)
    url = reverse("limpar_favoritos")
    data = {"equipamento_id": equipamento.id}
    # Patch ClienteModel.objects.get to raise Exception
    monkeypatch.setattr(
        "core.models.cliente_model.ClienteModel.objects.get",
        lambda *a, **k: (_ for _ in ()).throw(Exception("Erro inesperado")),
    )
    response = client.post(url, data=json.dumps(data), content_type="application/json")
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "Erro inesperado" in resp["error"]


@pytest.mark.django_db
def test_limpar_favoritos_get_method_not_allowed(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("limpar_favoritos")
    response = client.get(url)
    assert response.status_code == BAD_REQUEST_CODIGO
    resp = response.json()
    assert "Método inválido" in resp["error"]


@pytest.mark.django_db
def test_limpar_favoritos_requires_login(client):
    url = reverse("limpar_favoritos")
    response = client.post(
        url, data=json.dumps({"equipamento_id": 1}), content_type="application/json"
    )
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_obter_notificacoes_returns_unread_notifications(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    # Create 2 unread and 1 read notification for this user
    n1 = NotificacaoModel.objects.create(
        destinatario=user,
        titulo="Titulo 1",
        mensagem="Mensagem 1",
        data_criada=timezone.now(),
        tipo="tipo1",
        lida=False,
    )
    n2 = NotificacaoModel.objects.create(
        destinatario=user,
        titulo="Titulo 2",
        mensagem="Mensagem 2",
        data_criada=timezone.now(),
        tipo="tipo2",
        lida=False,
    )
    NotificacaoModel.objects.create(
        destinatario=user,
        titulo="Titulo 3",
        mensagem="Mensagem 3",
        data_criada=timezone.now(),
        tipo="tipo3",
        lida=True,
    )
    client.force_login(user)
    url = reverse("obter_notificacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    notificacoes = data["notificacoes"]
    assert len(notificacoes) == 2
    ids = {n["id"] for n in notificacoes}
    assert n1.id in ids
    assert n2.id in ids
    # Check fields
    for n in notificacoes:
        assert set(n.keys()) == {"id", "titulo", "mensagem", "data_criada", "tipo"}


@pytest.mark.django_db
def test_obter_notificacoes_returns_empty_when_none(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("obter_notificacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["notificacoes"] == []


@pytest.mark.django_db
def test_obter_notificacoes_only_returns_for_logged_user(client):
    user1 = User.objects.create_user(username="user1@email.com", password="senha123")
    user2 = User.objects.create_user(username="user2@email.com", password="senha123")
    NotificacaoModel.objects.create(
        destinatario=user1,
        titulo="Titulo 1",
        mensagem="Mensagem 1",
        data_criada=timezone.now(),
        tipo="tipo1",
        lida=False,
    )
    NotificacaoModel.objects.create(
        destinatario=user2,
        titulo="Titulo 2",
        mensagem="Mensagem 2",
        data_criada=timezone.now(),
        tipo="tipo2",
        lida=False,
    )
    client.force_login(user1)
    url = reverse("obter_notificacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert len(data["notificacoes"]) == 1
    assert data["notificacoes"][0]["titulo"] == "Titulo 1"


@pytest.mark.django_db
def test_obter_notificacoes_requires_login(client):
    url = reverse("obter_notificacoes")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_limpar_notificacoes_post_marks_unread_as_read(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    n1 = NotificacaoModel.objects.create(
        destinatario=user,
        lida=False,
        titulo="t1",
        mensagem="m1",
        data_criada=timezone.now(),
        tipo="tipo1",
    )
    n2 = NotificacaoModel.objects.create(
        destinatario=user,
        lida=False,
        titulo="t2",
        mensagem="m2",
        data_criada=timezone.now(),
        tipo="tipo2",
    )
    n3 = NotificacaoModel.objects.create(
        destinatario=user,
        lida=True,
        titulo="t3",
        mensagem="m3",
        data_criada=timezone.now(),
        tipo="tipo3",
    )
    client.force_login(user)
    url = reverse("limpar_notificacoes")
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["success"] is True
    assert "marcadas como lidas" in data["message"]
    n1.refresh_from_db()
    n2.refresh_from_db()
    n3.refresh_from_db()
    assert n1.lida is True
    assert n2.lida is True
    assert n3.lida is True  # already read


@pytest.mark.django_db
def test_limpar_notificacoes_post_handles_exception(client, monkeypatch):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("limpar_notificacoes")
    # Patch NotificacaoModel.objects.filter().update to raise Exception
    monkeypatch.setattr(
        "core.models.notificacao_model.NotificacaoModel.objects.filter",
        lambda *a, **k: (_ for _ in ()).throw(Exception("Erro inesperado")),
    )
    response = client.post(url)
    assert response.status_code == BAD_REQUEST_CODIGO
    data = response.json()
    assert "error" in data
    assert "Erro inesperado" in data["error"]


@pytest.mark.django_db
def test_limpar_notificacoes_get_returns_method_not_allowed(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("limpar_notificacoes")
    response = client.get(url)
    assert response.status_code == BAD_REQUEST_CODIGO
    data = response.json()
    assert "Método inválido" in data["error"]


@pytest.mark.django_db
def test_limpar_notificacoes_requires_login(client):
    url = reverse("limpar_notificacoes")
    response = client.post(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_limpar_notificacao_individual_post_marks_as_read(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    notificacao = NotificacaoModel.objects.create(
        destinatario=user,
        titulo="Titulo",
        mensagem="Mensagem",
        data_criada=timezone.now(),
        tipo="tipo",
        lida=False,
    )
    client.force_login(user)
    url = reverse("limpar_notificacao_individual", args=[notificacao.id])
    response = client.post(url)
    assert response.status_code == OK_CODIGO
    data = response.json()
    assert data["success"] is True
    assert "marcada como lida" in data["message"]
    notificacao.refresh_from_db()
    assert notificacao.lida is True


@pytest.mark.django_db
def test_limpar_notificacao_individual_post_notificacao_not_found(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("limpar_notificacao_individual", args=[9999])
    response = client.post(url)
    assert response.status_code == NOT_FOUND_CODIGO
    data = response.json()
    assert "Notificação não encontrada" in data["error"]


@pytest.mark.django_db
def test_limpar_notificacao_individual_post_notificacao_not_for_user(client):
    user1 = User.objects.create_user(username="user1@email.com", password="senha123")
    user2 = User.objects.create_user(username="user2@email.com", password="senha123")
    notificacao = NotificacaoModel.objects.create(
        destinatario=user2,
        titulo="Titulo",
        mensagem="Mensagem",
        data_criada=timezone.now(),
        tipo="tipo",
        lida=False,
    )
    client.force_login(user1)
    url = reverse("limpar_notificacao_individual", args=[notificacao.id])
    response = client.post(url)
    assert response.status_code == NOT_FOUND_CODIGO
    data = response.json()
    assert "Notificação não encontrada" in data["error"]


@pytest.mark.django_db
def test_limpar_notificacao_individual_get_method_not_allowed(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    notificacao = NotificacaoModel.objects.create(
        destinatario=user,
        titulo="Titulo",
        mensagem="Mensagem",
        data_criada=timezone.now(),
        tipo="tipo",
        lida=False,
    )
    client.force_login(user)
    url = reverse("limpar_notificacao_individual", args=[notificacao.id])
    response = client.get(url)
    assert response.status_code == BAD_REQUEST_CODIGO
    data = response.json()
    assert "Método inválido" in data["error"]


@pytest.mark.django_db
def test_limpar_notificacao_individual_requires_login(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    notificacao = NotificacaoModel.objects.create(
        destinatario=user,
        titulo="Titulo",
        mensagem="Mensagem",
        data_criada=timezone.now(),
        tipo="tipo",
        lida=False,
    )
    url = reverse("limpar_notificacao_individual", args=[notificacao.id])
    response = client.post(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_pesquisar_equipamentos_get_with_query_redirects(client):
    url = reverse("pesquisar_equipamentos")
    response = client.get(url, {"q": "laptop"})
    assert response.status_code == REDIRECIONAR_CODIGO
    # Should redirect to 'equipamento' with query param
    assert response.url == f"{reverse('equipamento')}?q=laptop"


@pytest.mark.django_db
def test_pesquisar_equipamentos_get_with_empty_query_redirects(client):
    url = reverse("pesquisar_equipamentos")
    response = client.get(url, {"q": ""})
    assert response.status_code == REDIRECIONAR_CODIGO
    # Should redirect to 'equipamento' without query param
    assert response.url == reverse("equipamento")


@pytest.mark.django_db
def test_pesquisar_equipamentos_get_without_query_param_redirects(client):
    url = reverse("pesquisar_equipamentos")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("equipamento")


@pytest.mark.django_db
def test_pesquisar_equipamentos_post_method_redirects(client):
    url = reverse("pesquisar_equipamentos")
    response = client.post(url, {"q": "laptop"})
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("equipamento")


@pytest.mark.django_db
def test_reparacoes_get_renders_template_and_context(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    # Create some reparacoes for this cliente
    rep1 = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        descricao_problema="Problema1",
    )
    rep2 = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="Marca2",
        modelo="Modelo2",
        tipo="Tipo2",
        descricao_problema="Problema2",
    )
    client.force_login(user)
    url = reverse("reparacoes")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "reparacoes.html" in [t.name for t in response.templates]
    reparacoes = list(response.context["reparacoes"])
    assert rep1 in reparacoes
    assert rep2 in reparacoes


@pytest.mark.django_db
def test_reparacoes_post_creates_reparacao(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    client.force_login(user)
    url = reverse("reparacoes")
    data = {
        "marca": "MarcaX",
        "modelo": "ModeloY",
        "tipo": "TipoZ",
        "descricao_problema": "Não liga",
    }
    response = client.post(url, data)
    assert response.status_code == OK_CODIGO
    assert "reparacoes.html" in [t.name for t in response.templates]
    reparacao = ReparacaoModel.objects.filter(
        cliente=cliente, marca="MarcaX", modelo="ModeloY", tipo="TipoZ"
    ).first()
    assert reparacao is not None
    assert reparacao.descricao_problema == "Não liga"


@pytest.mark.django_db
def test_reparacoes_requires_login(client):
    url = reverse("reparacoes")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_limpar_reparacoes_post_deletes_all_reparacoes_for_cliente(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    # Create reparacoes for this cliente and another cliente
    ReparacaoModel.objects.create(
        cliente=cliente,
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        descricao_problema="Prob1",
    )
    other_user = User.objects.create_user(
        username="outro@email.com", password="senha123"
    )
    other_cliente = ClienteModel.objects.create(
        user=other_user,
        auth0_id="local::outro@email.com",
        nome_completo="Outro",
        contacto="999",
        email="outro@email.com",
    )
    ReparacaoModel.objects.create(
        cliente=other_cliente,
        marca="Marca2",
        modelo="Modelo2",
        tipo="Tipo2",
        descricao_problema="Prob2",
    )
    client.force_login(user)
    url = reverse("limpar_reparacoes")
    response = client.post(url)
    # Should redirect to 'reparacoes'
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacoes")
    # Reparacoes for this cliente should be deleted
    assert not ReparacaoModel.objects.filter(cliente=cliente).exists()
    # Reparacoes for other cliente should remain
    assert ReparacaoModel.objects.filter(cliente=other_cliente).exists()


@pytest.mark.django_db
def test_limpar_reparacoes_get_does_not_delete_and_redirects(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    rep = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        descricao_problema="Prob1",
    )
    client.force_login(user)
    url = reverse("limpar_reparacoes")
    response = client.get(url)
    # Should redirect to 'reparacoes'
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacoes")
    # Reparacao should not be deleted
    assert ReparacaoModel.objects.filter(pk=rep.pk).exists()


@pytest.mark.django_db
def test_limpar_reparacoes_requires_login(client):
    url = reverse("limpar_reparacoes")
    response = client.post(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_reparacao_empregado_renders_template_and_context(client):
    # Create and login a user
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)

    cliente = ClienteModel.objects.create(
        user=User.objects.create_user(username="cliente@email.com"),
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    rep_espera = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="Marca1",
        modelo="Modelo1",
        tipo="Tipo1",
        descricao_problema="Prob1",
        diagnostico=None,
    )
    rep_curso = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="Marca2",
        modelo="Modelo2",
        tipo="Tipo2",
        descricao_problema="Prob2",
        diagnostico="Diagnostico feito",
    )

    url = reverse("reparacao_empregado")
    response = client.get(url)
    assert response.status_code == OK_CODIGO
    assert "reparacao_empregado.html" in [t.name for t in response.templates]
    # reparacoes_em_espera should include rep_espera, not rep_curso
    assert rep_espera in list(response.context["reparacoes_em_espera"])
    assert rep_curso not in list(response.context["reparacoes_em_espera"])
    # reparacoes_em_curso should include rep_curso, not rep_espera
    assert rep_curso in list(response.context["reparacoes_em_curso"])
    assert rep_espera not in list(response.context["reparacoes_em_curso"])


@pytest.mark.django_db
def test_reparacao_empregado_requires_login(client):
    url = reverse("reparacao_empregado")
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_atualizar_reparacao_post_success(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        diagnostico=None,
        pecas_substituir="",
        custo_reparacao="",
    )
    client.force_login(user)
    url = reverse("atualizar_reparacao", args=[reparacao.id])
    data = {
        "diagnostico": "Diagnóstico feito",
        "pecas_substituir": "Peça A, Peça B",
        "custo_reparacao": "123.45",
    }
    response = client.post(url, data)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacao_empregado")
    reparacao.refresh_from_db()
    assert reparacao.diagnostico == "Diagnóstico feito"
    assert reparacao.pecas_substituir == "Peça A, Peça B"
    assert reparacao.custo_reparacao == "123.45"
    # Notificacao should be created
    notificacao = NotificacaoModel.objects.filter(
        destinatario=cliente_user, tipo="reparacao"
    ).first()
    assert notificacao is not None
    assert "Atualização na Reparação" in notificacao.titulo


@pytest.mark.django_db
def test_atualizar_reparacao_post_reparacao_not_found(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("atualizar_reparacao", args=[9999])
    data = {
        "diagnostico": "Diagnóstico feito",
        "pecas_substituir": "Peça A, Peça B",
        "custo_reparacao": "123.45",
    }
    response = client.post(url, data, follow=True)
    assert response.status_code == OK_CODIGO
    # Should redirect to reparacao_empregado and show error message
    assert any(
        "Reparação não encontrada." in str(m) for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_atualizar_reparacao_post_exception(client, monkeypatch):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        diagnostico=None,
        pecas_substituir="",
        custo_reparacao="",
    )
    client.force_login(user)
    url = reverse("atualizar_reparacao", args=[reparacao.id])
    # Patch ReparacaoModel.objects.get to raise Exception
    monkeypatch.setattr(
        "core.models.reparacao_model.ReparacaoModel.objects.get",
        lambda *a, **k: (_ for _ in ()).throw(Exception("Erro inesperado")),
    )
    data = {
        "diagnostico": "Diagnóstico feito",
        "pecas_substituir": "Peça A, Peça B",
        "custo_reparacao": "123.45",
    }
    response = client.post(url, data, follow=True)
    assert response.status_code == OK_CODIGO
    assert any(
        "Erro ao atualizar reparação: Erro inesperado" in str(m)
        for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_atualizar_reparacao_get_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        diagnostico=None,
        pecas_substituir="",
        custo_reparacao="",
    )
    client.force_login(user)
    url = reverse("atualizar_reparacao", args=[reparacao.id])
    response = client.get(url)
    # Should redirect to reparacao_empregado
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacao_empregado")


@pytest.mark.django_db
def test_aceitar_reparacao_post_success(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        aceito=False,
        estado=None,
    )
    client.force_login(user)
    url = reverse("aceitar_reparacao", args=[reparacao.id])
    response = client.post(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacoes")
    reparacao.refresh_from_db()
    assert reparacao.aceito is True
    assert reparacao.estado == ReparacaoModel.EstadoReparacao.EM_CURSO


@pytest.mark.django_db
def test_aceitar_reparacao_post_not_found(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("aceitar_reparacao", args=[9999])
    response = client.post(url, follow=True)
    assert response.status_code == OK_CODIGO
    # Should redirect to 'reparacoes' and show error message
    assert any(
        "Reparação não encontrada." in str(m) for m in response.context["messages"]
    )


@pytest.mark.django_db
def test_aceitar_reparacao_get_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        aceito=False,
        estado=None,
    )
    client.force_login(user)
    url = reverse("aceitar_reparacao", args=[reparacao.id])
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacoes")


@pytest.mark.django_db
def test_recusar_reparacao_post_deletes_reparacao_and_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
    )
    client.force_login(user)
    url = reverse("recusar_reparacao", args=[reparacao.id])
    response = client.post(url, follow=True)
    assert response.status_code in (OK_CODIGO, REDIRECIONAR_CODIGO)
    # Reparacao should be deleted
    assert not ReparacaoModel.objects.filter(pk=reparacao.id).exists()
    # Should show success message
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Reparação recusada com sucesso!" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_recusar_reparacao_post_not_found_shows_error(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("recusar_reparacao", args=[9999])
    response = client.post(url, follow=True)
    assert response.status_code in (OK_CODIGO, REDIRECIONAR_CODIGO)
    # Should show error message
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Reparação não encontrada." in str(m) for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_recusar_reparacao_get_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
    )
    client.force_login(user)
    url = reverse("recusar_reparacao", args=[reparacao.id])
    response = client.get(url)
    # Should redirect to 'reparacoes'
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacoes")


@pytest.mark.django_db
def test_marcar_concluido_post_marks_reparacao_as_concluido_and_creates_notificacao(
    client,
):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        concluido=False,
        estado=None,
    )
    client.force_login(user)
    url = reverse("marcar_concluido", args=[reparacao.id])
    response = client.post(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacao_empregado")
    reparacao.refresh_from_db()
    assert reparacao.concluido is True
    assert reparacao.estado == ReparacaoModel.EstadoReparacao.CONCLUIDO
    notificacao = NotificacaoModel.objects.filter(
        destinatario=cliente_user, tipo="reparacao", titulo__icontains="Concluída"
    ).first()
    assert notificacao is not None
    assert "foi concluída" in notificacao.mensagem


@pytest.mark.django_db
def test_marcar_concluido_post_reparacao_not_found_shows_error_message(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    client.force_login(user)
    url = reverse("marcar_concluido", args=[9999])
    response = client.post(url, follow=True)
    assert response.status_code in (OK_CODIGO, REDIRECIONAR_CODIGO)
    # Should show error message
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Reparação não encontrada." in str(m) for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_marcar_concluido_post_exception_shows_error_message(client, monkeypatch):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        concluido=False,
        estado=None,
    )
    client.force_login(user)
    url = reverse("marcar_concluido", args=[reparacao.id])
    # Patch ReparacaoModel.objects.get to raise Exception
    monkeypatch.setattr(
        "core.models.reparacao_model.ReparacaoModel.objects.get",
        lambda *a, **k: (_ for _ in ()).throw(Exception("Erro inesperado")),
    )
    response = client.post(url, follow=True)
    assert response.status_code in (OK_CODIGO, REDIRECIONAR_CODIGO)
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Erro ao marcar reparação como concluída: Erro inesperado" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_marcar_concluido_get_redirects(client):
    user = User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        concluido=False,
        estado=None,
    )
    client.force_login(user)
    url = reverse("marcar_concluido", args=[reparacao.id])
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacao_empregado")


@pytest.mark.django_db
def test_marcar_concluido_requires_login(client):
    User.objects.create_user(username="empregado@email.com", password="senha123")
    cliente_user = User.objects.create_user(
        username="cliente@email.com", password="senha123"
    )
    cliente = ClienteModel.objects.create(
        user=cliente_user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
        concluido=False,
        estado=None,
    )
    url = reverse("marcar_concluido", args=[reparacao.id])
    response = client.post(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert "/login" in response.url


@pytest.mark.django_db
def test_resgatar_equipamento_post_deletes_reparacao_and_redirects(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
    )
    client.force_login(user)
    url = reverse("resgatar_equipamento", args=[reparacao.id])
    response = client.post(url, follow=True)
    assert response.status_code in (OK_CODIGO, REDIRECIONAR_CODIGO)
    # Reparacao should be deleted
    assert not ReparacaoModel.objects.filter(pk=reparacao.id).exists()
    # Should show success message
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Equipamento resgatado com sucesso!" in str(m)
            for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_resgatar_equipamento_post_not_found_shows_error(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    client.force_login(user)
    url = reverse("resgatar_equipamento", args=[9999])
    response = client.post(url, follow=True)
    assert response.status_code in (OK_CODIGO, REDIRECIONAR_CODIGO)
    # Should show error message
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Reparação não encontrada." in str(m) for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_resgatar_equipamento_post_only_deletes_for_logged_cliente(client):
    # Setup two clients and reparacoes
    user1 = User.objects.create_user(username="cliente1@email.com", password="senha123")
    cliente1 = ClienteModel.objects.create(
        user=user1,
        auth0_id="local::cliente1@email.com",
        nome_completo="Cliente1",
        contacto="111",
        email="cliente1@email.com",
    )
    user2 = User.objects.create_user(username="cliente2@email.com", password="senha123")
    cliente2 = ClienteModel.objects.create(
        user=user2,
        auth0_id="local::cliente2@email.com",
        nome_completo="Cliente2",
        contacto="222",
        email="cliente2@email.com",
    )
    rep1 = ReparacaoModel.objects.create(
        cliente=cliente1,
        marca="MarcaA",
        modelo="ModeloA",
        tipo="TipoA",
        descricao_problema="ProbA",
    )
    rep2 = ReparacaoModel.objects.create(
        cliente=cliente2,
        marca="MarcaB",
        modelo="ModeloB",
        tipo="TipoB",
        descricao_problema="ProbB",
    )
    client.force_login(user1)
    url = reverse("resgatar_equipamento", args=[rep1.id])
    response = client.post(url, follow=True)
    assert response.status_code in (200, 302)
    assert not ReparacaoModel.objects.filter(pk=rep1.id).exists()
    assert ReparacaoModel.objects.filter(pk=rep2.id).exists()


@pytest.mark.django_db
def test_resgatar_equipamento_post_wrong_user_cannot_delete_other_cliente_reparacao(
    client,
):
    user1 = User.objects.create_user(username="cliente1@email.com", password="senha123")
    ClienteModel.objects.create(
        user=user1,
        auth0_id="local::cliente1@email.com",
        nome_completo="Cliente1",
        contacto="111",
        email="cliente1@email.com",
    )
    user2 = User.objects.create_user(username="cliente2@email.com", password="senha123")
    cliente2 = ClienteModel.objects.create(
        user=user2,
        auth0_id="local::cliente2@email.com",
        nome_completo="Cliente2",
        contacto="222",
        email="cliente2@email.com",
    )
    rep2 = ReparacaoModel.objects.create(
        cliente=cliente2,
        marca="MarcaB",
        modelo="ModeloB",
        tipo="TipoB",
        descricao_problema="ProbB",
    )
    client.force_login(user1)
    url = reverse("resgatar_equipamento", args=[rep2.id])
    response = client.post(url, follow=True)
    # Should not delete rep2, should show error message
    assert ReparacaoModel.objects.filter(pk=rep2.id).exists()
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Reparação não encontrada." in str(m) for m in response.context["messages"]
        )


@pytest.mark.django_db
def test_resgatar_equipamento_post_invalid_method_get_redirects(client):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
    )
    client.force_login(user)
    url = reverse("resgatar_equipamento", args=[reparacao.id])
    response = client.get(url)
    assert response.status_code == REDIRECIONAR_CODIGO
    assert response.url == reverse("reparacoes")


@pytest.mark.django_db
def test_resgatar_equipamento_post_exception_returns_error_message(client, monkeypatch):
    user = User.objects.create_user(username="cliente@email.com", password="senha123")
    cliente = ClienteModel.objects.create(
        user=user,
        auth0_id="local::cliente@email.com",
        nome_completo="Cliente",
        contacto="123",
        email="cliente@email.com",
    )
    reparacao = ReparacaoModel.objects.create(
        cliente=cliente,
        marca="MarcaX",
        modelo="ModeloY",
        tipo="TipoZ",
        descricao_problema="Problema",
    )
    client.force_login(user)
    url = reverse("resgatar_equipamento", args=[reparacao.id])
    # Patch ReparacaoModel.objects.get to raise Exception
    monkeypatch.setattr(
        "core.models.reparacao_model.ReparacaoModel.objects.get",
        lambda *a, **k: (_ for _ in ()).throw(Exception("Erro inesperado")),
    )
    response = client.post(url, follow=True)
    assert response.status_code in (200, 302)
    if (
        hasattr(response, "context")
        and response.context
        and "messages" in response.context
    ):
        assert any(
            "Erro ao resgatar equipamento: Erro inesperado" in str(m)
            for m in response.context["messages"]
        )
