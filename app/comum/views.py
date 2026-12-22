from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render


def inicio(request):
    """B01: vitrine (HU-040). Só publicados e públicos, com sessão futura; depois deles, os só idealizados
    (venda dos kits, data e local a definir). Busca por evento, local ou cidade (revisão de UX, lote 4)."""
    from django.db.models import Min, Q
    from django.utils import timezone

    from eventos.models import Evento, EventoLocal, ImagemEvento, Sessao

    agora = timezone.now()
    q = request.GET.get("q", "").strip()[:80]
    publicos = Evento.objects.filter(status=Evento.Status.PUBLICADO, visibilidade=Evento.Visibilidade.PUBLICO)
    if q:
        publicos = publicos.filter(Q(nome__icontains=q) | Q(locais__local__nome__icontains=q)
                                   | Q(locais__local__cidade__icontains=q)).distinct()
    eventos = list(
        publicos.filter(locais__sessoes__inicio__gt=agora, locais__sessoes__ativa=True)
        .annotate(proxima=Min("locais__sessoes__inicio")).order_by("proxima")
    )
    com_sessao = Sessao.objects.values("evento_local__evento_id")
    eventos += list(publicos.exclude(pk__in=com_sessao).order_by("publicado_em", "pk"))
    capas = {i.evento_id: i for i in ImagemEvento.objects.filter(evento__in=eventos, ordem=0)}
    locais = {}
    for el in EventoLocal.objects.filter(evento__in=eventos).select_related("local").order_by("pk"):
        locais.setdefault(el.evento_id, el.local)
    from eventos.publicacao import situacao_vendas
    from pedidos.carrinho import brl, opcoes_de_compra

    for e in eventos:
        e.capa = capas.get(e.pk)
        e.local_vitrine = locais.get(e.pk)
        # Preço e disponibilidade no cartão (plano de UX, D1): só com a venda de ingressos aberta.
        e.vitrine_preco = e.vitrine_lugares = ""
        if getattr(e, "proxima", None):
            vendas = situacao_vendas(e, agora)
            if not vendas["ingressos_abertos"]:
                e.vitrine_lugares = vendas["linhas"][0]
                continue
            sessoes, linhas = opcoes_de_compra(e, agora)
            precos = [li["preco"] for li in linhas]
            if precos:
                e.vitrine_preco = "Gratuito" if max(precos) == 0 else f"A partir de {brl(min(precos))}"
            if sessoes and all(s.disponiveis == 0 for s in sessoes):
                e.vitrine_lugares = "Esgotado"
            elif any(s.situacao == "Últimos ingressos" for s in sessoes):
                e.vitrine_lugares = "Últimos ingressos"
    return render(request, "comum/inicio.html", {"eventos": eventos, "q": q})


def saude(request):
    """Usada pelo Docker Compose e pelo monitor externo: responde 200 se o banco responde."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"situacao": "ok"})


# Mesmas pastas que o Caddy serve na VPS (deploy/Caddyfile); as demais (ingressos, lgpd, reembolsos,
# prestacao) nunca saem por /media/.
PASTAS_PUBLICAS = ("eventos", "incentivo", "locais", "produtora")


def midia_publica(request, caminho):
    """Imagens públicas pelo próprio Django, quando não há servidor web na frente (Render)."""
    import mimetypes

    from django.core.files.storage import default_storage
    from django.http import FileResponse, Http404

    pasta = caminho.split("/", 1)[0]
    if pasta not in PASTAS_PUBLICAS or ".." in caminho.split("/") or caminho.endswith("/"):
        raise Http404
    try:
        arquivo = default_storage.open(caminho, "rb")
    except (FileNotFoundError, OSError, ValueError):
        raise Http404 from None
    resposta = FileResponse(arquivo, content_type=mimetypes.guess_type(caminho)[0] or "application/octet-stream")
    resposta["Cache-Control"] = "public, max-age=604800"
    resposta["X-Content-Type-Options"] = "nosniff"
    return resposta
