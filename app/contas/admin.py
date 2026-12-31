from django.contrib import admin

from .models import MembroEquipe, Usuario


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ["email", "nome", "is_staff", "is_active"]
    search_fields = ["email", "nome"]
    exclude = ["password"]


admin.site.register(MembroEquipe)
