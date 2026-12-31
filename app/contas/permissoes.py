"""Perfis de acesso da equipe (HU-005).

Perfis fixos no MVP. Quem não é da equipe (comprador) não entra no painel.
O superusuário do suporte conta como Administrador.
"""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from .models import AcessoEspetaculo, MembroEquipe, Perfil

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


# Ordem de exibição e de prioridade (tela inicial): do mais amplo ao operacional.
ORDEM = (Perfil.ADMINISTRADOR, Perfil.PRODUTOR, Perfil.FINANCEIRO, Perfil.PORTARIA, Perfil.BILHETERIA)


def ordenar(perfis):
    escolhidos = {Perfil(p) for p in perfis}  # Perfil e str têm hash diferente: normaliza antes
    return [p for p in ORDEM if p in escolhidos]


def perfis_de(usuario):
    """Perfis ativos do usuário na equipe (cumulativos). Vazio: comprador, suspenso ou anônimo."""
    if not usuario.is_authenticated or not usuario.is_active:
        return frozenset()
    if usuario.is_superuser:
        return frozenset({Perfil.ADMINISTRADOR})
    membro = MembroEquipe.objects.filter(usuario=usuario, situacao=MembroEquipe.Situacao.ATIVO).only("perfis").first()
    return frozenset(Perfil(p) for p in membro.perfis) if membro else frozenset()


def perfil_de(usuario):
    """Perfil principal (o mais amplo), ou None. Só para o que depende de um perfil, como a tela inicial."""
    perfis = ordenar(perfis_de(usuario))
    return perfis[0] if perfis else None


# Primeira tela de cada perfil depois do login: a do perfil mais amplo.
INICIO = {Perfil.ADMINISTRADOR: "eventos:lista", Perfil.PRODUTOR: "eventos:lista", Perfil.FINANCEIRO: "financeiro:recebimentos",
          Perfil.PORTARIA: "portaria:lista", Perfil.BILHETERIA: "bilheteria:lista"}


def inicio_da_equipe(usuario):
    """Nome da rota da tela inicial, ou None para quem não é da equipe."""
    perfil = perfil_de(usuario)
    return INICIO.get(perfil) if perfil else None


def pode(usuario, acao):
    """As permissões somam: basta um dos perfis ter a ação."""
    return bool(perfis_de(usuario) & ACOES[acao])


def eventos_visiveis(usuario, queryset, acao=None):
    """Espetáculos em que a pessoa atua (A1), somando os perfis.

    Um perfil de sistema (Administrador, Produtor, Financeiro) vê todos, dentro das suas
    funções. Portaria e Bilheteria somam os espetáculos liberados para cada uma. Com
    ``acao``, contam só os perfis que têm a ação: quem é Financeiro e Portaria em dois
    espetáculos faz check-in só nesses dois."""
    perfis = perfis_de(usuario)
    if acao:
        perfis &= ACOES[acao]
    if perfis & SISTEMA:
        return queryset
    operacionais = perfis & OPERACIONAIS
    if operacionais:
        ids = AcessoEspetaculo.objects.filter(membro__usuario=usuario, perfil__in=operacionais).values("evento_id")
        return queryset.filter(pk__in=ids)
    return queryset.none()


def atua_no_sistema(usuario, acao):
    """True quando um perfil de sistema dá a ação (sem depender de espetáculo liberado)."""
    return bool(perfis_de(usuario) & ACOES[acao] & SISTEMA)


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
