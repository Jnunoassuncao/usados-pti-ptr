import json
import random
import urllib
from datetime import UTC, datetime
from decimal import Decimal
from typing import cast

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.serializers.json import (
    DjangoJSONEncoder,
)
from django.db.models import Q, QuerySet, Sum
from django.http import HttpResponseBadRequest, JsonResponse
from django.http.request import HttpRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from core.excecoes import ValidacaoError
from core.forms.cliente_form import ClienteForm
from core.forms.endereco_form import EnderecoForm
from core.forms.equipamento_form import EquipamentoForm
from core.forms.ficha_equipamento_form import FichaEquipamentoForm
from core.models.carrinho_model import CarrinhoModel
from core.models.cliente_model import ClienteModel
from core.models.doacao_model import DoacaoModel
from core.models.empregado_model import EmpregadoModel
from core.models.endereco_model import EnderecoModel
from core.models.equipamento_model import EquipamentoModel
from core.models.favorito_model import FavoritoModel
from core.models.ficha_equipamento_model import FichaEquipamentoModel
from core.models.interesse_model import InteresseModel
from core.models.item_carrinho_model import ItemCarrinhoModel
from core.models.loja_model import LojaModel
from core.models.necessidade_model import NecessidadeProjetoModel
from core.models.notificacao_model import NotificacaoModel
from core.models.organizacao_model import OrganizacaoModel
from core.models.projeto_model import ProjetoBeneficenciaModel
from core.models.reparacao_model import ReparacaoModel
from core.models.transacao_model import TransacaoModel
from core.models.venda_model import VendaModel
from services.cliente_service import service_atualizar_cliente
from services.loja_service import service_obter_todas_lojas
from services.transacao_service import service_criar_transacao
from services.utils.aplicar_e_validar_patch import aplicar_e_validar_patch


def home(request: HttpRequest):
    return render(request, "base_generic.html")


def logar(request: HttpRequest):
    contexto: dict[str, str] = {}

    if request.method == "POST":
        email = request.POST.get("email", "")
        password = request.POST.get("senha", "")

        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            if EmpregadoModel.objects.filter(user=user).exists():
                return redirect("empregado")  # ou o painel admin que você criou

            # Verifica se é um cliente normal
            if ClienteModel.objects.filter(user=user).exists():
                return redirect("home")  # ou "cliente_page"
        contexto["erro"] = "Credenciais inválidas."

    return render(request, "login.html", contexto)


def deslogar(request: HttpRequest):
    logout(request)
    return redirect("home")


@login_required(login_url="/login")
def cliente_page(request: HttpRequest):
    user = cast("User", request.user)
    # Obtém o cliente logado
    cliente = ClienteModel.objects.get(user=user)

    # Recupera a morada de entrega do cliente, se existir
    endereco_envio = cliente.endereco_envio

    endereco_faturacao = cliente.endereco_faturacao

    return render(
        request,
        "cliente.html",
        {
            "endereco_envio": endereco_envio,
            "endereco_faturacao": endereco_faturacao,
        },
    )


@login_required(login_url="/login")
def carrinho(request: HttpRequest):
    user = cast("ClienteModel", request.user)
    carrinho = CarrinhoModel.objects.filter(utilizador=user).first()
    itens = (
        ItemCarrinhoModel.objects.filter(carrinho=carrinho).select_related(
            "equipamento__ficha_equipamento"
        )
        if carrinho
        else ItemCarrinhoModel.objects.none()
    )

    for item in itens:
        equipamento = item.equipamento
        ficha_id = equipamento.ficha_equipamento.pk
        estado = equipamento.estado_conservacao

        quantidade = EquipamentoModel.objects.filter(
            ficha_equipamento_id=ficha_id, estado_conservacao=estado
        ).count()

        item.quantidade = quantidade

    total_artigos = itens.values("equipamento__ficha_equipamento").distinct().count()

    return render(
        request,
        "carrinho.html",
        {
            "itens": itens,
            "carrinho_total": carrinho.preco_total if carrinho else 0,
            "total_artigos": total_artigos,
        },
    )


def registo(request: HttpRequest):
    contexto: dict[str, str] = {}
    if request.method == "POST":
        nome = request.POST.get("nome_completo", "")
        email = request.POST.get("email", "")
        password = request.POST.get("password", "")
        contacto = request.POST.get("contacto", "")

        if ClienteModel.objects.filter(contacto=contacto).exists():
            contexto["erro"] = "Este número de contacto já está registado."
            return render(request, "register.html", contexto)
        if ClienteModel.objects.filter(email=email).exists():
            contexto["erro"] = "Este email já está registado."
            return render(request, "register.html", contexto)

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
        )
        # Cria o Cliente associado ao User
        ClienteModel.objects.create(
            auth0_id=f"local::{email}",
            user=user,
            nome_completo=nome,
            contacto=contacto,
            email=email,
        )
    return render(request, "register.html")


def equipamento(request: HttpRequest):
    return render(request, "equipamentos.html")


def doar_equipamento(request: HttpRequest):
    return render(request, "doar_equipamento.html")


def gerar_numero_exemplar_incremental():
    ultimo = EquipamentoModel.objects.order_by("-id").first()
    proximo_id = (ultimo.id + 1) if ultimo else 1
    return str(proximo_id).zfill(6)


def calcular_ean13_checksum(base12: str) -> str:
    if len(base12) != 12 or not base12.isdigit():
        msg = "A base deve conter exatamente 12 dígitos numéricos."
        raise ValueError(msg)

    soma_par = sum(int(base12[i]) for i in range(1, 12, 2))
    soma_impar = sum(int(base12[i]) for i in range(0, 12, 2))
    total = soma_impar + soma_par * 3
    resto = total % 10
    digito_verificador = (10 - resto) % 10
    return str(digito_verificador)


def gerar_codigo_barras():
    """Gera um código EAN-13 válido e único."""
    while True:
        base = (
            "560" + str(random.randint(100000000, 999999999))[:9]
        )  # 12 dígitos no total
        checksum = calcular_ean13_checksum(base)
        ean13 = base + checksum
        if not FichaEquipamentoModel.objects.filter(codigo_barras=ean13).exists():
            return ean13


@login_required(login_url="/login")
def venda(request: HttpRequest):
    user = cast("User", request.user)
    if request.method == "POST":
        # Pega dados do POST
        cliente = ClienteModel.objects.get(user=user)
        marca = request.POST.get("marca")
        modelo = request.POST.get("modelo")
        tipo = request.POST.get("tipo")
        ano = request.POST.get("ano_lancamento")
        estado = request.POST.get("estado_conservacao")
        preco = request.POST.get("preco")
        imagem = request.FILES.get("imagem_upload")
        ficha_id = request.POST.get("ficha_catalogo")

        origem_manual = not ficha_id
        # Criação da instância (exemplo básico)
        venda = VendaModel.objects.create(
            marca=marca,
            modelo=modelo,
            tipo=tipo,
            ano_lancamento=ano if ano else None,
            estado_conservacao=estado,
            preco_pretendido=preco,
            imagem_upload=imagem,
            ficha_equipamento_id=ficha_id if ficha_id else None,
            origem_manual=origem_manual,
            submetido_por=cliente,
        )
        empregados = EmpregadoModel.objects.select_related("user").all()

        for empregado in empregados:
            NotificacaoModel.objects.create(
                tipo_destinatario="empregado",
                destinatario=empregado.user,
                titulo="Nova Proposta Para Venda Efetuada",
                mensagem=f"O cliente {cliente.nome_completo} efetuou a proposta #{venda.id}.",
                tipo="nova_compra",
            )

        return redirect("venda")

    fichas = FichaEquipamentoModel.objects.all().order_by("marca", "modelo")
    return render(request, "venda.html", {"fichas": fichas})


