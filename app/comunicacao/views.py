"""Cadastros › Modelos de e-mail (HU-173), log de envios (HU-091/173) e comunicações do evento (HU-091)."""
import logging

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from comum.models import normalizar
from contas.permissoes import eventos_visiveis, exige
from eventos.models import Evento

from . import agendadas
from . import modelos as md
from .models import ComunicacaoAgendada, EnvioEmail, ModeloEmail


@exige("cadastros")
def lista(request):
    q = request.GET.get("q", "").strip()
    termo = normalizar(q)
    linhas = [{"modelo": m, "quando": md.QUANDO.get(m.codigo, ""), "alterado": md.editado(m)}
              for m in md.garantir_todos() if termo in normalizar(f"{m.nome} {m.assunto}")]
    if request.method == "POST" and request.POST.get("acao") == "novo":
        m = md.criar_personalizado(request.user)
        messages.success(request, "Modelo criado. Dê um nome e escreva o texto.")
        return redirect("cadastros:email", m.pk)
    return render(request, "comunicacao/modelos.html", {"linhas": linhas, "q": q, "menu": "emails"})


@exige("cadastros")
def editar(request, pk):
    modelo = get_object_or_404(ModeloEmail, pk=pk)
    nome, assunto, corpo = modelo.nome, modelo.assunto, modelo.corpo
    erros, previa, confirmar = {}, None, ""
    if request.method == "POST":
        acao = request.POST.get("acao", "salvar")
        if acao in ("restaurar", "excluir") and request.POST.get("confirmar") != "1":
            # Primeiro clique: mostra o que será perdido e mantém o texto digitado (plano de UX, B4).
            confirmar = acao
            if not modelo.sistema:
                nome = request.POST.get("nome", modelo.nome)
            assunto, corpo = request.POST.get("assunto", assunto), request.POST.get("corpo", corpo)
            acao = ""
        if acao == "restaurar":
            try:
                md.restaurar(modelo, request.user)
                messages.success(request, "Texto padrão restaurado.")
            except md.ModeloRecusado as erro:
                messages.error(request, str(erro))
            return redirect("cadastros:email", modelo.pk)
        if acao == "excluir":
            try:
                md.excluir(modelo, request.user)
                messages.success(request, "Modelo excluído.")
                return redirect("cadastros:emails")
            except md.ModeloRecusado as erro:
                messages.error(request, str(erro))
                return redirect("cadastros:email", modelo.pk)
        if acao:
            nome = request.POST.get("nome", modelo.nome) if not modelo.sistema else modelo.nome
            assunto, corpo = request.POST.get("assunto", ""), request.POST.get("corpo", "")
            erros = md.validar(modelo.codigo, nome, assunto, corpo)
        if acao in ("previa", "teste") and not erros:
            valores = md.exemplo(modelo.codigo)
            previa = {"assunto": md.preencher(assunto, valores), "corpo": md.preencher(corpo, valores)}
            if acao == "teste":
                try:
                    md.enviar_teste(modelo, assunto, corpo, request.user)
                except Exception:  # noqa: BLE001 — servidor de e-mail fora: a tela explica, o texto continua
                    logging.getLogger(__name__).exception("email_teste_falhou modelo=%s", modelo.pk)
                    messages.error(request, "O e-mail de teste não saiu: o servidor de e-mail não respondeu. "
                                            "O texto continua na tela; tente de novo em alguns minutos.")
                else:
                    messages.success(request, f"E-mail de teste enviado para {request.user.email}. O texto ainda não foi salvo.")
        elif acao == "salvar" and not erros:
            md.salvar(modelo, nome, assunto, corpo, request.user)
            if not modelo.sistema:
                ativo = request.POST.get("ativo") == "1"
                if ativo != modelo.ativo:
                    modelo.ativo = ativo
                    modelo.save(update_fields=["ativo", "atualizado_em"])
            messages.success(request, "Modelo salvo. Vale para os próximos envios.")
            return redirect("cadastros:email", modelo.pk)
    return render(request, "comunicacao/modelo.html", {
        "modelo": modelo, "nome": nome, "assunto": assunto, "corpo": corpo, "erros": erros, "previa": previa,
        "confirmar": confirmar, "editado": md.editado(modelo) if modelo.sistema else False,
        "variaveis": md.variaveis(modelo), "quando": md.QUANDO.get(modelo.codigo, ""),
        "em_uso": ComunicacaoAgendada.objects.filter(modelo=modelo).select_related("evento").order_by("evento__nome"),
        "enviados": modelo.envios.count(), "menu": "emails",
    })


