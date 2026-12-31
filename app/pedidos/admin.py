"""Suporte técnico (/suporte/): emissões com falha e reprocessamento (HU-122)."""
from django.contrib import admin, messages

from . import emissao
from .models import Ingresso


@admin.register(Ingresso)
class IngressoAdmin(admin.ModelAdmin):
    list_display = ("codigo_curto", "participante_nome", "sessao", "situacao", "tentativas_emissao", "emitido_em")
    list_filter = ("situacao",)
    search_fields = ("codigo_curto", "participante_email", "item__pedido__numero")
    readonly_fields = [f.name for f in Ingresso._meta.fields]
    actions = ["reprocessar"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Reprocessar emissão e e-mail")
    def reprocessar(self, request, queryset):
        emitidos = sum(1 for pk in queryset.values_list("pk", flat=True) if emissao.emitir(pk) and emissao.enviar(pk))
        messages.info(request, f"{emitidos} ingresso(s) emitido(s) e enviado(s) de novo quando preciso.")
