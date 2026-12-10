from django.urls import path

from . import views

app_name = "pedidos"

urlpatterns = [
    path("carrinho/", views.carrinho, name="carrinho"),
    path("e/<slug:slug>/adicionar/", views.adicionar, name="adicionar"),
    path("pedido/<int:numero>/participantes/", views.participantes, name="participantes"),
    path("pedido/<int:numero>/pagamento/", views.pagamento, name="pagamento"),
    path("pedido/<int:numero>/situacao/", views.situacao, name="situacao"),
    path("pedido/<int:numero>/", views.pedido, name="pedido"),
    path("meus-ingressos/", views.meus_ingressos, name="meus_ingressos"),
    path("ingresso/<str:codigo>/", views.ingresso, name="ingresso"),
    path("ingresso/<str:codigo>/pdf/", views.ingresso_pdf, name="ingresso_pdf"),
]
