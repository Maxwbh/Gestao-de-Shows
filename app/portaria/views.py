"""P01–P04: tela de check-in no celular do operador (HU-070, HU-071, HU-074, HU-176).

Sem JS a tela funciona inteira (o código do QR vai num campo de texto, como faz um leitor
Bluetooth). Com JS: câmera (BarcodeDetector) e aviso de sem conexão.
"""
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from contas.permissoes import atua_no_sistema, eventos_visiveis, perfis_de
from eventos import publicacao
from eventos.models import Evento
from pedidos.models import Ingresso

from . import checkin as ck
from . import equipe as eq
from .models import AcessoPortaria, Origem

ABERTOS = [Evento.Status.PUBLICADO, Evento.Status.VENDAS_ENCERRADAS, Evento.Status.REALIZADO]
MOTIVO_PERFIL = "Seu perfil não tem acesso à portaria."


def _chave_sessao(evento):
    return f"portaria_sessao_{evento.pk}"


def _eventos_do_operador(usuario, agora):
    if atua_no_sistema(usuario, "checkin"):
        return list(eventos_visiveis(usuario, Evento.objects.filter(status__in=ABERTOS), "checkin").order_by("nome"))
    if Perfil.PORTARIA in perfis_de(usuario):
        eq.completar_pelas_permissoes(usuario, agora)  # liberada antes de o evento ter sessão
        ids = AcessoPortaria.objects.filter(usuario=usuario, revogado_em__isnull=True, valido_ate__gt=agora).values("evento_id")
        vinculados = eventos_visiveis(usuario, Evento.objects.filter(status__in=ABERTOS), "checkin")  # A1: só os liberados
        return list(vinculados.filter(pk__in=ids).order_by("nome"))
    return None


def _entrar(request, pk, precisa_sessao=True):
    """Confere o acesso a cada requisição (revogar vale na próxima leitura).

    Devolve (contexto, None) ou (None, resposta)."""
    if not request.user.is_authenticated:
        return None, redirect_to_login(request.get_full_path())
    evento = get_object_or_404(Evento.objects.filter(status__in=ABERTOS), pk=pk)
    if atua_no_sistema(request.user, "checkin") and \
            not eventos_visiveis(request.user, Evento.objects.filter(pk=pk), "checkin").exists():
        raise Http404
    agora = timezone.now()
    bloqueio = ck.acesso_do_operador(request.user, evento, agora)
    if bloqueio:
        return None, render(request, "portaria/bloqueado.html", {"motivo": bloqueio, "evento": evento}, status=403)
    sessoes = publicacao._sessoes(evento)
    sessao = next((s for s in sessoes if s.pk == request.session.get(_chave_sessao(evento))), None)
    if precisa_sessao and sessao is None:
        return None, redirect("portaria:sessao", pk=evento.pk)
    contexto = {"evento": evento, "sessoes": sessoes, "sessao": sessao, "agora": agora, "fuso": publicacao._fuso(evento)}
    if sessao:
        contexto["presenca"] = eq.presenca([sessao])[0]
    return contexto, None


def _leitor(request, evento):
    identificador = request.COOKIES.get(ck.COOKIE_LEITOR) or ""
    novo = not identificador or len(identificador) > 80
    if novo:
        identificador = ck.novo_identificador()
    return ck.leitor_do_aparelho(evento, identificador), (identificador if novo else None)


def _com_cookie(resposta, identificador):
    if identificador:
        resposta.set_cookie(ck.COOKIE_LEITOR, identificador, max_age=400 * 24 * 3600, httponly=True, samesite="Lax",
                            secure=not settings.DEBUG)
    return resposta


def lista(request):
    """Eventos em que a pessoa pode operar a portaria. Um só: vai direto."""
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    eventos = _eventos_do_operador(request.user, timezone.now())
    if eventos is None:
        return render(request, "portaria/bloqueado.html", {"motivo": MOTIVO_PERFIL}, status=403)
    if len(eventos) == 1:
        return redirect("portaria:sessao", pk=eventos[0].pk)
    return render(request, "portaria/lista.html", {"eventos": eventos})