def aceitar_proposta(request, id):
    if request.method == "POST":
        try:
            venda = VendaModel.objects.get(id=id)
            empregado = EmpregadoModel.objects.get(user=request.user)

            # Verifica se é origem manual → criar nova ficha
            if venda.origem_manual:
                codigo_barras = gerar_codigo_barras()
                ficha = FichaEquipamentoModel.objects.create(
                    codigo_barras=codigo_barras,
                    marca=venda.marca,
                    modelo=venda.modelo,
                    tipo=venda.tipo,
                    preco_base=venda.preco_pretendido or 0,
                    equipamento_imagem=venda.imagem_upload,
                    ano_lancamento=venda.ano_lancamento,
                )
            else:
                ficha = venda.ficha_equipamento

            # Criar o equipamento associado à ficha
            EquipamentoModel.objects.create(
                numero_exemplar=gerar_numero_exemplar_incremental(),
                estado_conservacao=venda.estado_conservacao,
                preco_final=venda.preco_pretendido or 0,
                ficha_equipamento=ficha,
            )

            # Atualizar estado da venda
            venda.estado_venda = "aprovada"
            venda.data_avaliacao = datetime.now(tz=datetime.UTC)
            venda.avaliado_por = empregado
            venda.save()

            NotificacaoModel.objects.create(
                tipo_destinatario="cliente",
                destinatario=venda.submetido_por.user,  # ou o campo correto do usuário
                titulo="Proposta Aceita",
                mensagem=f"Sua proposta #{venda.id} foi aceita.",
                tipo="proposta_aceita",
            )

            return JsonResponse({"status": "ok"})

        except VendaModel.DoesNotExist:
            return JsonResponse(
                {"status": "erro", "mensagem": "Proposta não encontrada"}
            )
        except EmpregadoModel.DoesNotExist:
            return JsonResponse(
                {"status": "erro", "mensagem": "Empregado não encontrado"}
            )
        except Exception as e:
            return JsonResponse(
                {"status": "erro", "mensagem": f"Erro inesperado: {e!s}"}
            )

    return JsonResponse({"status": "erro", "mensagem": "Método não permitido"})


def recusar_proposta(request, id):
    if request.method == "POST":
        try:
            venda = VendaModel.objects.get(id=id)
            venda.estado_venda = "rejeitada"
            venda.save()

            NotificacaoModel.objects.create(
                tipo_destinatario="cliente",
                destinatario=venda.submetido_por.user,
                titulo="Proposta Rejeitada",
                mensagem=f"Sua proposta #{venda.id} foi rejeitada.",
                tipo="proposta_rejeitada",
            )

            return JsonResponse({"status": "ok"})

        except VendaModel.DoesNotExist:
            return JsonResponse(
                {"status": "erro", "mensagem": "Proposta não encontrada"}
            )
        except Exception as e:
            return JsonResponse(
                {"status": "erro", "mensagem": f"Erro ao recusar: {e!s}"}
            )

    return JsonResponse({"status": "erro", "mensagem": "Método não permitido"})


def about(request: HttpRequest):
    return render(request, "about.html")


@login_required(login_url="/login")
def adicionar_ao_carrinho(request: HttpRequest):
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            equipamento_id = body.get("equipamento_id")

            equipamento = EquipamentoModel.objects.get(id=equipamento_id)
            carrinho, _ = CarrinhoModel.objects.get_or_create(utilizador=request.user)
            equipamento.status = "carrinho"
            equipamento.save()
            item, created = ItemCarrinhoModel.objects.get_or_create(
                carrinho=carrinho,
                equipamento=equipamento,
            )

            if not created:
                item.save()

            total_itens = ItemCarrinhoModel.objects.filter(carrinho=carrinho).count()

            return JsonResponse({"success": True, "total_itens": total_itens})

        except EquipamentoModel.DoesNotExist:
            return JsonResponse(
                {"success": False, "error": "Equipamento não encontrado."}, status=404
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=400)

    return JsonResponse({"success": False, "error": "Método inválido."}, status=405)


@login_required(login_url="/login")
def total_itens_carrinho(request: HttpRequest):
    user = cast("ClienteModel", request.user)
    carrinho = CarrinhoModel.objects.filter(utilizador=user).first()
    total = sum(item.quantidade for item in carrinho.itens.all()) if carrinho else 0
    return JsonResponse({"total": total})


@login_required(login_url="/login")
def total_notificacoes(request: HttpRequest):
    user = cast("User", request.user)
    total = NotificacaoModel.objects.filter(destinatario_id=user.id, lida=False).count()
    return JsonResponse({"total": total})


@login_required(login_url="/login")
def atualizar_dados(request: HttpRequest):
    user = cast("User", request.user)
    dados_atualizacao: dict[str, str] = {}
    if request.method == "POST":
        cliente = ClienteModel.objects.get(user=user)

        dados_atualizacao["nome_completo"] = request.POST.get(
            "nome_completo", ""
        ).strip()
        email = request.POST.get("email", "").strip()
        dados_atualizacao["email"] = email
        contacto = request.POST.get("contacto", "").strip()
        dados_atualizacao["contacto"] = contacto
        username = request.POST.get("nickname", "").strip()
        dados_atualizacao["nickname"] = username
        dados_atualizacao["nif"] = request.POST.get("nif", "").strip()

        if (
            ClienteModel.objects.exclude(pk=user.cliente.pk)
            .filter(contacto=contacto)
            .exists()
        ):
            campo = "contacto"
            messages.error(
                request,
                "Este contacto já está em uso por outro cliente",
                extra_tags=f"{campo} dados_pessoais",
            )
            return redirect("cliente_page")

        try:
            service_atualizar_cliente(cliente.id, dados_atualizacao)
            user.cliente.user.email = email  # Atualiza também no User
            user.cliente.user.username = username
            user.cliente.user.save()
            messages.success(
                request,
                "Alterações realizadas com sucesso!",
                extra_tags="atualizar_dados",
            )
            return redirect("cliente_page")

        except ValidacaoError as e:
            # for campo, erro in e.errors_dict.items():
            #     messages.error(
            #         request, erro[0]["message"], extra_tags=f"{campo} dados_pessoais"
            #     )
            #     print("ERRO: ", campo, erro)

            #     return redirect("cliente_page")
            for erros in e.errors_dict.values():
                for campo, erro in erros.items():
                    messages.error(
                        request, erro["message"], extra_tags=f"{campo} dados_pessoais"
                    )
                    print("ERRO: ", campo, erro)

                    return redirect("cliente_page")

        except Exception as e:
            messages.error(request, f"Erro inesperado: {e!s}")

        return redirect("cliente_page")

    return redirect("cliente_page")


