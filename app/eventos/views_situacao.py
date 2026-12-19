"""Situação do evento no painel: status e histórico (HU-011), adiar (HU-017) e cancelar (HU-018).

Sem JavaScript: adiar tem duas etapas (preencher → revisar quem será avisado → confirmar)
e cancelar pede o nome do evento digitado.
"""
from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from contas.permissoes import exige

from . import situacao as st
from .models import Evento
from .views import _evento, _topo_painel

St = Evento.Status


def _volta(evento):
    return redirect("eventos:situacao", evento.pk)


@exige("eventos")
def situacao(request, pk):
    """Status, mudanças permitidas, histórico, adiamentos e o acompanhamento dos reembolsos do cancelamento."""
    from financeiro import reembolsos as rb
    from financeiro.models import Reembolso

    evento = _evento(request, pk)
    agora = timezone.now()
    confirmar = None
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao.startswith("mudar-"):
            para = acao.removeprefix("mudar-")
            if para not in St.values:
                return _volta(evento)
            if para == St.REALIZADO and request.POST.get("confirmar") != "1":
                confirmar = para
            else:
                try:
                    st.mudar(evento, para, request.user, agora)
                    messages.success(request, f"Status mudou para {St(para).label}.")
                except st.MudancaRecusada as erro:
                    messages.error(request, str(erro))
                return _volta(evento)
        elif acao == "reprocessar":
            falhas = Reembolso.objects.filter(pk__in=[r.pk for r in rb.fila("todos", Reembolso.Origem.CANCELAMENTO_EVENTO,
                                                                                evento=evento)], situacao=rb.S.FALHOU)
            feitos = 0
            for r in falhas.select_related("pedido"):
                if rb.meio(r.pedido) == "pix":
                    rb.tentar_de_novo(r, request.user, agora)
                    feitos += 1
            messages.success(request, f"{feitos} devolução{'ões' if feitos != 1 else ''} Pix enviada{'s' if feitos != 1 else ''} de novo."
                             if feitos else "Nenhuma devolução Pix com falha para reprocessar.")
            return _volta(evento)
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    adiaveis = st.sessoes_adiaveis(evento, agora) if evento.status in (St.PUBLICADO, St.VENDAS_ENCERRADAS) else []
    cancelado = evento.status == St.CANCELADO
    return render(request, "eventos/situacao.html", {
        **topo,
        "acoes": st.acoes(evento, agora),
        "confirmar": confirmar,
        "historico": evento.historico_status.select_related("usuario").order_by("-em", "-pk"),
        "adiamentos": evento.adiamentos.select_related("feito_por").prefetch_related("sessoes__sessao__evento_local__local")
        .order_by("-criado_em"),
        "pode_adiar": bool(adiaveis),
        "pode_cancelar": St.CANCELADO in st.TRANSICOES[St(evento.status)],
        "acompanhamento": st.acompanhamento(evento) if cancelado else None,
        "link_reembolsos": f"{reverse('financeiro:reembolsos')}?f=todos&evento={evento.pk}",
    })


@exige("eventos")
def adiar(request, pk):
    """E05 · Adiar evento: nova data e hora por sessão, motivo, prazo do reembolso e validade dos cupons."""
    evento = _evento(request, pk)
    agora = timezone.now()
    sessoes = st.sessoes_adiaveis(evento, agora) if evento.status in (St.PUBLICADO, St.VENDAS_ENCERRADAS) else []
    if not sessoes:
        messages.error(request, "Só dá para adiar sessão com data divulgada e que ainda não aconteceu.")
        return _volta(evento)
    leitura, erros, valido = st.leitura_inicial(evento, sessoes), {}, None
    if request.method == "POST":
        leitura = st.ler_adiamento(request.POST, sessoes)
        valido, erros = st.validar_adiamento(evento, sessoes, leitura, agora)
        if valido and request.POST.get("confirmar") == "1":
            try:
                st.adiar(evento, valido, request.user, agora)
            except st.MudancaRecusada as erro:
                erros, valido = {"geral": str(erro)}, None
            else:
                messages.success(request, f"Evento adiado. O e-mail \"Evento adiado\" vai para {valido.contagem.emails} "
                                          f"pessoa{'s' if valido.contagem.emails != 1 else ''}.")
                return _volta(evento)
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    contagem = valido.contagem if valido else st.contar(evento, sessoes)
    return render(request, "eventos/adiar.html", {
        **topo,
        "linhas": [{"sessao": s, "campo": f"nova-{s.pk}", "valor": leitura.novas.get(s.pk, ""), "erro": erros.get(f"nova-{s.pk}")}
                   for s in sessoes],
        "leitura": leitura, "erros": erros, "valido": valido, "contagem": contagem,
        "mudancas": [{"sessao": s, "antes": st._dmh(s.inicio, evento), "depois": st._dmh(n, evento)}
                     for s, n in (valido.mudancas if valido else [])],
        "prazos": st.PRAZOS_REEMBOLSO,
    })


@exige("eventos")
def cancelar(request, pk):
    """E05 · Cancelar evento: o que acontece, nome do evento digitado e motivo."""
    evento = _evento(request, pk)
    agora = timezone.now()
    if St.CANCELADO not in st.TRANSICOES[St(evento.status)]:
        messages.error(request, f"Um evento {evento.get_status_display().lower()} não pode ser cancelado.")
        return _volta(evento)
    erro, nome, motivo = "", "", ""
    if request.method == "POST":
        nome, motivo = request.POST.get("nome", ""), request.POST.get("motivo", "").strip()
        try:
            from pagamentos.cobranca_api import obter_api

            st.cancelar(evento, nome, motivo, request.user, agora, obter_api())
        except st.MudancaRecusada as e:
            erro = str(e)
        else:
            messages.success(request, "Evento cancelado. Os reembolsos e os e-mails estão sendo feitos; acompanhe abaixo.")
            return _volta(evento)
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    return render(request, "eventos/cancelar.html", {**topo, "previa": st.previa_cancelamento(evento), "erro": erro,
                                                     "nome": nome, "motivo": motivo})
