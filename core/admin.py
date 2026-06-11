from django.contrib import admin

from core.models.admin_model import AdminModel
from core.models.cliente_model import ClienteModel
from core.models.doador_model import DoadorModel
from core.models.empregado_model import EmpregadoModel
from core.models.endereco_model import EnderecoModel
from core.models.favorito_model import FavoritoModel
from core.models.interesse_model import InteresseModel
from core.models.item_carrinho_model import ItemCarrinhoModel
from core.models.loja_model import LojaModel
from core.models.necessidade_model import NecessidadeProjetoModel
from core.models.notificacao_model import NotificacaoModel
from core.models.organizador_model import OrganizadorModel
from core.models.reparacao_model import ReparacaoModel
from core.models.transacao_model import TransacaoModel
from core.models.venda_model import VendaModel


@admin.register(ClienteModel)
class ClienteAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Cliente.

    Attributes:
        list_display: Campos exibidos na listagem de clientes.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "auth0_id",
        "email",
        "nif",
        "nome_completo",
        "nickname",
        "contacto",
        "endereco_envio",
        "endereco_faturacao",
    )
    search_fields = ("nome_completo", "nickname", "email", "contacto")
    list_filter = ("id",)


@admin.register(EmpregadoModel)
class EmpregadoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Empregado.

    Attributes:
        list_display: Campos exibidos na listagem de empregados.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "auth0_id",
        "email",
        "cartao_cidadao",
        "nif",
        "nome_completo",
        "genero",
        "contacto",
        "data_nascimento",
        "endereco",
    )
    search_fields = ("nome_completo", "email", "cartao_cidadao", "nif", "contacto")
    list_filter = ("id",)


@admin.register(EnderecoModel)
class EnderecoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Endereço.

    Attributes:
        list_display: Campos exibidos na listagem de endereços.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "rua",
        "numero",
        "codigo_postal",
        "cidade",
        "distrito",
    )
    search_fields = ("rua", "codigo_postal", "cidade")
    list_filter = ("id",)


@admin.register(DoadorModel)
class DoadorAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Doador.

    Attributes:
        list_display: Campos exibidos na listagem de doadores.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "auth0_id",
        "email",
        "nome_completo",
        "nickname",
        "contacto",
        "endereco",
    )
    search_fields = ("nome_completo", "email", "contacto")
    list_filter = ("id",)


@admin.register(OrganizadorModel)
class OrganizadorAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Organizador.

    Attributes:
        list_display: Campos exibidos na listagem de organizadores.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "auth0_id",
        "email",
        "nome",
        "contacto",
        "sede",
    )
    search_fields = ("nome", "email", "contacto")
    list_filter = ("id",)


@admin.register(LojaModel)
class LojaAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Loja.

    Attributes:
        list_display: Campos exibidos na listagem de lojas.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "nipc",
        "nome",
        "contacto",
        "email",
        "endereco",
        "latitude",
        "longitude",
    )
    search_fields = ("nome", "email", "contacto")
    list_filter = ("id",)


@admin.register(TransacaoModel)
class TransacaoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Transação.

    Attributes:
        list_display: Campos exibidos na listagem de transações.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "utilizador",
        "data",
        "preco_total",
        "listar_equipamentos",
    )
    search_fields = ("utilizador__username", "data")
    list_filter = ("data",)
    filter_horizontal = ("equipamentos",)

    @admin.display(description="Equipamentos")
    def listar_equipamentos(self, obj: TransacaoModel) -> str:
        """Lista os equipamentos associados à transação.

        Args:
            obj (TransacaoModel): Instância da transação.

        Returns:
            str: Lista de equipamentos associados à transação.
        """
        return ", ".join([str(equipamento) for equipamento in obj.equipamentos.all()])


@admin.register(ItemCarrinhoModel)
class ItemCarrinhoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo ItemCarrinho.

    Attributes:
        list_display: Campos exibidos na listagem de itens do carrinho.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "carrinho",
        "equipamento",
        "quantidade",
    )


@admin.register(InteresseModel)
class InteresseAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Interesse."""

    list_display = (
        "cliente",
        "marca",
        "modelo",
        "preco_min",
        "preco_max",
        "ano_min",
        "ano_max",
        "data_criacao",
    )

    search_fields = ("marca", "modelo", "cliente__nome_completo")
    list_filter = ("marca", "ano_min", "ano_max")


@admin.register(AdminModel)
class AdminAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Admin.

    Attributes:
        list_display: Campos exibidos na listagem de administradores.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "auth0_id",
    )
    search_fields = ("auth0_id",)
    list_filter = ("id",)


@admin.register(NotificacaoModel)
class NotificacaoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Notificação.

    Attributes:
        list_display: Campos exibidos na listagem de notificações.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "tipo_destinatario",
        "destinatario",
        "titulo",
        "mensagem",
        "lida",
        "data_criada",
        "tipo",
    )
    search_fields = ("titulo", "mensagem", "destinatario__email")
    list_filter = ("tipo_destinatario", "lida", "tipo")


@admin.register(FavoritoModel)
class FavoritoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Favorito.

    Attributes:
        list_display: Campos exibidos na listagem de favoritos.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "cliente",
        "equipamento",
    )
    search_fields = (
        "cliente__nome_completo",
        "equipamento__marca",
        "equipamento__modelo",
    )
    list_filter = (
        "cliente",
        "equipamento__ficha_equipamento__marca",
        "equipamento__ficha_equipamento__modelo",
    )


@admin.register(VendaModel)
class VendaAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Venda.

    Attributes:
        list_display: Campos exibidos na listagem de vendas.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "marca",
        "modelo",
        "tipo",
        "ano_lancamento",
        "estado_conservacao",
        "preco_pretendido",
        "imagem_upload",
        "origem_manual",
        "data_submissao",
        "estado_venda",
        "submetido_por",
        "avaliado_por",
        "data_avaliacao",
    )
    search_fields = (
        "marca",
        "modelo",
        "tipo",
        "submetido_por__nome_completo",
        "avaliado_por__nome_completo",
    )
    list_filter = (
        "estado_conservacao",
        "estado_venda",
        "submetido_por",
        "avaliado_por",
    )
    date_hierarchy = "data_submissao"


@admin.register(NecessidadeProjetoModel)
class NecessidadeProjetoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo NecessidadeProjeto.

    Attributes:
        list_display: Campos exibidos na listagem de necessidades de projeto.
        search_fields: Campos disponíveis para busca.
        list_filter: Filtros disponíveis na listagem.
    """

    list_display = (
        "id",
        "projeto",
        "ficha_equipamento",
        "tipo_texto",
        "quantidade",
    )
    search_fields = ("projeto__nome", "ficha_equipamento__tipo", "tipo_texto")
    list_filter = ("projeto",)


@admin.register(ReparacaoModel)
class ReparacaoAdmin(admin.ModelAdmin):
    """Configuração do Admin para o modelo Reparacao.

    Attributes:
        list_display: Campos exibidos na listagem de reparações.
    """

    list_display = (
        "id",
        "tipo",
        "data_criacao",
        "empregado",
        "loja",
        "estado",
    )
    search_fields = (
        "tipo",
        "empregado__nome_completo",
        "loja__nome",
    )
    list_filter = ("estado",)