@login_required(login_url="/login")
def adicionar_morada(request: HttpRequest):
    user = cast("User", request.user)
    form = EnderecoForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        endereco = form.save(commit=False)
        endereco.save()
        # Obtém o cliente logado
        cliente = ClienteModel.objects.get(user=user)

        tipo_morada = request.POST.get("tipo_morada")

        if tipo_morada == "entrega":
            cliente.endereco_envio = endereco
        elif tipo_morada == "faturacao":
            cliente.endereco_faturacao = endereco

        cliente.save()

        messages.success(
            request, "Morada adicionada com sucesso!", extra_tags="morada_adicionada"
        )

        return redirect(cliente_page)

    return render(request, "cliente.html", {"form": form})


@login_required(login_url="/login")
def editar_morada(request: HttpRequest):
    user = cast("User", request.user)
    cliente = ClienteModel.objects.get(user=user)
    contexto: dict[str, str] = {}
    tipo_morada = request.POST.get("tipo_morada")
    dados_endereco: dict[str, str] = {}
    if (tipo_morada == "entrega" and cliente.endereco_envio) or (
        tipo_morada == "faturacao" and cliente.endereco_faturacao
    ):
        dados_endereco["rua"] = request.POST.get("rua", "").strip()
        dados_endereco["numero"] = request.POST.get("numero", "").strip()
        dados_endereco["codigo_postal"] = request.POST.get("codigo_postal", "").strip()
        dados_endereco["cidade"] = request.POST.get("cidade", "").strip()
        dados_endereco["distrito"] = request.POST.get("distrito", "").strip()

    if request.method == "POST":
        dados_atualizacao: dict[str, dict[str, str]] = {}

        if tipo_morada == "entrega":
            dados_atualizacao["endereco_envio"] = dados_endereco
        elif tipo_morada == "faturacao":
            dados_atualizacao["endereco_faturacao"] = dados_endereco

        try:
            service_atualizar_cliente(cliente.id, dados_atualizacao)

            messages.success(
                request,
                "Alterações realizadas com sucesso!",
                extra_tags="editar_morada",
            )
            return redirect("cliente_page")

        except ValidacaoError as e:
            for erros in e.errors_dict.values():
                for campo, erro in erros.items():
                    if tipo_morada == "entrega":
                        messages.error(
                            request, erro["message"], extra_tags=f"{campo} entrega"
                        )
                    elif tipo_morada == "faturacao":
                        messages.error(
                            request, erro["message"], extra_tags=f"{campo} faturacao"
                        )
                    print("ERRO: ", campo, erro)

                    return redirect("cliente_page")

        except Exception as e:
            messages.error(request, f"Erro inesperado: {e!s}")

    return render(request, "cliente.html", contexto)


@login_required(login_url="/login")
def remover_morada(request: HttpRequest):
    user = cast("User", request.user)
    cliente = ClienteModel.objects.get(user=user)
    tipo_morada = request.POST.get("tipo_morada")
    if request.method == "POST":
        if tipo_morada == "entrega" and cliente.endereco_envio:
            endereco = cliente.endereco_envio
            cliente.endereco_envio = None
            cliente.save()
            endereco.delete()
            messages.success(
                request,
                "Endereço de envio eliminado com sucesso.",
                extra_tags="remover_morada",
            )

        elif tipo_morada == "faturacao" and cliente.endereco_faturacao:
            endereco = cliente.endereco_faturacao
            cliente.endereco_faturacao = None
            cliente.save()
            endereco.delete()
            messages.success(
                request,
                "Endereço de faturação eliminado com sucesso.",
                extra_tags="remover_morada",
            )

        else:
            messages.warning(request, "Tipo de morada inválido ou morada inexistente.")

    else:
        messages.error(request, "Requisição inválida.")

    return redirect("cliente_page")


@login_required(login_url="/login")
def alterar_password(request: HttpRequest):
    contexto: dict[str, str] = {}

    if request.method == "POST":
        # Recuperar as password enviadas pelo utilizador
        password_atual = request.POST.get("password_atual", "").strip()
        nova_password = request.POST.get("nova_password", "").strip()
        confirmar_password = request.POST.get("confirmar_password", "").strip()

        # Verificar se a paswword atual é válida
        user = cast("User", request.user)

        if not user.check_password(password_atual):
            contexto["erro_atual"] = "Password não está correta"
            return render(request, "cliente.html", contexto)

        # Verificar se a nova password e a confirmação são iguais
        if nova_password != confirmar_password:
            contexto["erro_confirm"] = "Passwords não são iguais"
            return render(request, "cliente.html", contexto)

        # Atualizar a password do user
        user.set_password(nova_password)
        user.save()

        # Atualizar a sessão de autenticação
        update_session_auth_hash(request, user)

        messages.success(
            request, "Password alterada com sucesso!", extra_tags="alterar_password"
        )

        return redirect("cliente_page")

    return render(request, "cliente.html", contexto)


@login_required(login_url="/login")
def remover_conta(request: HttpRequest):
    if request.method == "POST":
        password_atual = request.POST.get("password_atual", "").strip()
        contexto = {}
        # Verificar se a paswword atual é válida
        user = request.user

        if not user.check_password(password_atual):
            contexto["erro_atual_remover"] = "Password não está correta"
            return render(request, "cliente.html", contexto)
        request.user.delete()
        logout(request)
        return redirect("home")
    return redirect("cliente_page")


@login_required(login_url="/login")
def lista_vendas(request):
    user = request.user
    vendas = (
        TransacaoModel.objects.prefetch_related("equipamentos").all().order_by("-data")
    )

    context = {"vendas": vendas}

    # Verifica se o user é empregado ou cliente
    if hasattr(user, "empregado"):
        context["empregado"] = user.empregado
    elif hasattr(user, "cliente"):
        context["cliente"] = user.cliente

    return render(request, "lista_vendas.html", context)


@login_required(login_url="/login")
def lista_fichas(request):
    fichas = (
        FichaEquipamentoModel.objects.prefetch_related("equipamentos")
        .all()
        .order_by("-id")
    )

    context = {"fichas": fichas}

    return render(request, "lista_fichas.html", context)


@login_required(login_url="/login")
def filtrar_fichas_empregados(request):
    fichas = FichaEquipamentoModel.objects.all().order_by("-id")

    codigo = request.GET.get("codigo")
    if codigo:
        fichas = fichas.filter(codigo_barras=codigo)

    return render(request, "lista_fichas.html", {"fichas": fichas})


@login_required(login_url="/login")
def lista_equipamentos_empregados(request):
    equipamentos = (
        EquipamentoModel.objects.select_related("ficha_equipamento")
        .all()
        .order_by("-id")
    )
    return render(
        request, "lista_equipamentos_empregado.html", {"equipamentos": equipamentos}
    )


@login_required(login_url="/login")
def filtrar_equipamentos_empregados(request):
    equipamentos = (
        EquipamentoModel.objects.select_related("ficha_equipamento")
        .all()
        .order_by("-id")
    )

    exemplar_id = request.GET.get("id")
    if exemplar_id:
        equipamentos = equipamentos.filter(numero_exemplar=exemplar_id)

    return render(
        request, "lista_equipamentos_empregado.html", {"equipamentos": equipamentos}
    )


