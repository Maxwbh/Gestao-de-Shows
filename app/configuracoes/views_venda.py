"""Configurações › Regras de venda (S03, HU-112) e Políticas e textos (S04, HU-172); política do evento (HU-019).

Só o Administrador mexe nas configurações; a política própria do evento fica com quem edita eventos.
Sem JavaScript: publicar tem uma etapa de confirmação ("substituir a versão vigente").
"""
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from cadastros import textos
from cadastros.models import TextoLegal, VersaoTextoLegal
from contas.permissoes import exige

from . import regras


@exige("configuracoes")
def regras_venda(request):
    atual = regras.atual()
    dados, erros = regras.dados_de(atual), {}
    if request.method == "POST":
        dados = regras.ler(request.POST)
        valores, erros = regras.validar(dados)
        if not erros:
            mudou = regras.salvar(valores, request.user)
            messages.success(request, "Regras de venda salvas. Valem para os pedidos novos." if mudou else "Nada mudou.")
            return redirect("configuracoes:regras_venda")
    return render(request, "configuracoes/regras_venda.html", {
        "dados": dados, "erros": erros, "reservas": regras.RESERVAS, "prazos": regras.PRAZOS_PAGAR, "menu": "regras",
    })


@exige("configuracoes")
def textos_lista(request):
    linhas = [{"slug": slug, "tipo": tipo, "nome": textos.NOMES[tipo], "ajuda": textos.AJUDA[tipo],
               "vigente": textos.vigente(tipo), "rascunho": textos.rascunho(tipo)} for slug, tipo in textos.SLUGS.items()]
    return render(request, "configuracoes/textos.html", {"linhas": linhas, "menu": "textos"})


def tratar_editor(request, tipo, evento, volta):
    """POST comum do editor de versões (padrão ou do evento). Devolve (resposta, contexto extra)."""
    acao = request.POST.get("acao", "")
    r = textos.rascunho(tipo, evento)
    try:
        if acao == "criar-rascunho":
            textos.novo_rascunho(tipo, request.user, evento)
            messages.success(request, "Rascunho criado. Edite, veja a prévia e publique.")
            return redirect(volta + "#editor"), {}
        if not r:
            return redirect(volta), {}
        if acao == "descartar":
            textos.descartar(r, request.user)
            messages.success(request, "Rascunho descartado. A versão vigente continua valendo.")
            return redirect(volta), {}
        titulo, texto = request.POST.get("titulo", ""), request.POST.get("texto", "")
        erros = textos.salvar(r, titulo, texto, request.user)
        if erros:
            r.titulo, r.texto = titulo, texto
            return None, {"rascunho": r, "erros": erros}
        if acao == "previa":
            return None, {"rascunho": r, "previa": True}
        if acao == "publicar":
            if request.POST.get("confirmar") != "1":
                return None, {"rascunho": r, "confirmar": True}
            nova = textos.publicar(r, request.user, timezone.now())
            messages.success(request, f"Versão {nova.versao} publicada. A anterior ficou no histórico.")
            return redirect(volta), {}
        messages.success(request, "Rascunho salvo.")
        return redirect(volta + "#editor"), {}
    except textos.TextoRecusado as erro:
        messages.error(request, str(erro))
        return redirect(volta), {}


def contexto_editor(request, tipo, evento, extra):
    vista = None
    if request.GET.get("versao", "").isdecimal():
        vista = VersaoTextoLegal.objects.filter(pk=request.GET["versao"], tipo=tipo, evento=evento).first()
    return {
        "tipo": tipo, "vigente": textos.vigente(tipo, evento), "rascunho": textos.rascunho(tipo, evento),
        "historico": textos.historico(tipo, evento), "vista": vista, **extra,
    }


@exige("configuracoes")
def texto(request, slug):
    tipo = textos.SLUGS.get(slug)
    if not tipo:
        raise Http404
    volta = reverse("configuracoes:texto", args=[slug])
    extra = {}
    if request.method == "POST":
        resposta, extra = tratar_editor(request, tipo, None, volta)
        if resposta:
            return resposta
    return render(request, "configuracoes/texto.html", {
        **contexto_editor(request, tipo, None, extra), "slug": slug, "nome": textos.NOMES[tipo], "ajuda": textos.AJUDA[tipo],
        "volta": volta, "publico": reverse("termos") if slug == "termos" else reverse("privacidade") if slug == "privacidade" else "",
        "menu": "textos",
    })


def texto_publico(request, tipo):
    """/termos/ e /privacidade/: a versão vigente, para ler antes de aceitar."""
    versao = textos.vigente(tipo)
    return render(request, "configuracoes/texto_publico.html", {"versao": versao, "nome": textos.NOMES[tipo]})


def termos(request):
    return texto_publico(request, TextoLegal.TERMOS_DE_USO)


def privacidade(request):
    return texto_publico(request, TextoLegal.PRIVACIDADE)


@exige("configuracoes")
def carteira(request):
    """Configurações › Carteira digital (HU-064). Sem JavaScript; segredos nunca voltam para a tela."""
    from . import carteira as cart

    erros, dados = {}, {}
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao in ("remover-google", "remover-apple"):
            cart.remover(acao[8:], request.user)
            messages.success(request, "Credenciais removidas. O botão da carteira deixa de aparecer.")
            return redirect("configuracoes:carteira")
        erros = cart.salvar_google(request.POST, request.user) if acao == "google" else cart.salvar_apple(request.POST, request.user)
        if not erros:
            messages.success(request, "Carteira do Google configurada." if acao == "google" else "Apple Wallet configurada.")
            return redirect("configuracoes:carteira")
        dados = {k: v for k, v in request.POST.items() if k in ("google_emissor_id", "apple_pass_type_id", "apple_team_id")}
    cfg = cart.atual()
    return render(request, "configuracoes/carteira.html", {
        "r": cart.resumo(cfg), "cfg": cfg, "dados": dados, "erros": erros, "menu": "carteira",
    })
