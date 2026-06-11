from django.urls import path

from website import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cliente_page", views.cliente_page, name="cliente_page"),
    path("carrinho", views.carrinho, name="carrinho"),
    path("registo", views.registo, name="registo"),
    path("equipamento", views.equipamento, name="equipamento"),
    path("login", views.logar, name="login"),
    path("logout", views.deslogar, name="logout"),
    path("about", views.about, name="about"),
    path("venda", views.venda, name="venda"),
    path("doar_equipamento", views.doar_equipamento, name="doar_equipamento"),
    path(
        "adicionar_ao_carrinho",
        views.adicionar_ao_carrinho,
        name="adicionar_ao_carrinho",
    ),
    path("atualizar_dados", views.atualizar_dados, name="atualizar_dados"),
    path("adicionar_morada", views.adicionar_morada, name="adicionar_morada"),
    path("editar_morada", views.editar_morada, name="editar_morada"),
    path("remover_morada", views.remover_morada, name="remover_morada"),
    path("historico_compras", views.historico_compras, name="historico_compras"),
    path("alterar_password", views.alterar_password, name="alterar_password"),
    path("interesse_form", views.interesse_form, name="interesse_form"),
    path(
        "check_novos_equipamentos/",
        views.check_novos_equipamentos,
        name="check_novos_equipamentos",
    ),
    path("lista_vendas", views.lista_vendas, name="lista_vendas"),
    path("lista_fichas", views.lista_fichas, name="lista_fichas"),
    path(
        "filtrar_fichas_empregados",
        views.filtrar_fichas_empregados,
        name="filtrar_fichas_empregados",
    ),
    path(
        "filtrar_equipamentos_empregados",
        views.filtrar_equipamentos_empregados,
        name="filtrar_equipamentos_empregados",
    ),
    path(
        "equipamentos_venda_empregado",
        views.equipamentos_venda_empregado,
        name="equipamentos_venda_empregado",
    ),
    path(
        "empregado_efetuar_venda",
        views.empregado_efetuar_venda,
        name="empregado_efetuar_venda",
    ),
    path(
        "toggle-equipamento-venda",
        views.toggle_equipamento_venda,
        name="toggle_equipamento_venda",
    ),
    path(
        "remover_equipamento_venda_empregado",
        views.remover_equipamento_venda_empregado,
        name="remover_equipamento_venda_empregado",
    ),
    path(
        "lista_equipamentos_empregados",
        views.lista_equipamentos_empregados,
        name="lista_equipamentos_empregados",
    ),
    path(
        "validar_campo_morada", views.validar_campo_morada, name="validar_campo_morada"
    ),
    path(
        "validar_campo_dados_pessoais",
        views.validar_campo_dados_pessoais,
        name="validar_campo_dados_pessoais",
    ),
    path("lojas", views.lojas, name="lojas"),
    path(
        "atualizar_quantidade_item",
        views.atualizar_quantidade_item,
        name="atualizar_quantidade_item",
    ),
    path("remover_conta", views.remover_conta, name="remover_conta"),
    path(
        "remover_item_carrinho",
        views.remover_item_carrinho,
        name="remover_item_carrinho",
    ),
    path(
        "total_itens_carrinho", views.total_itens_carrinho, name="total_itens_carrinho"
    ),
    path("listar_equipamentos", views.listar_equipamentos, name="listar_equipamentos"),
    path(
        "listar_ficha_equipamento",
        views.listar_ficha_equipamento,
        name="listar_ficha_equipamento",
    ),
    path("empregado", views.empregado, name="empregado"),
    path("painel", views.painel, name="painel"),
    path("propostas", views.propostas, name="propostas"),
    path(
        "ficha_equipamento_empregado",
        views.ficha_equipamento_empregado,
        name="ficha_equipamento_empregado",
    ),
    path(
        "equipamento_empregado",
        views.equipamento_empregado,
        name="equipamento_empregado",
    ),
    path("efetuar_compra", views.efetuar_compra, name="efetuar_compra"),
    path("favoritos", views.favoritos, name="favoritos"),
    path("equipamento_recente", views.equipamento_recente, name="equipamento_recente"),
    path("registar_favorito", views.registar_favorito, name="registar_favorito"),
    path("limpar_favoritos", views.limpar_favoritos, name="limpar_favoritos"),
    path("obter_notificacoes", views.obter_notificacoes, name="obter_notificacoes"),
    path("limpar_notificacoes", views.limpar_notificacoes, name="limpar_notificacoes"),
    path("total_notificacoes", views.total_notificacoes, name="total_notificacoes"),
    path(
        "limpar_notificacao/<int:notificacao_id>/",
        views.limpar_notificacao_individual,
        name="limpar_notificacao_individual",
    ),
    path(
        "pesquisar_equipamentos",
        views.pesquisar_equipamentos,
        name="pesquisar_equipamentos",
    ),
    path("reparacoes", views.reparacoes, name="reparacoes"),
    path("reparacao_empregado", views.reparacao_empregado, name="reparacao_empregado"),
    path("limpar_reparacoes", views.limpar_reparacoes, name="limpar_reparacoes"),
    path(
        "atualizar_reparacao/<int:reparacao_id>/",
        views.atualizar_reparacao,
        name="atualizar_reparacao",
    ),
    path(
        "aceitar_reparacao/<int:reparacao_id>/",
        views.aceitar_reparacao,
        name="aceitar_reparacao",
    ),
    path(
        "recusar_reparacao/<int:reparacao_id>/",
        views.recusar_reparacao,
        name="recusar_reparacao",
    ),
    path(
        "marcar_concluido/<int:reparacao_id>/",
        views.marcar_concluido,
        name="marcar_concluido",
    ),
    path(
        "resgatar_equipamento/<int:reparacao_id>/",
        views.resgatar_equipamento,
        name="resgatar_equipamento",
    ),
    path("propostas/aceitar/<int:id>", views.aceitar_proposta, name="aceitar_proposta"),
    path("propostas/recusar/<int:id>", views.recusar_proposta, name="recusar_proposta"),
    path("listar_organizacoes/", views.listar_organizacoes, name="listar_organizacoes"),
    path("criar_doacao/", views.criar_doacao, name="criar_doacao"),
    path("iniciar-checkout/", views.iniciar_checkout, name="iniciar_checkout"),
    path("confirmar-compra/", views.confirmar_compra, name="confirmar_compra"),
]
