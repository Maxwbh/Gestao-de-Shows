"""Perfis de acesso da equipe (HU-005).

Perfis fixos no MVP. Quem não é da equipe (comprador) não entra no painel.
O superusuário do suporte conta como Administrador.
"""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from .models import MembroEquipe, Perfil

# Abrangência (A1): o perfil decide. Sistema atua em todos os espetáculos; os operacionais, só nos vinculados.
SISTEMA = frozenset({Perfil.ADMINISTRADOR, Perfil.PRODUTOR, Perfil.FINANCEIRO})
OPERACIONAIS = frozenset({Perfil.PORTARIA, Perfil.BILHETERIA})

# Quem pode cada ação (tabela da HU-005). "ver" fica para as telas de consulta.
ACOES = {
    "configuracoes": {Perfil.ADMINISTRADOR},
    "cadastros": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR},
    "eventos": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR},
    "cupons_kits": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR},
    "participantes": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR, Perfil.FINANCEIRO},
    "exportar_dados": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR, Perfil.FINANCEIRO},
    "financeiro": {Perfil.ADMINISTRADOR, Perfil.FINANCEIRO},
    "checkin": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR, Perfil.PORTARIA},
    "auditoria": {Perfil.ADMINISTRADOR},
    # Venda presencial (HU-085): perfil próprio, além de Administrador e Produtor.
    "bilheteria": {Perfil.ADMINISTRADOR, Perfil.PRODUTOR, Perfil.BILHETERIA},
}


def perfil_de(usuario):
    """Perfil ativo do usuário na equipe, ou None (comprador, suspenso, anônimo)."""
    if not usuario.is_authenticated or not usuario.is_active:
        return None
    if usuario.is_superuser:
        return Perfil.ADMINISTRADOR
    membro = MembroEquipe.objects.filter(usuario=usuario, situacao=MembroEquipe.Situacao.ATIVO).first()
    return Perfil(membro.perfil) if membro else None


# Primeira tela de cada perfil depois do login.
INICIO = {Perfil.ADMINISTRADOR: "eventos:lista", Perfil.PRODUTOR: "eventos:lista", Perfil.FINANCEIRO: "financeiro:recebimentos",
          Perfil.PORTARIA: "portaria:lista", Perfil.BILHETERIA: "bilheteria:lista"}


def inicio_da_equipe(usuario):
    """Nome da rota da tela inicial do perfil, ou None para quem não é da equipe."""
    perfil = perfil_de(usuario)
    return INICIO.get(perfil) if perfil else None


def pode(usuario, acao):
    return perfil_de(usuario) in ACOES[acao]


def eventos_visiveis(usuario, queryset):
    """Espetáculos em que a pessoa atua (A1).

    Administrador, Produtor e Financeiro: todos, dentro das funções de cada perfil (a
    escolha de um evento num relatório é só filtro). Portaria e Bilheteria: só os
    vinculados; sem vínculo, nenhum. Quem não está ativo na equipe: nenhum."""
    if usuario.is_superuser:
        return queryset
    perfil = perfil_de(usuario)
    if perfil in SISTEMA:
        return queryset
    if perfil in OPERACIONAIS:
        ids = MembroEquipe.objects.filter(usuario=usuario).values("eventos_permitidos")
        return queryset.filter(pk__in=ids)
    return queryset.none()


def exige(acao):
    """Decorator de view: sem login vai para o login; sem o perfil, 403.

    A mudança de perfil vale no próximo clique, porque o perfil é lido a cada pedido.
    """

    def decorar(view):
        @wraps(view)
        def envolver(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not pode(request.user, acao):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return envolver

    return decorar
