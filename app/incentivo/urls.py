from django.urls import path

from . import views

app_name = "incentivo"

urlpatterns = [
    path("regras/", views.regras, name="regras"),
    path("regras/nova/", views.regra, name="nova_regra"),
    path("regras/<int:pk>/", views.regra, name="regra"),
    path("eventos/<int:pk>/", views.evento, name="evento"),
]