@login_required(login_url="/login")
def toggle_equipamento_venda(request):
    if request.method == "POST":
        data = json.loads(request.body)
        equipamento_id = str(data.get("equipamento_id"))

        if not equipamento_id:
            return JsonResponse({"erro": "ID inválido"}, status=400)

        equipamentos = request.session.get("equipamentos_para_venda", [])

        if equipamento_id in equipamentos:
            equipamentos.remove(equipamento_id)
            adicionado = False
        else:
            equipamentos.append(equipamento_id)
            adicionado = True

        request.session["equipamentos_para_venda"] = equipamentos
        return JsonResponse(
            {"sucesso": True, "adicionado": adicionado, "contador": len(equipamentos)}
        )

    return JsonResponse({"erro": "Método não permitido"}, status=405)


@login_required(login_url="/login")
def equipamentos_venda_empregado(request):
    equipamento_ids = request.session.get("equipamentos_para_venda", [])

    equipamentos = EquipamentoModel.objects.filter(id__in=equipamento_ids)
    total_artigos = equipamentos.count()

    carrinho_total = sum(e.preco_final for e in equipamentos)
    return render(
        request,
        "empregado_carrinho_venda.html",
        {
            "equipamentos_venda_lista": equipamentos,
            "total_artigos": total_artigos,
            "carrinho_total": carrinho_total,
        },
    )


@login_required(login_url="/login")
def empregado_efetuar_venda(request):
    if request.method == "POST":
        equipamento_ids = request.session.get("equipamentos_para_venda", [])
        equipamentos = EquipamentoModel.objects.filter(id__in=equipamento_ids)

        if not equipamentos:
            messages.error(request, "Nenhum equipamento selecionado para venda.")
            return redirect("equipamentos_venda_empregado")

        preco_total = sum(e.preco_final for e in equipamentos)

        transacao = TransacaoModel.objects.create(
            utilizador=request.user,
            preco_total=preco_total,
        )
        transacao.equipamentos.set(equipamentos)

        request.session["equipamentos_para_venda"] = []

        messages.success(
            request, f"Venda registada com sucesso. Total: €{preco_total:.2f}"
        )

        return redirect("painel")

    return redirect("equipamentos_venda_empregado")


@login_required(login_url="/login")
def remover_equipamento_venda_empregado(request):
    data = json.loads(request.body)
    equipamento_id = str(data.get("equipamento_id"))

    equipamentos = request.session.get("equipamentos_para_venda", [])

    if equipamento_id in equipamentos:
        equipamentos.remove(equipamento_id)
        request.session["equipamentos_para_venda"] = equipamentos

    return JsonResponse({"sucesso": True, "contador": len(equipamentos)})


@login_required(login_url="/login")
def validar_campo_morada(request):
    campo = request.POST.get("campo")
    valor = request.POST.get("valor", "").strip()
    tipo_morada = request.POST.get("tipo_morada", "envio")

    print(campo)
    print(valor)
    if campo not in {
        "rua",
        "numero",
        "codigo_postal",
        "cidade",
        "distrito",
    }:
        return JsonResponse({"valido": False, "erro": "Campo inválido."})

    dados_validar = {campo: valor}
    dict_erros = {}

    endereco = EnderecoModel()  # instancia vazia para validação
    aplicar_e_validar_patch(
        endereco, EnderecoForm, dados_validar, dict_erros, "endereco"
    )
    print(dict_erros)

    if "endereco" in dict_erros and campo in dict_erros["endereco"]:
        erro_msg = dict_erros["endereco"][campo]["message"]
        print(erro_msg)
        return JsonResponse({"valido": False, "erro": erro_msg})
    return JsonResponse({"valido": True, "erro": ""})


@login_required(login_url="/login")
def validar_campo_dados_pessoais(request):
    if request.method != "POST":
        return JsonResponse({"valido": False, "erro": "Método inválido."})
    cliente = ClienteModel.objects.get(user=request.user)
    campo = request.POST.get("campo")
    valor = request.POST.get("valor", "").strip()

    campos_validos = {"nome_completo", "email", "contacto", "nickname", "nif"}

    if campo not in campos_validos:
        return JsonResponse({"valido": False, "erro": "Campo inválido."})

    if (
        campo == "contacto"
        and ClienteModel.objects.exclude(pk=request.user.cliente.pk)
        .filter(contacto=valor)
        .exists()
    ):
        return JsonResponse(
            {"valido": False, "erro": "Este contacto já está em uso por outro cliente"}
        )

    dados_validar = {campo: valor}
    dict_erros = {}

    cliente = ClienteModel()  # instancia vazia para validação
    aplicar_e_validar_patch(cliente, ClienteForm, dados_validar, dict_erros, "cliente")

    if "cliente" in dict_erros and campo in dict_erros["cliente"]:
        erro_msg = dict_erros["cliente"][campo]["message"]
        return JsonResponse({"valido": False, "erro": erro_msg})
    return JsonResponse({"valido": True, "erro": ""})


@login_required(login_url="/login")
def interesse_form(request):
    user = cast("User", request.user)
    lojas = LojaModel.objects.all()
    if request.method == "POST":
        marca = request.POST.get("marca", "").strip()
        modelo = request.POST.get("modelo", "").strip()
        min_preco = request.POST.get("min_preco", "").strip()
        max_preco = request.POST.get("max_preco", "").strip()
        min_ano = request.POST.get("min_ano", "").strip()
        max_ano = request.POST.get("max_ano", "").strip()
        loja_id = request.POST.get("loja", "").strip()
        equipamentos = EquipamentoModel.objects.select_related(
            "ficha_equipamento"
        ).filter(status="disponivel")
        loja_in = LojaModel.objects.get(id=loja_id) if loja_id else None

        for equipamento in equipamentos:
            ficha = equipamento.ficha_equipamento
            # Verifica se marca e modelo batem certo
            if (
                ficha.marca.lower() != marca.lower()
                or ficha.modelo.lower() != modelo.lower()
            ):
                continue

            # Verifica preço
            if min_preco and equipamento.preco_final < min_preco:
                continue
            if max_preco and equipamento.preco_final > min_preco:
                continue

            # Verifica ano
            if min_ano and ficha.ano_lancamento < min_ano:
                continue
            if max_ano and ficha.ano_lancamento > max_ano:
                continue

            messages.error(
                request,
                "Já está disponível pelo menos um equipamento com estas características nas nossas lojas.",
                extra_tags="erro_interesse",
            )
            return render(request, "interesse_form.html", {"lojas": lojas})

        if not marca or not modelo:
            messages.error(request, "Marca e modelo são obrigatórios.")
            return render(request, "interesse_form.html", {"lojas": lojas})

        try:
            cliente = ClienteModel.objects.get(user=user)
        except ClienteModel.DoesNotExist:
            messages.error(request, "Cliente não encontrado.")
            return redirect("home")

        InteresseModel.objects.create(
            cliente=cliente,
            marca=marca,
            modelo=modelo,
            loja=loja_in,
            preco_min=min_preco or None,
            preco_max=max_preco or None,
            ano_min=min_ano or None,
            ano_max=max_ano or None,
        )

        messages.success(
            request,
            "Interesse registado com sucesso.",
            extra_tags="interesse_adicionado",
        )
        return redirect("interesse_form")

    return render(request, "interesse_form.html", {"lojas": lojas})


@login_required(login_url="/login")
def equipamento_recente(request):
    mais_recente = (
        EquipamentoModel.objects.filter(status="disponivel").order_by("-id").first()
    )

    print(mais_recente)
    if mais_recente:
        return JsonResponse({"ultimo_id": mais_recente.id})
    return JsonResponse({"ultimo_id": None})


