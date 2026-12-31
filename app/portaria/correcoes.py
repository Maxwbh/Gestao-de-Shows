"""Desfazer check-in (HU-077) e relatório de check-in (HU-103).

Desfazer: só Administrador ou Produtor (aba Portaria do painel), a partir da busca
ou de uma ocorrência "Já utilizado". A tela mostra a entrada original e exige o
motivo. A entrada vai para ``EntradaDesfeita`` (nada se apaga do histórico), o
ingresso volta a disponível e a auditoria registra quem, quando e por quê. A
presença (HU-075) e o borderô contam ``Entrada``, então se atualizam sozinhos; a
próxima leitura valida o ingresso de novo (sessão, situação, cancelamento).

Relatório: por sessão, válidos, presentes, ausentes, comparecimento, horário de
pico (faixa de 15 minutos com mais entradas, no fuso do evento), entradas por
faixa, por origem, recusas por motivo e entradas desfeitas. O modo de teste
não grava entradas nem ocorrências, então não aparece.
"""
from collections import Counter
from datetime import timedelta
from zoneinfo import ZoneInfo

from django.db import transaction
from django.db.models import Count, Q

from pedidos.models import Ingresso

from .models import Entrada, EntradaDesfeita, Ocorrencia, Origem

MOTIVO_MINIMO = 5
FAIXA_MINUTOS = 15


class DesfazerRecusado(Exception):
    """Motivo em texto para a tela."""


def _do_evento(evento):
    return Q(sessao__evento_local__evento=evento)


def buscar_entradas(evento, termo, limite=20):
    """Entradas do evento por código do ingresso, nome do participante ou nº do pedido."""
    termo = (termo or "").strip().lstrip("#")
    if len(termo) < 2:
        return []
    filtro = Q(ingresso__participante_nome__unaccent__icontains=termo) | Q(
        ingresso__codigo_curto__iexact=termo.upper().replace("-", "").replace(" ", ""))
    if termo.isdecimal() and len(termo) < 11:
        filtro |= Q(ingresso__item__pedido__numero=int(termo))
    return list(Entrada.objects.filter(_do_evento(evento), filtro)
                .select_related("ingresso__item__pedido", "sessao", "leitor", "operador")
                .order_by("-registrada_em")[:limite])


def entrada_do_evento(evento, entrada_id):
    return (Entrada.objects.filter(_do_evento(evento), pk=entrada_id)
            .select_related("ingresso__item__pedido", "ingresso__item__tipo_entrada", "sessao__evento_local__local",
                            "leitor", "operador").first())


def entrada_da_ocorrencia(ocorrencia):
    """Ocorrência "Já utilizado" cujo ingresso ainda tem entrada: o atalho para desfazê-la."""
    if ocorrencia.motivo != Ocorrencia.Motivo.JA_UTILIZADO or not ocorrencia.ingresso_id:
        return None
    return Entrada.objects.filter(ingresso_id=ocorrencia.ingresso_id).values_list("pk", flat=True).first()


def desfazer(evento, entrada_id, motivo, usuario, agora):
    """Desfaz a entrada. Levanta DesfazerRecusado."""
    from eventos import publicacao

    motivo = (motivo or "").strip()
    if len(motivo) < MOTIVO_MINIMO:
        raise DesfazerRecusado("Informe o motivo (pelo menos 5 letras).")
    with transaction.atomic():
        entrada = Entrada.objects.select_for_update().filter(_do_evento(evento), pk=entrada_id).first()
        if entrada is None:
            raise DesfazerRecusado("Esta entrada já foi desfeita ou não é deste evento.")
        desfeita = EntradaDesfeita.objects.create(
            ingresso_id=entrada.ingresso_id, sessao_id=entrada.sessao_id, leitor_id=entrada.leitor_id,
            operador_id=entrada.operador_id, origem=entrada.origem, documento_conferido=entrada.documento_conferido,
            registrada_em=entrada.registrada_em, chave_leitura=entrada.chave_leitura, desfeita_em=agora,
            desfeita_por=usuario, motivo=motivo[:1000])
        entrada.delete()
        # Cancelado no meio-tempo continua cancelado; só o "usado" volta a disponível.
        Ingresso.objects.filter(pk=desfeita.ingresso_id, situacao=Ingresso.Situacao.USADO).update(
            situacao=Ingresso.Situacao.DISPONIVEL, atualizado_em=agora)
        ingresso = Ingresso.objects.get(pk=desfeita.ingresso_id)
        publicacao.auditar(usuario, "portaria.desfazer_entrada", evento, antes={
            "ingresso": ingresso.codigo_curto, "sessao": desfeita.sessao_id, "registrada_em": desfeita.registrada_em.isoformat(),
            "leitor": desfeita.leitor_id, "operador": desfeita.operador_id, "origem": desfeita.origem,
        }, depois={"motivo": desfeita.motivo, "ingresso": ingresso.situacao})
    return desfeita