def sessao(request, pk):
    """P04: confirmar a sessão de trabalho antes da 1ª leitura."""
    contexto, resposta = _entrar(request, pk, precisa_sessao=False)
    if resposta:
        return resposta
    evento, sessoes = contexto["evento"], contexto["sessoes"]
    if request.method == "POST":
        escolhida = next((s for s in sessoes if str(s.pk) == request.POST.get("sessao")), None)
        if escolhida:
            request.session[_chave_sessao(evento)] = escolhida.pk
            return redirect("portaria:ler", pk=evento.pk)
        messages.error(request, "Escolha a sessão em que você está trabalhando.")
    hoje = timezone.localtime(contexto["agora"], contexto["fuso"]).date()
    sugerida = contexto["sessao"] or next((s for s in sessoes if timezone.localtime(s.inicio, contexto["fuso"]).date() >= hoje),
                                           sessoes[-1] if sessoes else None)
    return render(request, "portaria/sessao.html", {**contexto, "sugerida": sugerida})


def ler(request, pk):
    """P01: ler o QR (ou digitar o código) e ver o resultado (HU-070, HU-074)."""
    contexto, resposta = _entrar(request, pk)
    if resposta:
        return resposta
    evento, sessao = contexto["evento"], contexto["sessao"]
    leitor, novo = _leitor(request, evento)
    resultado = None
    if request.method == "POST":
        chave = (request.POST.get("chave") or "")[:64] or ck.novo_identificador()
        acao = request.POST.get("acao", "ler")
        if acao.startswith("recusar-meia-") and acao[13:].isdecimal():
            ingresso = get_object_or_404(Ingresso, pk=int(acao[13:]), sessao=sessao)
            resultado = ck.recusar_meia(sessao, leitor, request.user, ingresso, _origem(request))
        elif acao.startswith("ingresso-") and acao[9:].isdecimal():
            # Confirmar entrada pela busca manual (HU-071) ou o "Documento conferido" da meia.
            ingresso = get_object_or_404(Ingresso, pk=int(acao[9:]))
            resultado = ck.ler(sessao, leitor, request.user, ingresso, _origem(request), chave,
                               documento_conferido=request.POST.get("documento") == "1")
        else:
            lido = request.POST.get("codigo", "")
            if not lido.strip():
                messages.error(request, "Leia o QR ou digite o código do ingresso.")
                return _com_cookie(redirect("portaria:ler", pk=evento.pk), novo)
            ingresso, origem = ck.localizar(lido)
            resultado = ck.ler(sessao, leitor, request.user, ingresso, origem, chave, codigo_lido=lido.strip())
        contexto["presenca"] = eq.presenca([sessao])[0]
    return _com_cookie(render(request, "portaria/ler.html", {
        **contexto, "leitor": leitor, "resultado": resultado, "chave": ck.novo_identificador(),
        "ultimas": ck.ultimas_leituras(sessao), "aba": "ler", "modo_camera": _modo_camera(request),
    }), novo)


def _modo_camera(request):
    """O aparelho escolheu o modo Câmera (UX-014): o campo não ganha foco, para o teclado não cobrir a câmera."""
    return request.COOKIES.get("portaria_modo") == "camera"


def _origem(request):
    return Origem.QR if request.POST.get("origem") == Origem.QR else Origem.BUSCA_MANUAL


def consultar(request, pk, chave):
    """Depois de uma falha de conexão: a entrada daquela leitura foi registrada?"""
    contexto, resposta = _entrar(request, pk)
    if resposta:
        return resposta
    resultado = ck.confirmada(chave[:64])
    if resultado is None or resultado.entrada.sessao_id != contexto["sessao"].pk:
        messages.warning(request, "Essa leitura não foi registrada. Leia o QR de novo.")
        return redirect("portaria:ler", pk=pk)
    leitor, novo = _leitor(request, contexto["evento"])
    return _com_cookie(render(request, "portaria/ler.html", {
        **contexto, "leitor": leitor, "resultado": resultado, "chave": ck.novo_identificador(),
        "ultimas": ck.ultimas_leituras(contexto["sessao"]), "aba": "ler", "modo_camera": _modo_camera(request),
    }), novo)