@login_required(login_url="/login")
def check_novos_equipamentos(request):
    cliente = request.user.cliente
    interesses = InteresseModel.objects.filter(cliente=cliente)
    equipamentos = EquipamentoModel.objects.select_related(
        "ficha_equipamento", "loja"
    ).filter(status="disponivel")

    novos = []
    interesses_para_remover = []

    for interesse in interesses:
        for equipamento in equipamentos:
            ficha = equipamento.ficha_equipamento

            # Verifica se marca e modelo batem certo
            if (
                ficha.marca.lower() != interesse.marca.lower()
                or ficha.modelo.lower() != interesse.modelo.lower()
            ):
                continue

            # Verifica preço
            if interesse.preco_min and equipamento.preco_final < interesse.preco_min:
                continue
            if interesse.preco_max and equipamento.preco_final > interesse.preco_max:
                continue

            # Verifica ano
            if interesse.ano_min and ficha.ano_lancamento < interesse.ano_min:
                continue
            if interesse.ano_max and ficha.ano_lancamento > interesse.ano_max:
                continue
            if (
                interesse.loja
                and equipamento.loja
                and equipamento.loja != interesse.loja
            ):
                continue
            novos.append(
                {
                    "id": equipamento.id,
                    "marca": ficha.marca,
                    "modelo": ficha.modelo,
                    "preco": float(equipamento.preco_final),
                    "ano": ficha.ano_lancamento,
                }
            )
            origem = ""
            # Define a origem da disponibilidade
            origem = (
                f"na loja {interesse.loja.nome}" if interesse.loja else "no sistema"
            )
            # Cria notificação para o cliente
            NotificacaoModel.objects.create(
                destinatario=request.user,
                titulo="Novo equipamento disponível!",
                mensagem=f"Novo {interesse.marca} {interesse.modelo} disponível {origem}.",
                tipo="equipamento_disponivel",
            )

            interesses_para_remover.append(interesse.id)

    InteresseModel.objects.filter(id__in=interesses_para_remover).delete()

    return JsonResponse({"novos_equipamentos": novos})


@login_required
def historico_compras(request: HttpRequest):
    user = cast("User", request.user)
    transacoes = (
        TransacaoModel.objects.prefetch_related("equipamentos")
        .filter(utilizador=user)
        .order_by("-data")
    )
    print(transacoes)

    return render(request, "historico-compras.html", {"transacoes": transacoes})


def listar_equipamentos(request: HttpRequest):
    user = cast("User", request.user)
    # Filtra equipamentos que estão disponíveis (status="disponivel")
    equipamentos = EquipamentoModel.objects.select_related("ficha_equipamento").filter(
        status=EquipamentoModel.EstadoEquipamento.DISPONIVEL
    )

    cliente = None
    interesses: QuerySet[FavoritoModel] = FavoritoModel.objects.none()
    notificacoes = []
    notificacoes_limpas = []
    data = datetime.now(tz=UTC)

    if request.user.is_authenticated:
        cliente = ClienteModel.objects.get(user=user)
        interesses = FavoritoModel.objects.filter(cliente=cliente).select_related(
            "equipamento__ficha_equipamento"
        )
        notificacoes = request.session.get("notificacoes", [])
        notificacoes_limpas = request.session.get("notificacoes_limpas", [])

        for interesse in interesses:
            equipamento = interesse.equipamento
            ficha = equipamento.ficha_equipamento
            mensagem = f"Produto de interesse disponível: {ficha.marca} {ficha.modelo}!"
            if (
                mensagem not in [n["mensagem"] for n in notificacoes]
                and mensagem not in notificacoes_limpas
            ):
                notificacoes.append(
                    {"mensagem": mensagem, "data": data.strftime("%Y-%m-%d %H:%M:%S")}
                )

    for equipamento in equipamentos:
        ficha = equipamento.ficha_equipamento
        mensagem = f"Novo equipamento disponível: {ficha.marca} {ficha.modelo}!"
        if (
            mensagem not in [n["mensagem"] for n in notificacoes]
            and mensagem not in notificacoes_limpas
        ):
            notificacoes.append(
                {"mensagem": mensagem, "data": data.strftime("%Y-%m-%d %H:%M:%S")}
            )

    request.session["notificacoes"] = notificacoes
    equipamentos = EquipamentoModel.objects.filter(status="disponivel")
    dados = []
    for equipamento in equipamentos:
        ficha = equipamento.ficha_equipamento
        dados.append(
            {
                "id": equipamento.id,
                "numero_exemplar": equipamento.numero_exemplar,
                "data_disponibilizacao": equipamento.data_disponibilizacao.strftime(
                    "%Y-%m-%d"
                ),
                "estado_conservacao": equipamento.estado_conservacao,
                "preco_final": float(equipamento.preco_final),
                "status": equipamento.status,
                "interesse": (
                    FavoritoModel.objects.filter(
                        cliente=cliente, equipamento=equipamento
                    ).exists()
                    if cliente
                    else False
                ),
                "ficha_equipamento": {
                    "id": ficha.id,
                    "codigo_barras": ficha.codigo_barras,
                    "marca": ficha.marca,
                    "modelo": ficha.modelo,
                    "tipo": ficha.tipo,
                    "preco_base": float(ficha.preco_base),
                    "ano_lancamento": ficha.ano_lancamento,
                    "equipamento_imagem": ficha.equipamento_imagem.url
                    if ficha.equipamento_imagem
                    else None,
                },
            }
        )

    return JsonResponse(dados, safe=False)


def listar_organizacoes(request):
    organizacoes = OrganizacaoModel.objects.select_related("endereco").all()
    projetos = (
        ProjetoBeneficenciaModel.objects.select_related("organizacao")
        .prefetch_related("necessidades")
        .all()
    )

    data_orgs = []
    for org in organizacoes:
        data_orgs.append(
            {
                "id": org.id,
                "nome": org.nome,
                "nipc": org.nipc,
                "area_atuacao": org.area_atuacao,
                "descricao": org.descricao,
                "logo": org.logo.url if org.logo else None,
                "contacto": org.contacto,
                "email": org.email,
                "endereco": {
                    "rua": org.endereco.rua,
                    "numero": org.endereco.numero,
                    "cidade": org.endereco.cidade,
                },
            }
        )

    data_projetos = []
    for p in projetos:
        necessidades_data = []
        for n in p.necessidades.all():
            filtro_doacoes = Q(projeto=p)
            if getattr(n, "ficha_equipamento", None):
                filtro_doacoes &= Q(ficha_equipamento=n.ficha_equipamento)
            elif getattr(n, "tipo_texto", None):
                filtro_doacoes &= Q(tipo_texto=n.tipo_texto)
            else:
                filtro_doacoes &= Q(pk__isnull=True)  # nunca bate

            total_doado = (
                DoacaoModel.objects.filter(filtro_doacoes)
                .aggregate(total=Sum("quantidade"))
                .get("total")
                or 0
            )

            necessidade_quantidade = getattr(n, "quantidade", 1) or 1
            quantidade_restante = max(necessidade_quantidade - total_doado, 0)

            necessidades_data.append(
                {
                    "id": n.id,
                    "tipo_texto": getattr(n, "tipo_texto", None),
                    "quantidade": necessidade_quantidade,
                    "quantidade_restante": quantidade_restante,
                    "ficha_equipamento": {
                        "id": n.ficha_equipamento.id,
                        "tipo": n.ficha_equipamento.tipo,
                    }
                    if getattr(n, "ficha_equipamento", None)
                    else None,
                }
            )

        data_projetos.append(
            {
                "id": p.id,
                "organizacao": {"id": p.organizacao.id},
                "necessidades": necessidades_data,
            }
        )

    return JsonResponse({"organizacoes": data_orgs, "projetos": data_projetos})


