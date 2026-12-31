from django.urls import path

from kits import views_compra as kits

from . import views

app_name = "pedidos"

urlpatterns = [
    path("carrinho/", views.carrinho, name="carrinho"),
    path("e/<slug:slug>/adicionar/", views.adicionar, name="adicionar"),
    path("pedido/<int:numero>/participantes/", views.participantes, name="participantes"),
    path("pedido/<int:numero>/pagamento/", views.pagamento, name="pagamento"),
    path("pedido/<int:numero>/situacao/", views.situacao, name="situacao"),
    path("pedido/<int:numero>/reserva/", views.reserva, name="reserva"),
    path("pedido/<int:numero>/", views.pedido, name="pedido"),
    path("pedido/<int:numero>/corrigir/<int:ingresso>/", views.corrigir, name="corrigir"),
    path("pedido/<int:numero>/cancelar/", views.cancelar, name="cancelar"),
    path("e/<slug:slug>/kit/<int:kit>/comprar/", kits.comprar, name="kit_comprar"),
    path("pedido-kit/<int:numero>/", kits.pedido, name="kit_pedido"),
    path("pedido-kit/<int:numero>/situacao/", kits.situacao, name="kit_situacao"),
    path("meus-kits/", kits.meus_kits, name="meus_kits"),
    path("meus-kits/parcela/<int:pk>/", kits.parcela, name="kit_parcela"),
    path("meus-ingressos/", views.meus_ingressos, name="meus_ingressos"),
    path("ingresso/<str:codigo>/", views.ingresso, name="ingresso"),
    path("ingresso/<str:codigo>/pdf/", views.ingresso_pdf, name="ingresso_pdf"),
    path("ingresso/<str:codigo>/carteira.pkpass", views.ingresso_carteira, name="ingresso_carteira"),
    path("sessao/<int:pk>/agenda.ics", views.agenda_sessao, name="agenda_sessao"),
]
