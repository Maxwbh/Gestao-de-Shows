"""Suporte técnico: log de e-mails, com o motivo das falhas (HU-122)."""
from django.contrib import admin

from .models import EnvioEmail


@admin.register(EnvioEmail)
class EnvioEmailAdmin(admin.ModelAdmin):
    list_display = ("assunto", "destinatario_email", "situacao", "tentativas", "criado_em", "enviado_em")
    list_filter = ("situacao",)
    search_fields = ("destinatario_email", "pedido__numero")
    readonly_fields = [f.name for f in EnvioEmail._meta.fields]

    def has_add_permission(self, request):
        return False