def atualizar_necessidade_apos_doacao(doacao: DoacaoModel):
    def normalizar(txt) -> str:
        return (txt or "").strip()

    necessidade = None

    if doacao.ficha_equipamento:
        # Tenta por projeto primeiro
        necessidade = NecessidadeProjetoModel.objects.filter(
            projeto=doacao.projeto, ficha_equipamento=doacao.ficha_equipamento
        ).first()

        # Se não encontrou, tenta por organização
        if not necessidade:
            necessidade = NecessidadeProjetoModel.objects.filter(
                projeto__organizacao=doacao.projeto.organizacao,
                ficha_equipamento=doacao.ficha_equipamento,
            ).first()

    elif doacao.tipo_texto:
        texto = normalizar(doacao.tipo_texto)

        # Tenta por projeto primeiro
        necessidade = NecessidadeProjetoModel.objects.filter(
            projeto=doacao.projeto, tipo_texto__iexact=texto
        ).first()

        # Se não encontrou, tenta por organização
        if not necessidade:
            necessidade = NecessidadeProjetoModel.objects.filter(
                projeto__organizacao=doacao.projeto.organizacao,
                tipo_texto__iexact=texto,
            ).first()

    if not necessidade:
        print(
            f"Nenhuma necessidade encontrada p/ ONG {doacao.projeto.organizacao.id} "
            f"(projeto={doacao.projeto.id}, ficha={getattr(doacao.ficha_equipamento, 'id', None)}, "
            f"texto='{doacao.tipo_texto}')"
        )
        return

    nova_qtd = max(necessidade.quantidade - doacao.quantidade, 0)
    necessidade.quantidade = nova_qtd
    necessidade.save(update_fields=["quantidade"])


def criar_doacao(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponseBadRequest("JSON inválido")

    projeto_id = data.get("projeto_id")
    tipo_texto = data.get("tipo_texto")
    quantidade = data.get("quantidade")
    ficha_equipamento = data.get("ficha_equipamento")

    # Validações básicas
    if not projeto_id:
        return HttpResponseBadRequest("Campo 'projeto_id' é obrigatório.")
    if not quantidade or not isinstance(quantidade, int) or quantidade < 1:
        return HttpResponseBadRequest("Campo 'quantidade' inválido.")

    # Busca o projeto
    try:
        projeto = ProjetoBeneficenciaModel.objects.get(id=projeto_id)
    except ProjetoBeneficenciaModel.DoesNotExist:
        return HttpResponseBadRequest("Projeto não encontrado.")

    print(ficha_equipamento)
    print(data)
    print("chegou")
    if ficha_equipamento:
        try:
            ficha_equipamento = FichaEquipamentoModel.objects.get(id=ficha_equipamento)
        except FichaEquipamentoModel.DoesNotExist:
            return HttpResponseBadRequest("Ficha de equipamento não encontrada.")

    doador = ClienteModel.objects.get(user=request.user)
    doacao = DoacaoModel.objects.create(
        projeto=projeto,
        tipo_texto=tipo_texto,
        quantidade=quantidade,
        ficha_equipamento=ficha_equipamento,
        doador=doador,
    )
    print("antes")
    atualizar_necessidade_apos_doacao(doacao)

    return JsonResponse(
        {"success": True, "message": "Doação criada com sucesso", "id": doacao.id}
    )


def lojas(request: HttpRequest):
    lojas = service_obter_todas_lojas()
    dados_lojas = list(
        lojas.values(
            "nome",
            "contacto",
            "email",
            "endereco",
            "latitude",
            "longitude",
            "endereco__rua",
            "endereco__numero",
            "endereco__codigo_postal",
            "endereco__cidade",
            "endereco__distrito",
        )
    )
    lojas_json = json.dumps(dados_lojas, cls=DjangoJSONEncoder)

    context = {
        "lojas_json": lojas_json,
    }
    return render(request, "lojas.html", context)


@csrf_exempt
@login_required(login_url="/login")
def atualizar_quantidade_item(request: HttpRequest):
    user = cast("User", request.user)
    if request.method == "POST":
        data = json.loads(request.body)
        item_id = data.get("item_id")
        nova_quantidade = data.get("quantidade")

        try:
            carrinho = CarrinhoModel.objects.get(utilizador=user)
            item = carrinho.itens.get(id=item_id)
            item.quantidade = nova_quantidade
            item.save()
            total_artigos = sum(i.quantidade for i in carrinho.itens.all())
            return JsonResponse(
                {
                    "success": True,
                    "preco_total": float(item.preco_total),
                    "carrinho_total": float(carrinho.preco_total),
                    "total_artigos": total_artigos,
                }
            )
        except Exception as e:
            return JsonResponse({"erro": str(e)}, status=400)
    return JsonResponse({"erro": "Método inválido"}, status=405)


@csrf_exempt
@login_required(login_url="/login")
def remover_item_carrinho(request: HttpRequest):
    user = cast("User", request.user)
    if request.method == "POST":
        data = json.loads(request.body)
        item_id = data.get("item_id")
        try:
            carrinho = CarrinhoModel.objects.get(utilizador=user)
            item = carrinho.itens.get(id=item_id)
            equipamento = item.equipamento
            equipamento.status = "disponivel"
            equipamento.save()
            item.delete()
            total_artigos = sum(i.quantidade for i in carrinho.itens.all())
            return JsonResponse(
                {
                    "success": True,
                    "carrinho_total": float(carrinho.preco_total),
                    "total_artigos": total_artigos,
                }
            )
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"error": "Método inválido"}, status=405)


def listar_ficha_equipamento(request: HttpRequest):
    fichas = FichaEquipamentoModel.objects.values(
        "id",
        "codigo_barras",
        "marca",
        "modelo",
        "tipo",
        "preco_base",
        "ano_lancamento",
    )

    return JsonResponse(list(fichas), safe=False)


def empregado(request: HttpRequest):
    return render(request, "empregado.html")


@login_required(login_url="/login")
def painel(request: HttpRequest):
    total_valor = TransacaoModel.objects.aggregate(total=Sum("preco_total"))[
        "total"
    ] or Decimal("0.00")
    context = {
        "total_fichas": FichaEquipamentoModel.objects.count(),
        "total_equipamentos": EquipamentoModel.objects.count(),
        "total_empregados": EmpregadoModel.objects.count(),
        "total_clientes": ClienteModel.objects.count(),
        "total_vendas": TransacaoModel.objects.count(),
        "total_valor": total_valor,
    }
    return render(request, "painel.html", context)


