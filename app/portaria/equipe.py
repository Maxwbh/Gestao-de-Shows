"""Equipe da portaria por evento e presença por sessão — E06 (HU-176, HU-075).

O acesso de cada operador ao evento termina 24 h depois do fim da última sessão
(término, ou o início quando não há término). A validade acompanha as sessões:
é recalculada sempre que a aba é aberta. Revogar vale na próxima requisição do
operador (a tela de check-in confere o acesso a cada leitura).
"""
from datetime import timedelta

from django.db import transaction
from django.db.models import Count

from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from pedidos.models import Ingresso

from .models import AcessoPortaria, Entrada, Ocorrencia

HORAS_APOS_O_FIM = 24


class AcessoRecusado(Exception):
    pass


def fim_do_acesso(sessoes):
    fins = [s.termino or s.inicio for s in sessoes]
    return max(fins) + timedelta(hours=HORAS_APOS_O_FIM) if fins else None


def completar_pelas_permissoes(usuario, agora, evento=None):
    """Portaria liberada em Usuários antes de o evento ter sessão futura (A1): o acesso à equipe da
    portaria entra quando a sessão existir, sem o Administrador salvar de novo. Uma revogação
    anterior à permissão vigente não vale mais: revogar pela aba Portaria já tira a permissão."""
    from eventos import publicacao

    permissoes = AcessoEspetaculo.objects.filter(membro__usuario=usuario, membro__situacao=MembroEquipe.Situacao.ATIVO,
                                                 perfil=Perfil.PORTARIA).select_related("evento")
    if evento is not None:
        permissoes = permissoes.filter(evento=evento)
    for permissao in permissoes:
        fim = fim_do_acesso(publicacao._sessoes(permissao.evento))
        if fim is None or fim <= agora:
            continue
        atual = AcessoPortaria.objects.filter(evento=permissao.evento, usuario=usuario).first()
        if atual is None:
            AcessoPortaria.objects.create(evento=permissao.evento, usuario=usuario, valido_ate=fim)
        elif atual.revogado_em and atual.revogado_em < permissao.criado_em:
            atual.valido_ate, atual.revogado_em, atual.revogado_por = fim, None, None
            atual.save()


def situacao(acesso, agora):
    if acesso.revogado_em:
        return "revogado"
    return "expirado" if acesso.valido_ate <= agora else "ativo"


def acessos(evento, sessoes, agora):
    """Operadores do evento, ativos primeiro, com a validade atualizada às sessões de agora."""
    fim = fim_do_acesso(sessoes)
    if fim:
        AcessoPortaria.objects.filter(evento=evento, revogado_em__isnull=True).exclude(valido_ate=fim).update(valido_ate=fim)
    lista = list(AcessoPortaria.objects.filter(evento=evento).select_related("usuario", "revogado_por"))
    linhas = [{"acesso": a, "situacao": situacao(a, agora)} for a in lista]
    ordem = {"ativo": 0, "expirado": 1, "revogado": 2}
    return sorted(linhas, key=lambda li: (ordem[li["situacao"]], li["acesso"].usuario.nome.lower()))


def disponiveis(evento):
    """Membros ativos com perfil Portaria que ainda não têm acesso ativo a este evento."""
    ja = AcessoPortaria.objects.filter(evento=evento, revogado_em__isnull=True).values("usuario")
    ids = MembroEquipe.objects.filter(perfis__contains=[Perfil.PORTARIA], situacao=MembroEquipe.Situacao.ATIVO).values("usuario")
    return Usuario.objects.filter(pk__in=ids, is_active=True).exclude(pk__in=ja).order_by("nome")


@transaction.atomic
def adicionar(evento, sessoes, usuario_id, portao, por, agora):
    from eventos import publicacao

    fim = fim_do_acesso(sessoes)
    if fim is None:
        raise AcessoRecusado("Defina a data e o local do evento antes de montar a equipe da portaria.")
    if fim <= agora:
        raise AcessoRecusado("O acesso da portaria a este evento já terminou (24 h depois da última sessão).")
    usuario = disponiveis(evento).filter(pk=usuario_id).first()
    if usuario is None:
        raise AcessoRecusado("Escolha uma pessoa da equipe com perfil Portaria.")
    acesso, _ = AcessoPortaria.objects.select_for_update().get_or_create(
        evento=evento, usuario=usuario, defaults={"valido_ate": fim, "portao": portao})
    acesso.valido_ate, acesso.portao, acesso.revogado_em, acesso.revogado_por = fim, portao, None, None
    acesso.save()
    # O vínculo da pessoa com o espetáculo (A1) acompanha a equipe da portaria do evento.
    AcessoEspetaculo.objects.get_or_create(membro=MembroEquipe.objects.get(usuario=usuario), evento=evento,
                                           perfil=Perfil.PORTARIA, defaults={"concedido_por": por})
    publicacao.auditar(por, "portaria.adicionar", evento, {"usuario": usuario.email, "valido_ate": fim.isoformat()})
    return acesso


@transaction.atomic
def revogar(evento, acesso_id, por, agora):
    from eventos import publicacao

    acesso = AcessoPortaria.objects.select_for_update().select_related("usuario").filter(
        evento=evento, pk=acesso_id, revogado_em__isnull=True).first()
    if acesso is None:
        raise AcessoRecusado("Este acesso já foi revogado.")
    acesso.revogado_em, acesso.revogado_por = agora, por
    acesso.save(update_fields=["revogado_em", "revogado_por", "atualizado_em"])
    AcessoEspetaculo.objects.filter(membro__usuario=acesso.usuario, evento=evento, perfil=Perfil.PORTARIA).delete()
    publicacao.auditar(por, "portaria.revogar", evento, {"usuario": acesso.usuario.email})
    return acesso


def presenca(sessoes):
    """Por sessão: válidos (emitidos e aptos), presentes, ainda não entraram e recusas (HU-075)."""
    validos = dict(Ingresso.objects.filter(sessao__in=sessoes, situacao__in=[Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO])
                   .values_list("sessao").annotate(n=Count("pk")).values_list("sessao", "n"))
    presentes = dict(Entrada.objects.filter(sessao__in=sessoes).values_list("sessao").annotate(n=Count("pk"))
                     .values_list("sessao", "n"))
    recusas = dict(Ocorrencia.objects.filter(sessao__in=sessoes).exclude(motivo=Ocorrencia.Motivo.FALHA_CONEXAO)
                   .values_list("sessao").annotate(n=Count("pk")).values_list("sessao", "n"))
    linhas = []
    for s in sessoes:
        v, p = validos.get(s.pk, 0), presentes.get(s.pk, 0)
        linhas.append({"sessao": s, "validos": v, "presentes": p, "faltam": max(v - p, 0), "recusas": recusas.get(s.pk, 0),
                       "percentual": round(p * 100 / v) if v else 0})
    return linhas


def ocorrencias(sessoes, limite=20):
    return list(Ocorrencia.objects.filter(sessao__in=sessoes).select_related("ingresso", "leitor", "operador", "sessao")
                .order_by("-ocorrida_em")[:limite])
