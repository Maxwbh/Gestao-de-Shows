"""Suporte (/suporte/): categoria do tipo de entrada, que define o ícone e o selo (padrão de ícones, 30/12/2026).

Só a categoria e o rótulo curto mudam aqui; preço, direito e documentos seguem como cadastrados.
"""
from django.contrib import admin

from .models import TipoEntrada


@admin.register(TipoEntrada)
class TipoEntradaAdmin(admin.ModelAdmin):
    list_display = ("nome", "categoria", "rotulo_curto", "eh_meia_entrada", "ativo")
    list_editable = ("categoria",)
    list_filter = ("categoria", "ativo")
    fields = ("nome", "categoria", "rotulo_curto", "regra_preco", "eh_meia_entrada", "ativo")
    readonly_fields = ("nome", "regra_preco", "eh_meia_entrada", "ativo")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