@login_required(login_url="/login")
def propostas(request: HttpRequest):
    filtro = request.GET.get("filtro", "pendente")

    vendas = VendaModel.objects.select_related("ficha_equipamento", "submetido_por")

    if filtro == "finalizada":
        propostas = vendas.exclude(
            estado_venda=VendaModel.EstadoVendaChoices.PENDENTE
        ).order_by("-data_submissao")
    else:
        propostas = vendas.filter(
            estado_venda=VendaModel.EstadoVendaChoices.PENDENTE
        ).order_by("-data_submissao")
        filtro = "pendente"

    return render(request, "propostas.html", {"propostas": propostas, "filtro": filtro})


@login_required(login_url="/login")
def ficha_equipamento_empregado(request: HttpRequest):
    if request.method == "POST":
        form = FichaEquipamentoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("painel")
    else:
        form = FichaEquipamentoForm()

    return render(request, "ficha_equipamento_empregado.html", {"form": form})


@login_required(login_url="/login")
def equipamento_empregado(request: HttpRequest):
    if request.method == "POST":
        form = EquipamentoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("painel")
    else:
        form = EquipamentoForm()

    return render(request, "equipamento_empregado.html", {"form": form})


@login_required(login_url="/login")
def efetuar_compra(request: HttpRequest):
    user = cast("User", request.user)
    if request.method == "POST":
        try:
            transacao = service_criar_transacao(user.id)
            messages.success(request, f"Compra #{transacao.id} efetuada com sucesso!")
        except Exception as e:
            messages.error(request, f"Ocorreu um erro: {e!s}")
        return redirect("carrinho")  # ou outro nome de página
    return redirect("home")


@login_required(login_url="/login")
def favoritos(request: HttpRequest):
    user = cast("User", request.user)
    cliente = ClienteModel.objects.get(user=user)

    # Recupera os interesses
    favoritos_db = FavoritoModel.objects.filter(cliente=cliente).select_related(
        "equipamento__ficha_equipamento"
    )

    # Converte os interesses do banco de dados para o formato usado na sessão
    favoritos = [
        {
            "id": favorito.equipamento.id,
            "marca": favorito.equipamento.ficha_equipamento.marca,
            "modelo": favorito.equipamento.ficha_equipamento.modelo,
            "tipo": favorito.equipamento.ficha_equipamento.tipo,
            "imagem": favorito.equipamento.ficha_equipamento.equipamento_imagem,
            "preco_final": float(favorito.equipamento.preco_final),
            "estado_conservacao": favorito.equipamento.estado_conservacao,
            "data_disponibilizacao": favorito.equipamento.data_disponibilizacao.strftime(
                "%Y-%m-%d"
            ),
        }
        for favorito in favoritos_db
    ]

    # Renderiza a página com os equipamentos de interesse
    return render(request, "favoritos.html", {"equipamentos": favoritos})


@login_required(login_url="/login")
def registar_favorito(request: HttpRequest):
    user = cast("User", request.user)
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            equipamento_id = body.get("equipamento_id")

            # Verifica se o equipamento_id é válido
            if not equipamento_id or not str(equipamento_id).isdigit():
                return JsonResponse(
                    {"error": "ID do equipamento inválido."}, status=400
                )

            equipamento = EquipamentoModel.objects.select_related(
                "ficha_equipamento"
            ).get(id=equipamento_id)
            cliente = ClienteModel.objects.get(user=user)

            favorito_qs = FavoritoModel.objects.filter(
                cliente=cliente, equipamento=equipamento
            )

            if favorito_qs.exists():
                # Remove o favorito
                favorito_qs.delete()
                return JsonResponse(
                    {
                        "success": True,
                        "message": "Favorito removido com sucesso!",
                        "action": "removed",
                    }
                )

            # Caso contrário, cria o favorito
            FavoritoModel.objects.create(cliente=cliente, equipamento=equipamento)

            return JsonResponse(
                {
                    "success": True,
                    "message": "Favorito registado com sucesso!",
                    "action": "added",
                }
            )

        except EquipamentoModel.DoesNotExist:
            return JsonResponse({"error": "Equipamento não encontrado."}, status=404)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Método inválido."}, status=400)


@login_required(login_url="/login")
def limpar_favoritos(request: HttpRequest):
    if request.method == "POST":
        user = cast("User", request.user)
        try:
            body = json.loads(request.body)
            equipamento_id = body.get("equipamento_id")

            if not equipamento_id or not str(equipamento_id).isdigit():
                return JsonResponse(
                    {"error": "ID do equipamento inválido."}, status=400
                )

            cliente = ClienteModel.objects.get(user=user)
            favorito = FavoritoModel.objects.filter(
                cliente=cliente, equipamento__id=equipamento_id
            )

            if favorito.exists():
                favorito.delete()
                return JsonResponse(
                    {"success": True, "message": "Interesse removido com sucesso."}
                )

            return JsonResponse({"error": "Interesse não encontrado."}, status=404)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Método inválido."}, status=400)


@login_required(login_url="/login")
def obter_notificacoes(request):
    user = request.user
    notificacoes = NotificacaoModel.objects.filter(
        destinatario_id=user.id, lida=False
    ).order_by("-data_criada")

    data = [
        {
            "id": n.id,
            "titulo": n.titulo,
            "mensagem": n.mensagem,
            "data_criada": n.data_criada.strftime("%d/%m/%Y %H:%M"),
            "tipo": n.tipo,
        }
        for n in notificacoes
    ]

    return JsonResponse({"notificacoes": data})


@login_required(login_url="/login")
def limpar_notificacoes(request: HttpRequest):
    if request.method == "POST":
        try:
            user = cast("User", request.user)

            NotificacaoModel.objects.filter(destinatario_id=user.id, lida=False).update(
                lida=True
            )

            return JsonResponse(
                {
                    "success": True,
                    "message": "Notificações marcadas como lidas com sucesso!",
                }
            )
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    return JsonResponse({"error": "Método inválido."}, status=400)


@login_required(login_url="/login")
def limpar_notificacao_individual(request, notificacao_id):
    if request.method == "POST":
        user = request.user
        try:
            notificacao = NotificacaoModel.objects.get(
                id=notificacao_id, destinatario=user
            )
            notificacao.lida = True
            notificacao.save()
            return JsonResponse(
                {"success": True, "message": "Notificação marcada como lida."}
            )
        except NotificacaoModel.DoesNotExist:
            return JsonResponse({"error": "Notificação não encontrada."}, status=404)
    return JsonResponse({"error": "Método inválido."}, status=400)


def pesquisar_equipamentos(request: HttpRequest):
    if request.method == "GET":
        termo_pesquisa = request.GET.get(
            "q", ""
        ).strip()  # Obtém o termo de pesquisa da query string
        if termo_pesquisa:
            # Redireciona para a página de equipamentos com o termo de pesquisa como parâmetro
            url = f"{reverse('equipamento')}?q={termo_pesquisa}"
            return redirect(url)
    return redirect("equipamento")


@login_required(login_url="/login")
def reparacoes(request: HttpRequest):
    user = request.user
    cliente = ClienteModel.objects.get(user=user)  # Get the logged-in client

    if request.method == "POST":
        # Retrieve form data from the POST request
        marca = request.POST.get("marca")
        modelo = request.POST.get("modelo")
        tipo = request.POST.get("tipo")
        descricao_problema = request.POST.get("descricao_problema")

        # Create a new ReparacaoModel instance
        ReparacaoModel.objects.create(
            cliente=cliente,
            marca=marca,
            modelo=modelo,
            tipo=tipo,
            descricao_problema=descricao_problema,
            data_criacao=datetime.now(tz=datetime.UTC),
        )

    # Fetch all repair requests for the logged-in client
    reparacoes = ReparacaoModel.objects.filter(cliente=cliente)

    context = {
        "reparacoes": reparacoes,
    }
    return render(request, "reparacoes.html", context)