@exige("cadastros")
def envios(request):
    """Log de envio por destinatário: busca por e-mail ou assunto, filtros por situação, modelo e evento."""
    eventos = eventos_visiveis(request.user, Evento.objects.all()).order_by("nome")
    qs = EnvioEmail.objects.select_related("modelo", "evento", "pedido").order_by("-criado_em", "-pk")
    if eventos.count() != Evento.objects.count():  # Produtor com eventos liberados: só os envios deles
        qs = qs.filter(evento__in=eventos)
    f = {k: request.GET.get(k, "").strip() for k in ("q", "situacao", "modelo", "evento")}
    if f["q"]:
        qs = qs.filter(Q(destinatario_email__icontains=f["q"]) | Q(assunto__icontains=f["q"]))
    if f["situacao"] in EnvioEmail.Situacao.values:
        qs = qs.filter(situacao=f["situacao"])
    if f["modelo"].isdecimal():
        qs = qs.filter(modelo_id=f["modelo"])
    if f["evento"].isdecimal():
        qs = qs.filter(evento_id=f["evento"])
    pagina = Paginator(qs, 50).get_page(request.GET.get("pagina"))
    return render(request, "comunicacao/envios.html", {
        "pagina": pagina, "f": f, "situacoes": EnvioEmail.Situacao.choices, "modelos": md.garantir_todos(),
        "eventos": eventos, "total": pagina.paginator.count, "menu": "emails",
    })


@exige("eventos")
def do_evento(request, pk):
    """Comunicações automáticas do evento (HU-091): criar, pausar, retomar e excluir; resumo de envios."""
    from eventos.views import _evento, _topo_painel

    evento = _evento(request, pk)
    volta = reverse("eventos:comunicacoes", args=[evento.pk])
    dados, erros = {"modelo": "", "gatilho": "dias_antes", "deslocamento": "1"}, {}
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao == "criar":
            dados = agendadas.ler(request.POST)
            modelo, n, erros = agendadas.validar(dados)
            if not erros:
                c = agendadas.criar(evento, modelo, dados["gatilho"], n, request.user)
                messages.success(request, f"Comunicação criada: {modelo.nome}, {agendadas.descrever(c).lower()}.")
                return redirect(volta)
        elif acao in ("alternar", "excluir"):
            c = get_object_or_404(ComunicacaoAgendada, pk=request.POST.get("comunicacao"), evento=evento)
            try:
                if acao == "alternar":
                    agendadas.alternar(c, request.user)
                    messages.success(request, "Comunicação retomada." if c.ativa else "Comunicação pausada.")
                else:
                    agendadas.excluir(c, request.user)
                    messages.success(request, "Comunicação excluída.")
            except agendadas.AgendadaRecusada as erro:
                messages.error(request, str(erro))
            return redirect(volta)
    topo = _topo_painel(request, evento, timezone.now())
    topo.pop("sessoes")
    linhas = [{"c": c, "quando": agendadas.descrever(c), **agendadas.resumo(c)}
              for c in evento.comunicacoes.select_related("modelo").order_by("criado_em")]
    return render(request, "comunicacao/do_evento.html", {
        **topo, "linhas": linhas, "modelos": agendadas.modelos_disponiveis(), "gatilhos": ComunicacaoAgendada.Gatilho.choices,
        "unidade": agendadas.UNIDADE, "dados": dados, "erros": erros,
        "log": f"{reverse('cadastros:envios')}?evento={evento.pk}",
    })