def buscar(request, pk):
    """P03: busca manual por nome, CPF ou nº do pedido, só na sessão confirmada (HU-071)."""
    contexto, resposta = _entrar(request, pk)
    if resposta:
        return resposta
    termo = request.GET.get("q", "").strip()
    # "Ver mais" aumenta a lista de 20 em 20 (até 200), mantendo o termo; a volta do detalhe cai no mesmo nome.
    try:
        quantos = min(max(int(request.GET.get("n", ck.BUSCA_PAGINA)), ck.BUSCA_PAGINA), ck.BUSCA_MAXIMO)
    except ValueError:
        quantos = ck.BUSCA_PAGINA
    achados, tem_mais = ck.buscar_com_mais(contexto["sessao"], termo, quantos) if termo else ([], False)
    escolhido = None
    if request.GET.get("ingresso", "").isdecimal():
        ingresso = get_object_or_404(Ingresso.objects.select_related("item__tipo_entrada", "item__pedido__comprador"),
                                     pk=int(request.GET["ingresso"]), sessao=contexto["sessao"])
        escolhido = {"ingresso": ingresso, "situacao": ck.situacao_curta(ingresso),
                     "email": ck.mascarar_email(ingresso.participante_email), "cpf": ck.mascarar(ingresso.item.pedido.comprador.cpf or ""),
                     "apto": ingresso.situacao == Ingresso.Situacao.DISPONIVEL and not hasattr(ingresso, "entrada")}
    leitor, novo = _leitor(request, contexto["evento"])
    return _com_cookie(render(request, "portaria/buscar.html", {
        **contexto, "leitor": leitor, "termo": termo, "achados": achados, "escolhido": escolhido,
        "tem_mais": tem_mais, "quantos": quantos, "proximo": quantos + ck.BUSCA_PAGINA,
        # No teto de 200 não há "ver mais": a pessoa refina a busca (3ª revisão de UX: o botão repetia os mesmos 200).
        "no_limite": tem_mais and quantos >= ck.BUSCA_MAXIMO, "maximo": ck.BUSCA_MAXIMO,
        "ultimo": achados[-1]["ingresso"].pk if achados else None,
        "curto": 0 < len(termo) < 2, "chave": ck.novo_identificador(), "aba": "buscar",
    }), novo)


CASOS_TESTE = {
    "valido": ("liberado", "Entrada liberada", "Participante de teste", "O leitor leu um QR válido desta sessão."),
    "ja": ("recusado", "Já utilizado", "Entrada às 19:42:10 no Leitor 2", "Assim aparece um QR lido duas vezes."),
    "outra": ("recusado", "Ingresso de outra sessão", "Dom 20/12 · 16:00", "Assim aparece um ingresso de outro dia."),
    "meia": ("meia", "Meia-entrada · confira o documento", "Participante de teste", "Peça o documento antes de liberar."),
}


def teste(request, pk):
    """Teste do leitor antes de abrir os portões: nada é gravado e não conta presença (HU-176)."""
    contexto, resposta = _entrar(request, pk)
    if resposta:
        return resposta
    leitor, novo = _leitor(request, contexto["evento"])
    caso = request.GET.get("caso", "")
    resultado = None
    if request.method == "POST":
        lido = request.POST.get("codigo", "").strip()
        ingresso, _origem_lida = ck.localizar(lido)
        if ingresso is None:
            caso_lido = ("recusado", "Código inválido", "QR ou código não reconhecido", "O leitor leu, mas o código não é de ingresso.")
        elif ingresso.sessao_id != contexto["sessao"].pk:
            caso_lido = ("recusado", "Ingresso de outra sessão", "", "O leitor leu um ingresso real de outra sessão.")
        else:
            caso_lido = ("liberado", "Leitura OK", ingresso.participante_nome, "O leitor leu um ingresso real desta sessão.")
        resultado = dict(zip(("tipo", "titulo", "detalhe", "explica"), caso_lido, strict=True))
    elif caso in CASOS_TESTE:
        resultado = dict(zip(("tipo", "titulo", "detalhe", "explica"), CASOS_TESTE[caso], strict=True))
    return _com_cookie(render(request, "portaria/teste.html", {
        **contexto, "leitor": leitor, "resultado": resultado, "caso": caso, "aba": "teste",
    }), novo)


def url_checkin(request, evento):
    return request.build_absolute_uri(reverse("portaria:sessao", args=[evento.pk]))