@login_required(login_url="/login")
def limpar_reparacoes(request: HttpRequest):
    user = request.user
    cliente = ClienteModel.objects.get(user=user)  # Get the logged-in client

    if request.method == "POST":
        # Delete all repair requests for the logged-in client
        ReparacaoModel.objects.filter(cliente=cliente).delete()

    return redirect("reparacoes")


@login_required(login_url="/login")
def reparacao_empregado(request: HttpRequest):
    reparacoes_em_espera = ReparacaoModel.objects.filter(
        diagnostico__isnull=True
    ).select_related("empregado")
    reparacoes_em_curso = ReparacaoModel.objects.filter(
        diagnostico__isnull=False
    ).select_related("empregado")
    lojas = LojaModel.objects.all()

    context = {
        "reparacoes_em_espera": reparacoes_em_espera,
        "reparacoes_em_curso": reparacoes_em_curso,
        "lojas": lojas,
    }
    return render(request, "reparacao_empregado.html", context)


@login_required(login_url="/login")
def atualizar_reparacao(request: HttpRequest, reparacao_id: int):
    if request.method == "POST":
        try:
            reparacao = ReparacaoModel.objects.get(pk=reparacao_id)
            reparacao.diagnostico = request.POST.get("diagnostico", "").strip()
            reparacao.pecas_substituir = request.POST.get(
                "pecas_substituir", ""
            ).strip()
            reparacao.custo_reparacao = request.POST.get("custo_reparacao", "").strip()
            reparacao.empregado = EmpregadoModel.objects.get(user=request.user)
            loja_id = request.POST.get("loja_id", None)
            if loja_id:
                reparacao.loja = LojaModel.objects.get(pk=loja_id)
            reparacao.save()

            NotificacaoModel.objects.create(
                tipo_destinatario="cliente",
                destinatario=reparacao.cliente.user,
                titulo="Atualização na Reparação",
                mensagem=(
                    f"A reparação do equipamento {reparacao.marca} {reparacao.modelo} foi atualizada."
                ),
                tipo="reparacao",
            )

            messages.success(request, "Reparação atualizada com sucesso!")
        except ReparacaoModel.DoesNotExist:
            messages.error(request, "Reparação não encontrada.")
        except EmpregadoModel.DoesNotExist:
            messages.error(request, "Empregado não encontrado.")
        except LojaModel.DoesNotExist:
            messages.error(request, "Loja não encontrada.")
        except Exception as e:
            messages.error(request, f"Erro ao atualizar reparação: {e!s}")
    return redirect("reparacao_empregado")


@login_required(login_url="/login")
def aceitar_reparacao(request: HttpRequest, reparacao_id: int):
    if request.method == "POST":
        try:
            reparacao = ReparacaoModel.objects.get(pk=reparacao_id)
            reparacao.aceito = True
            reparacao.estado = ReparacaoModel.EstadoReparacao.EM_CURSO
            reparacao.save()
            messages.success(request, "Reparação aceita com sucesso!")
        except ReparacaoModel.DoesNotExist:
            messages.error(request, "Reparação não encontrada.")
    return redirect("reparacoes")


@login_required(login_url="/login")
def recusar_reparacao(request: HttpRequest, reparacao_id: int):
    if request.method == "POST":
        try:
            reparacao = ReparacaoModel.objects.get(pk=reparacao_id)
            reparacao.delete()
            messages.success(request, "Reparação recusada com sucesso!")
        except ReparacaoModel.DoesNotExist:
            messages.error(request, "Reparação não encontrada.")
    return redirect("reparacoes")


@login_required(login_url="/login")
def marcar_concluido(request: HttpRequest, reparacao_id: int):
    if request.method == "POST":
        try:
            reparacao = ReparacaoModel.objects.get(pk=reparacao_id)
            reparacao.concluido = True
            reparacao.estado = ReparacaoModel.EstadoReparacao.CONCLUIDO
            reparacao.empregado = EmpregadoModel.objects.get(user=request.user)
            reparacao.save()

            NotificacaoModel.objects.create(
                tipo_destinatario="cliente",
                destinatario=reparacao.cliente.user,  # Send notification to the client
                titulo="Reparação Concluída",
                mensagem=(
                    f"A reparação do equipamento {reparacao.marca} {reparacao.modelo} foi concluída. "
                    f"Por favor, resgate o equipamento na loja."
                ),
                tipo="reparacao",
            )

            messages.success(request, "Reparação marcada como concluída!")
        except ReparacaoModel.DoesNotExist:
            messages.error(request, "Reparação não encontrada.")
        except EmpregadoModel.DoesNotExist:
            messages.error(request, "Empregado não encontrado.")
        except Exception as e:
            messages.error(request, f"Erro ao marcar reparação como concluída: {e!s}")
    return redirect("reparacao_empregado")


@login_required(login_url="/login")
def resgatar_equipamento(request: HttpRequest, reparacao_id: int):
    if request.method == "POST":
        try:
            reparacao = ReparacaoModel.objects.get(pk=reparacao_id)
            reparacao.delete()  # Remove the repair request after resgatar
            messages.success(request, "Equipamento resgatado com sucesso!")
        except ReparacaoModel.DoesNotExist:
            messages.error(request, "Reparação não encontrada.")
    return redirect("reparacoes")


@csrf_exempt
@login_required(login_url="/login")
def iniciar_checkout(request: HttpRequest):
    user = request.user
    carrinho = CarrinhoModel.objects.filter(utilizador=user).first()

    if not carrinho or not carrinho.itens.exists():
        return JsonResponse({"error": "Carrinho vazio"}, status=400)

    total_cents = int(carrinho.preco_total * 100)
    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="payment",
            line_items=[
                {
                    "price_data": {
                        "currency": "eur",
                        "product_data": {
                            "name": "Compra de equipamentos usados",
                        },
                        "unit_amount": total_cents,
                    },
                    "quantity": 1,
                }
            ],
            success_url=reverse("confirmar_compra"),
            cancel_url=reverse("carrinho"),
            # 💡 Adicional para fatura automática:
            customer_email=user.email,  # ou cria customer Stripe se preferires
            invoice_creation={"enabled": True},
        )

        return JsonResponse({"url": session.url})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@login_required(login_url="/login")
def confirmar_compra(request: HttpRequest):
    user = request.user
    try:
        transacao = service_criar_transacao(user.id)
        messages.success(request, f"Compra #{transacao.id} efetuada com sucesso!")
    except Exception as e:
        messages.error(request, f"Ocorreu um erro: {e!s}")
    return redirect("carrinho")


def obter_site_auth_url():
    auth_url = f"https://{settings.AUTH0_DOMAIN}/authorize"

    params = {
        "response_type": "code",
        "client_id": settings.AUTH0_CLIENT_ID,
        "redirect_uri": settings.AUTH0_WEB_CALLBACK_URL,
        "scope": "openid profile email",
        "screen_hint": "signup",
        "state": "website",
    }

    query_string = urllib.parse.urlencode(params)
    return f"{auth_url}?{query_string}"
