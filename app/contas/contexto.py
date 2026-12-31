"""O que o menu do painel mostra para o perfil de quem está logado (HU-005)."""
from django.utils.functional import SimpleLazyObject

from .permissoes import INICIO, SISTEMA, inicio_da_equipe, ordenar, perfis_de, pode


def _areas(usuario):
    """Áreas que a pessoa pode abrir, para trocar sem novo login (UX-003): (chave, nome, rota)."""
    perfis = ordenar(perfis_de(usuario))
    areas = []
    sistema = [p for p in perfis if p in SISTEMA]
    if sistema:
        areas.append(("painel", "Painel da produtora", INICIO[sistema[0]]))
    if pode(usuario, "checkin"):
        areas.append(("portaria", "Portaria", "portaria:lista"))
    if pode(usuario, "bilheteria"):
        areas.append(("bilheteria", "Bilheteria", "bilheteria:lista"))
    return areas


def _funcoes(usuario):
    """Minhas funções (UX-019): perfis somados e o alcance de cada um, como na lista de Usuários."""
    from . import equipe
    from .models import MembroEquipe

    membro = MembroEquipe.objects.filter(usuario=usuario, situacao=MembroEquipe.Situacao.ATIVO).first()
    if membro is None:
        return "Administrador (todos os espetáculos)" if usuario.is_superuser else ""
    return equipe.resumo("", membro.perfis, equipe.acessos_validos(membro))


def permissoes(request):
    usuario = getattr(request, "user", None)
    if not (usuario and usuario.is_authenticated):
        return {}
    return {"pode_configuracoes": pode(usuario, "configuracoes"), "pode_reembolsos": pode(usuario, "participantes"),
            "pode_eventos": pode(usuario, "eventos"),
            "pode_bilheteria": pode(usuario, "bilheteria"), "pode_financeiro": pode(usuario, "financeiro"),
            "pode_checkin": pode(usuario, "checkin"), "inicio_painel": inicio_da_equipe(usuario),
            "areas_equipe": SimpleLazyObject(lambda: _areas(usuario)),
            "minhas_funcoes": SimpleLazyObject(lambda: _funcoes(usuario))}
