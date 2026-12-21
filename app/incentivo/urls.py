from django.urls import path

from . import views, views_b

app_name = "incentivo"

urlpatterns = [
    path("regras/", views.regras, name="regras"),
    path("regras/nova/", views.regra, name="nova_regra"),
    path("regras/<int:pk>/", views.regra, name="regra"),
    path("eventos/<int:pk>/", views.evento, name="evento"),
    path("entidades/", views_b.entidades, name="entidades"),
    path("entidades/nova/", views_b.entidade, name="nova_entidade"),
    path("entidades/<int:pk>/", views_b.entidade, name="entidade"),
    path("eventos/<int:pk>/entidades/", views_b.lotes, name="lotes"),
    path("lotes/<int:pk>/", views_b.lote, name="lote"),
    path("eventos/<int:pk>/relatorio/", views_b.relatorio, name="relatorio"),
    path("medidas/<int:pk>/foto/", views_b.foto_medida, name="foto_medida"),
    path("eventos/<int:pk>/acoes/", views_b.acoes, name="acoes"),
    path("acoes/<int:pk>/", views_b.acao, name="acao"),
    path("acoes/<int:pk>/foto/", views_b.foto_acao, name="foto_acao"),
]
