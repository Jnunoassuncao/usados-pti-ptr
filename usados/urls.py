"""URL configuration for usados project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/

Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from api import api, gestao_excecoes  # noqa: F401
from api.endpoints.admins import router as admin_router
from api.endpoints.auth import router as auth_router
from api.endpoints.carrinho import router as carrinho_router
from api.endpoints.clientes import router as cliente_router
from api.endpoints.doacao import router as doacao_router
from api.endpoints.doadores import router as doador_router
from api.endpoints.empregados import router as empregado_router
from api.endpoints.endereco import router as endereco_router
from api.endpoints.equipamento import router as equipamento_router
from api.endpoints.favorito import router as favorito_router
from api.endpoints.ficha_equipamento import router as ficha_equipamento_router
from api.endpoints.interesse import router as interesse_router
from api.endpoints.item_carrinho import router as item_carrinho_router
from api.endpoints.lojas import router as loja_router
from api.endpoints.necessidade import router as necessidade_router
from api.endpoints.notificacao import router as notificacao_router
from api.endpoints.organizacao import router as organizacao_router
from api.endpoints.organizadores import router as organizador_router
from api.endpoints.perfil import router as perfil_router
from api.endpoints.projeto import router as projeto_router
from api.endpoints.reparacao import router as reparacao_router
from api.endpoints.transacao import router as transacao_router
from api.endpoints.venda import router as venda_router

api.add_router("clientes/", cliente_router, tags=["Clientes"])
api.add_router("empregados/", empregado_router, tags=["Empregados"])
api.add_router("lojas/", loja_router, tags=["Lojas"])
api.add_router("doadores/", doador_router, tags=["Doadores"])
api.add_router("organizadores/", organizador_router, tags=["Organizadores"])
api.add_router("endereco/", endereco_router, tags=["Endereco"])
api.add_router(
    "ficha_equipamento/", ficha_equipamento_router, tags=["FichaEquipamento"]
)
api.add_router("equipamento/", equipamento_router, tags=["Equipamento"])
api.add_router("interesses/", interesse_router, tags=["Interesses"])
api.add_router("favoritos/", favorito_router, tags=["Favoritos"])
api.add_router("item_carrinho/", item_carrinho_router, tags=["ItemCarrinho"])
api.add_router("carrinho/", carrinho_router, tags=["Carrinho"])
api.add_router("transacao/", transacao_router, tags=["Transacao"])
api.add_router("notificacao/", notificacao_router, tags=["Notificacao"])
api.add_router("admins/", admin_router, tags=["Admins"])
api.add_router("reparacao/", reparacao_router, tags=["Reparacao"])
api.add_router("venda/", venda_router, tags=["Venda"])
api.add_router("organizacoes/", organizacao_router, tags=["Organizacoes"])
api.add_router("projeto/", projeto_router, tags=["Projeto"])
api.add_router("necessidade/", necessidade_router, tags=["Necessidade"])
api.add_router("doacao/", doacao_router, tags=["Doacao"])
api.add_router("auth/", auth_router, tags=["Auth"])
api.add_router("perfil/", perfil_router, tags=["Perfil"])


urlpatterns = [
    path("usados-admin/", admin.site.urls),
    path("admin/", include("admin_honeypot.urls", namespace="admin_honeypot")),
    path("api/", api.urls),
    path("", include("website.urls"), name="home"),
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
]

if settings.DEBUG:
    urlpatterns.append(path("__reload__/", include("django_browser_reload.urls")))
