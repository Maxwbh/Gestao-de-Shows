"""O que o menu do painel mostra para o perfil de quem está logado (HU-005)."""
from .permissoes import inicio_da_equipe, pode


def permissoes(request):
    usuario = getattr(request, "user", None)
    if not (usuario and usuario.is_authenticated):
        return {}
    return {"pode_configuracoes": pode(usuario, "configuracoes"), "pode_reembolsos": pode(usuario, "participantes"),
            "pode_eventos": pode(usuario, "eventos"),
            "pode_bilheteria": pode(usuario, "bilheteria"), "pode_financeiro": pode(usuario, "financeiro"),
            "pode_checkin": pode(usuario, "checkin"), "inicio_painel": inicio_da_equipe(usuario)}