def desfeitas(sessoes, limite=20):
    return list(EntradaDesfeita.objects.filter(sessao__in=sessoes)
                .select_related("ingresso", "sessao", "leitor", "operador", "desfeita_por").order_by("-desfeita_em")[:limite])


# --- Relatório de check-in (HU-103) ---

def _faixa(momento, fuso):
    local = momento.astimezone(fuso)
    return local.replace(minute=local.minute - local.minute % FAIXA_MINUTOS, second=0, microsecond=0)


def relatorio(evento, sessoes):
    fuso = ZoneInfo(evento.fuso_horario)
    validos = dict(Ingresso.objects.filter(sessao__in=sessoes, situacao__in=[Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO])
                   .values_list("sessao").annotate(n=Count("pk")).values_list("sessao", "n"))
    linhas = []
    for s in sessoes:
        entradas = list(Entrada.objects.filter(sessao=s).values_list("registrada_em", "origem"))
        faixas = Counter(_faixa(m, fuso) for m, _ in entradas)
        origens = Counter(o for _, o in entradas)
        recusas = [(Ocorrencia.Motivo(m).label, n) for m, n in Ocorrencia.objects.filter(sessao=s).exclude(
            motivo=Ocorrencia.Motivo.FALHA_CONEXAO).values_list("motivo").annotate(n=Count("pk")).order_by("-n", "motivo")]
        falhas = Ocorrencia.objects.filter(sessao=s, motivo=Ocorrencia.Motivo.FALHA_CONEXAO).count()
        v, p = validos.get(s.pk, 0), len(entradas)
        pico = max(faixas.items(), key=lambda kv: (kv[1], -kv[0].timestamp()), default=None)
        maior = max(faixas.values(), default=0)
        linhas.append({
            "sessao": s, "validos": v, "presentes": p, "ausentes": max(v - p, 0),
            "comparecimento": round(p * 100 / v) if v else 0,
            "pico": {"inicio": pico[0], "fim": pico[0] + timedelta(minutes=FAIXA_MINUTOS), "entradas": pico[1]} if pico else None,
            "faixas": [{"inicio": f, "fim": f + timedelta(minutes=FAIXA_MINUTOS), "entradas": n,
                        "largura": round(n * 100 / maior) if maior else 0} for f, n in sorted(faixas.items())],
            "qr": origens.get(Origem.QR, 0), "manual": origens.get(Origem.BUSCA_MANUAL, 0),
            "recusas": recusas, "total_recusas": sum(n for _, n in recusas), "falhas": falhas,
            "desfeitas": EntradaDesfeita.objects.filter(sessao=s).count(),
        })
    return linhas


def csv_linhas(linhas, fuso):
    zona = ZoneInfo(fuso)
    yield ["Sessão", "Local", "Válidos", "Presentes", "Ausentes", "Comparecimento (%)", "Pico", "Entradas no pico",
           "Por QR", "Busca manual", "Recusas", "Falhas de conexão", "Entradas desfeitas"]
    for li in linhas:
        pico = li["pico"]
        yield [li["sessao"].inicio.astimezone(zona).strftime("%d/%m/%Y %H:%M"), li["sessao"].evento_local.local.nome,
               li["validos"], li["presentes"], li["ausentes"], li["comparecimento"],
               f"{pico['inicio']:%H:%M}–{pico['fim']:%H:%M}" if pico else "", pico["entradas"] if pico else 0,
               li["qr"], li["manual"], li["total_recusas"], li["falhas"], li["desfeitas"]]
