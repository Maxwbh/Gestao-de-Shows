"""Telas do comprador: carrinho, participantes, pagamento, pedido e Meus ingressos
(B02, B03, B05 a B08, B10). Funcionam sem JavaScript; o Pix confere a situação
sozinho com HTMX e tem o botão "Atualizar" como alternativa.
"""
from collections import Counter
from urllib.parse import urlencode

import segno
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from comum import datas
from comunicacao.models import EnvioEmail
from eventos.models import Evento, Sessao
from financeiro import reembolsos
from ingressos.models import TipoIngresso
from pagamentos.cobranca_api import obter_api_opcional, simulacao_ligada

from . import agenda, carteira, compra, correcao, emissao
from . import carrinho as cart
from . import participantes as pessoas
from .models import Ingresso, Pedido

PASSOS = ("Ingressos", "Participantes", "Pagamento")


def _passos(pedido):
    """Pedido gratuito: a 3ª etapa é Confirmação, não Pagamento (revisão de UX, 4ª rodada)."""
    return PASSOS if pedido.total else PASSOS[:2] + ("Confirmação",)


def _login(request, motivo, proximo):
    return redirect(f"{reverse('login')}?{urlencode({'next': proximo, 'motivo': motivo})}")


@require_POST
def adicionar(request, slug):
    """B02/B03: escolhe a sessão e as quantidades e põe no carrinho. Visitante também pode (HU-001)."""
    evento = get_object_or_404(Evento, slug=slug, status=Evento.Status.PUBLICADO)
    agora = timezone.now()
    sessao = Sessao.objects.filter(pk=request.POST.get("sessao") or 0, evento_local__evento=evento).select_related(
        "evento_local__evento").first()
    if sessao is None:
        messages.error(request, "Escolha a sessão.")
        return redirect("pagina_evento", slug=slug)
    escolhas = []
    for tipo in TipoIngresso.objects.filter(evento=evento):
        for entrada in tipo.tipos_entrada.all():
            try:
                n = int(request.POST.get(f"q-{tipo.pk}-{entrada.pk}") or 0)
            except ValueError:
                n = 0
            if n > 0:
                escolhas.append((tipo, entrada, min(n, 50)))
    try:
        n = cart.adicionar(cart.obter(request, criar=True), sessao, escolhas, agora, cart.codigos_liberados(request, evento))
    except cart.ForaDeVenda as erro:
        messages.error(request, str(erro))
        return redirect("pagina_evento", slug=slug)
    if request.user.is_authenticated and request.session.get("codigo_cupom"):
        request.session["adicionados"] = n  # o carrinho junta com o cupom numa mensagem só
    else:
        messages.success(request, f"{n} ingresso{'s' if n > 1 else ''} no carrinho.")
    return redirect("pedidos:carrinho")


def carrinho(request):
    """B10: ingressos por evento e sessão, cupons e Continuar (HU-050, HU-052)."""
    agora = timezone.now()
    c = cart.obter(request)
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if c is None:
            return redirect("pedidos:carrinho")
        if acao.startswith("remover-"):
            cart.remover_item(c, acao.removeprefix("remover-"))
            messages.success(request, "Ingresso removido.")
        elif acao.startswith("tirar-cupom-"):
            codigo = acao.removeprefix("tirar-cupom-")
            n = cart.remover_cupom(c, codigo)
            messages.success(request, f"Cupom {codigo.upper()} removido do pedido ({n} ingresso{'s' if n != 1 else ''}).")
        elif acao.startswith("tirar-do-ingresso-"):
            if cart.remover_cupom_do_ingresso(c, acao.removeprefix("tirar-do-ingresso-")):
                messages.success(request, "Desconto removido deste ingresso. Ele fica sem cupom até você aplicar de novo nele.")
        elif acao == "cupom" or acao.startswith("cupom-no-"):
            item_pk = acao.removeprefix("cupom-no-") if acao.startswith("cupom-no-") else None
            codigo = (request.POST.get(f"codigo-{item_pk}") if item_pk else None) or request.POST.get("codigo", "")
            codigo = codigo.strip()
            if not request.user.is_authenticated:
                request.session["codigo_cupom"] = codigo
                return _login(request, "cupom", reverse("pedidos:carrinho"))
            # Aplicou à mão o código que veio do link: a aplicação automática da próxima abertura não repete
            # (3.1ª revisão de UX: saíam "aplicado" e "não aplicado" juntos para o mesmo código).
            if request.session.get("codigo_cupom", "").upper() == codigo.upper():
                request.session.pop("codigo_cupom")
            # O erro do cupom aparece junto do campo, no resumo, com o código digitado (revisão de UX, lote 4).
            padrao = [str(i.pk) for i in c.itens.filter(codigo_cupom="", sem_cupom=False)]
            escolhidos = None if item_pk else _escolhidos(request, padrao)
            if not codigo:
                request.session["cupom_erro"] = ["", "Informe o código do cupom."]
                _guardar_marcados(request, "carrinho", escolhidos)
            elif escolhidos == []:
                request.session["cupom_erro"] = [codigo, "Marque pelo menos um ingresso para receber o cupom."]
            else:
                if escolhidos:
                    n, motivo = _aplicar_em_varios(lambda pk: cart.aplicar_codigo(c, codigo, request.user, agora, item_pk=pk),
                                                   escolhidos)
                else:
                    n, motivo = cart.aplicar_codigo(c, codigo, request.user, agora, item_pk=item_pk)
                if motivo:
                    request.session["cupom_erro"] = [codigo, f"{motivo}.", item_pk or ""]
                    _guardar_marcados(request, "carrinho", escolhidos)
                elif item_pk:
                    messages.success(request, f"Cupom {codigo.upper()} aplicado neste ingresso.")
                else:
                    r = cart.resumo(c, request.user, agora)
                    messages.success(request, _cobertura(codigo, n, r.com_desconto, r.quantidade, r.total))
        elif acao == "continuar":
            if not request.user.is_authenticated:
                return _login(request, "continuar", reverse("pedidos:carrinho"))
            try:
                pedido = compra.continuar(request.user, c, agora)
            except compra.NaoPodeContinuar as erro:
                messages.error(request, str(erro))
            else:
                return redirect("pedidos:participantes", numero=pedido.numero)
        return redirect("pedidos:carrinho")
    codigo = request.session.pop("codigo_cupom", "") if request.user.is_authenticated else ""
    digitado, erro_cupom, *resto = request.session.pop("cupom_erro", ["", ""])
    erro_no_item = int(resto[0]) if resto and str(resto[0]).isdecimal() else None
    adicionados = request.session.pop("adicionados", 0) if request.user.is_authenticated else 0
    no_carrinho = f"{adicionados} ingresso{'s' if adicionados > 1 else ''} no carrinho" if adicionados else ""
    if codigo and c is not None and c.itens.exists():
        # Voltou da tela de acesso com o código guardado: valida e aplica já (APP-22).
        n, motivo = cart.aplicar_codigo(c, codigo, request.user, agora)
        if motivo and no_carrinho:
            messages.success(request, no_carrinho + ".")
        if motivo:
            messages.error(request, f"O cupom {codigo.upper()} ainda não foi aplicado: {motivo[0].lower()}{motivo[1:]}. "
                                    "Confira o código e toque em Aplicar.")
        else:
            aplicado = f"cupom {codigo.upper()} aplicado a {n} ingresso{'s' if n > 1 else ''}."
            messages.success(request, f"{no_carrinho}; {aplicado}" if no_carrinho else aplicado[0].upper() + aplicado[1:])
            codigo = ""
    elif no_carrinho:
        messages.success(request, no_carrinho + ".")
    if codigo and (c is None or not c.itens.exists()):
        messages.info(request, f"Seu carrinho está vazio: a seleção expirou. Escolha os ingressos de novo e use o cupom {codigo.upper()}.")
    # Só os que ainda valem: a tarefa de expirar roda a cada minuto, e uma reserva vencida não se retoma
    # (teste como comprador, 30/12/2026: o carrinho chegou a listar 18 avisos, um por pedido).
    abertos = list(Pedido.objects.filter(
        Q(situacao=Pedido.Situacao.RESERVADO, reserva_expira_em__gt=agora)
        | Q(situacao=Pedido.Situacao.AGUARDANDO_PAGAMENTO, pagamento_expira_em__gt=agora),
        comprador=request.user).order_by("-criado_em")) if request.user.is_authenticated else []
    for p in abertos:
        p.ate = timezone.localtime(p.reserva_expira_em if p.situacao == Pedido.Situacao.RESERVADO
                                   else p.pagamento_expira_em).strftime("%H:%M")
    resumo = cart.resumo(c, request.user, agora)
    escolhas_cupom, saiu = _remarcar(request, "carrinho", resumo.escolhas if c is not None else [])
    return render(request, "pedidos/carrinho.html", {
        "escolhas_cupom": escolhas_cupom, "escolha_saiu": saiu,
        "resumo": resumo, "codigo": "" if erro_no_item else (codigo or digitado),
        "erro_cupom": "" if erro_no_item else erro_cupom, "erro_no_item": erro_no_item, "erro_item_texto": erro_cupom,
        "digitado_item": digitado, "passo": 1, "passos": PASSOS,
        "abertos": abertos, "confirmar_email": request.user.is_authenticated and request.user.email_confirmado_em is None,
    })


def _guardar_marcados(request, onde, escolhidos):
    """5ª revisão de UX (HU-165): com o código errado, a escolha parcial de ingressos volta marcada."""
    if escolhidos:
        request.session["cupom_marcados"] = [onde, escolhidos]


def _remarcar(request, onde, escolhas):
    """Escolhas com a marcação guardada no erro e o aviso do que mudou (None quando não havia nada guardado)."""
    guardado = request.session.pop("cupom_marcados", None)
    if not guardado or guardado[0] != onde:
        return escolhas, None
    marcados = {str(pk) for pk in guardado[1]}
    novas = [e | {"marcado": str(e["pk"]) in marcados} for e in escolhas]
    ficaram = sum(1 for e in novas if e["marcado"])
    if not ficaram:
        return escolhas, "Os ingressos que você marcou não aceitam mais cupom. Escolha de novo."
    saiu = len(marcados) - ficaram
    if saiu:
        return novas, (f"A sua escolha foi mantida, menos {saiu} ingresso{'s' if saiu > 1 else ''} que não "
                       f"aceita{'m' if saiu > 1 else ''} mais cupom. Confira antes de aplicar.")
    return novas, "A sua escolha foi mantida. Confira antes de aplicar."


def _escolhidos(request, padrao):
    """Ingressos marcados em "Escolher os ingressos" (UX-017).

    None quando a escolha não veio ou é a mesma de "Aplicar a todos" (segue a regra de sempre); lista vazia se
    a pessoa desmarcou todos."""
    if not request.POST.get("escolher"):
        return None
    marcados = [pk for pk in request.POST.getlist("itens") if pk.isdecimal()]
    return None if sorted(marcados) == sorted(padrao) and marcados else marcados


def _aplicar_em_varios(aplicar, pks):
    """Aplica ingresso a ingresso, na ordem; devolve (quantos receberam, 1º motivo de recusa se nenhum recebeu)."""
    n, motivo = 0, None
    for pk in pks:
        k, m = aplicar(int(pk))
        n += k
        motivo = motivo or m
    return n, (None if n else motivo)


def _cobertura(codigo, n, com_desconto, quantidade, total):
    """Resultado do cupom com o alcance e o total: "4 de 5 ingressos com desconto · total R$ 144,00" (UX-017)."""
    return (f"Cupom {codigo.upper()} aplicado a {n} ingresso{'s' if n > 1 else ''}. "
            f"Agora {com_desconto} de {quantidade} ingresso{'s' if quantidade > 1 else ''} com desconto · "
            f"total {cart.brl(total)}.")


def _pedido(request, numero):
    pedido = get_object_or_404(Pedido, numero=numero, comprador=request.user, tipo=Pedido.Tipo.INGRESSOS)
    return compra.atualizar(pedido, timezone.now(), obter_api_opcional())


def _linhas(pedido):
    return list(pedido.itens.filter(tipo="ingresso").select_related(
        "sessao__evento_local__evento", "sessao__evento_local__local", "tipo_ingresso", "tipo_entrada", "ingresso"
    ).prefetch_related("usos_cupom__cupom").order_by("pk"))


MESES = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()


def _grupos(linhas):
    """Ingressos por evento e por sessão, na ordem das datas (B05).

    Numera cada linha (``linha.numero``) nessa ordem e devolve
    [{evento, local, dia, mes, ano, sessoes: [{sessao, linhas}], n}].
    """
    eventos = {}
    for linha in linhas:  # já em pessoas.ordenar
        ev = eventos.setdefault(linha.sessao.evento.pk, {"evento": linha.sessao.evento, "sessoes": {}})
        ev["sessoes"].setdefault(linha.sessao.pk, {"sessao": linha.sessao, "linhas": []})["linhas"].append(linha)
    grupos, numero = [], 0
    for ev in eventos.values():
        sessoes = list(ev["sessoes"].values())
        for s in sessoes:
            for linha in s["linhas"]:
                numero += 1
                linha.numero = numero
        primeira, ultima = (timezone.localtime(x["sessao"].inicio) for x in (sessoes[0], sessoes[-1]))
        if primeira.date() == ultima.date():
            dia, mes = f"{primeira.day:02d}", MESES[primeira.month - 1]
        elif (primeira.year, primeira.month) == (ultima.year, ultima.month):
            dia, mes = f"{primeira.day:02d}–{ultima.day:02d}", MESES[primeira.month - 1]
        else:
            dia, mes = f"{primeira.day:02d}", f"{MESES[primeira.month - 1]}–{MESES[ultima.month - 1]}"
        locais = {s["sessao"].local.nome for s in sessoes}
        grupos.append({
            "evento": ev["evento"], "dia": dia, "mes": mes, "ano": ultima.year, "sessoes": sessoes,
            "local": locais.pop() if len(locais) == 1 else f"{len(locais)} locais",
            "n": sum(len(s["linhas"]) for s in sessoes),
        })
    return grupos


def _partes(grupos):
    """Uma parte por evento e sessão, na mesma ordem: as páginas do carrossel de participantes (melhoria 2 da 3.1ª
    revisão, aprovada pelo usuário). Com uma parte só, não há carrossel."""
    partes = []
    for g in grupos:
        for s in g["sessoes"]:
            inicio = timezone.localtime(s["sessao"].inicio)
            partes.append({"evento": g["evento"], "sessao": s["sessao"], "linhas": s["linhas"], "n": len(s["linhas"]),
                           "dia": f"{inicio.day:02d}", "mes": MESES[inicio.month - 1], "ano": inicio.year,
                           "local": s["sessao"].local.nome, "sessoes_do_evento": len(g["sessoes"])})
    return partes


def _encerrado(request, pedido):
    """Telas da finalização com o pedido fora de reservado/aguardando."""
    if pedido.situacao == Pedido.Situacao.CONFIRMADO:
        return redirect("pedidos:pedido", numero=pedido.numero)
    return render(request, "pedidos/expirado.html", {"pedido": pedido, "sem_lugar": reembolsos.sem_lugar(pedido)}, status=200)


@login_required
def reserva(request, numero):
    """Prazo da reserva conferido no servidor quando o contador da tela chega a zero (3ª revisão de UX).

    O relógio do celular pode estar adiantado: só o servidor diz se a reserva venceu. Vencida, a tela troca
    o prazo e o botão por "Reserva expirada" e "Verificar disponibilidade"."""
    pedido = _pedido(request, numero)
    agora = timezone.now()
    valendo = pedido.situacao == Pedido.Situacao.RESERVADO and pedido.reserva_expira_em and pedido.reserva_expira_em > agora
    resposta = JsonResponse({
        "vencida": not valendo,
        "fim": pedido.reserva_expira_em.isoformat() if valendo else None,
        "segundos": int((pedido.reserva_expira_em - agora).total_seconds()) if valendo else 0,
    })
    resposta["Cache-Control"] = "no-store"
    return resposta


@login_required
def participantes(request, numero):
    """B05: nome e e-mail por ingresso e aceite das políticas (HU-051, HU-019)."""
    pedido = _pedido(request, numero)
    if pedido.situacao == Pedido.Situacao.AGUARDANDO_PAGAMENTO:
        return redirect("pedidos:pagamento", numero=numero)
    if pedido.situacao != Pedido.Situacao.RESERVADO:
        return _encerrado(request, pedido)
    linhas = pessoas.ordenar(_linhas(pedido))
    politicas = compra.politicas(pedido)
    erros = {}
    if request.method == "POST":
        if request.POST.get("acao") == "voltar":
            compra.voltar(pedido, obter_api_opcional())
            messages.success(request, "Reserva desfeita. Seus ingressos voltaram ao carrinho.")
            return redirect("pedidos:carrinho")
        valores, erros = compra.ler_participantes(pedido, request.POST)
        if not erros:
            compra.salvar_participantes(pedido, valores, [v for _, v in politicas], request.META.get("REMOTE_ADDR"), timezone.now())
            # E-mail repetido é permitido (criança com o e-mail do responsável); só avisa (HU-059).
            mesmo_email, _iguais = pessoas.repetidos([valores[i.pk] for i in linhas], [i.sessao_id for i in linhas])
            for texto in pessoas.texto_mesmo_email(mesmo_email):
                messages.info(request, texto)
            return redirect("pedidos:pagamento", numero=numero)
        for linha in linhas:
            linha.participante_nome, linha.participante_email = valores[linha.pk]
        aceitou = bool(request.POST.get("aceite-politicas"))
    else:
        aceitas = set(pedido.aceites.values_list("versao_id", flat=True))
        aceitou = bool(politicas) and {v.pk for _, v in politicas} <= aceitas
        if linhas and not linhas[0].participante_nome:
            # "Usar meus dados" no primeiro ingresso (HU-051).
            linhas[0].participante_nome, linhas[0].participante_email = request.user.nome, request.user.email
    grupos = _grupos(linhas)
    resumo_erros = []  # resumo no alto, que aponta o ingresso e o campo (padrão GOV.UK)
    corrigir = None  # primeiro ingresso com erro: atalho "Corrigir ingresso N" junto ao botão final (2ª revisão de UX)
    for linha in sorted(linhas, key=lambda li: li.numero):
        # Mesmo número da ficha (ordem de evento e sessão), não a ordem do pedido.
        n = linha.numero
        linha.erro_nome, linha.erro_email = erros.get(f"nome-{linha.pk}"), erros.get(f"email-{linha.pk}")
        if (linha.erro_nome or linha.erro_email) and corrigir is None:
            corrigir = (f"nome-{linha.pk}" if linha.erro_nome else f"email-{linha.pk}", n)
        if linha.erro_nome:
            resumo_erros.append((f"nome-{linha.pk}", f"Informe o nome do participante do ingresso {n}"))
        if linha.erro_email:
            resumo_erros.append((f"email-{linha.pk}", f"Confira o e-mail do participante do ingresso {n}"))
    if erros.get("repetidos"):
        resumo_erros.append(("confirmar-repetidos", "Confirme os ingressos com o mesmo nome e e-mail"))
    # Mesma versão em vários eventos aparece uma vez, com os nomes dos eventos.
    por_versao = {}
    for e, v in politicas:
        por_versao.setdefault(v.pk, (v, []))[1].append(e)
    politicas = list(por_versao.values())
    if erros.get("aceite_politicas"):
        resumo_erros.append(("aceite-politicas", "Marque o aceite das políticas dos eventos"))
    return render(request, "pedidos/participantes.html", {
        "pedido": pedido, "linhas": linhas, "grupos": grupos, "partes": _partes(grupos), "politicas": politicas, "erros": erros,
        "resumo_erros": resumo_erros, "corrigir": corrigir, "aceitou": aceitou, "passo": 2, "passos": _passos(pedido),
        # Documentos da meia no Resumo da compra, um por tipo de meia do pedido (pedido do usuário, 30/12/2026).
        "meias": list({i.tipo_entrada.pk: i.tipo_entrada for i in linhas if i.tipo_entrada.eh_meia_entrada}.values()),
    })


@login_required
def pagamento(request, numero):
    """B06: resumo, Pix ou Confirmar ingresso (HU-053, HU-120)."""
    pedido = _pedido(request, numero)
    if pedido.situacao not in compra.ABERTOS:
        return _encerrado(request, pedido)
    if pedido.situacao == Pedido.Situacao.RESERVADO and not compra.participantes_completos(pedido):
        return redirect("pedidos:participantes", numero=numero)
    agora = timezone.now()
    erro_pix, escolha = None, {}
    if request.method == "POST":
        acao = request.POST.get("acao")
        if acao == "voltar" and pedido.situacao == Pedido.Situacao.RESERVADO:
            return redirect("pedidos:participantes", numero=numero)
        if acao == "cupom":
            codigo = request.POST.get("codigo", "").strip()
            escolhidos = _escolhidos(request, [str(i["pk"]) for i in _escolhas_do_pedido(_linhas(pedido)) if i["marcado"]])
            if not codigo:
                messages.error(request, "Informe o código do cupom.")
                _guardar_marcados(request, pedido.numero, escolhidos)
            elif escolhidos == []:
                messages.error(request, "Marque pelo menos um ingresso para receber o cupom.")
            else:
                if escolhidos:
                    n, motivo = _aplicar_em_varios(
                        lambda pk: compra.aplicar_cupom_no_pedido(pedido, codigo, request.user, agora, item_pk=pk), escolhidos)
                else:
                    n, motivo = compra.aplicar_cupom_no_pedido(pedido, codigo, request.user, agora)
                if motivo:
                    messages.error(request, f"{motivo}.")
                    _guardar_marcados(request, pedido.numero, escolhidos)
                else:
                    pedido.refresh_from_db()
                    linhas = _linhas(pedido)
                    messages.success(request, _cobertura(codigo, n, sum(1 for i in linhas if i.desconto), len(linhas),
                                                         pedido.total))
            return redirect("pedidos:pagamento", numero=numero)
        if acao and acao.startswith("cupom-no-") and acao.removeprefix("cupom-no-").isdigit():
            item_pk = int(acao.removeprefix("cupom-no-"))
            codigo = request.POST.get(f"codigo-{item_pk}", "").strip()
            if not codigo:
                messages.error(request, "Informe o código do cupom para este ingresso.")
            else:
                _, motivo = compra.aplicar_cupom_no_pedido(pedido, codigo, request.user, agora, item_pk=item_pk)
                if motivo:
                    messages.error(request, f"{motivo}.")
                else:
                    messages.success(request, f"Cupom {codigo.upper()} aplicado neste ingresso.")
            return redirect("pedidos:pagamento", numero=numero)
        if acao and acao.startswith("tirar-do-ingresso-") and acao.removeprefix("tirar-do-ingresso-").isdigit():
            if compra.tirar_cupom_do_ingresso(pedido, int(acao.removeprefix("tirar-do-ingresso-")), agora):
                messages.success(request, "Desconto removido deste ingresso. Ele fica sem cupom até você aplicar de novo nele.")
            return redirect("pedidos:pagamento", numero=numero)
        if acao and acao.startswith("tirar-cupom-"):
            codigo = acao.removeprefix("tirar-cupom-")
            n = compra.tirar_cupom_do_pedido(pedido, codigo, agora)
            if n:
                messages.success(request, f"Cupom {codigo} removido do pedido ({n} ingresso{'s' if n > 1 else ''}).")
            return redirect("pedidos:pagamento", numero=numero)
        if acao == "confirmar":
            if compra.confirmar_gratuito(pedido, agora):
                return redirect("pedidos:pedido", numero=numero)
            messages.error(request, "Não foi possível confirmar: o total não é R$ 0,00 ou a reserva venceu.")
            return redirect("pedidos:pagamento", numero=numero)
        if acao in ("pix", "pagar"):
            retorno = request.build_absolute_uri(reverse("pedidos:pagamento", args=[numero]) + "?retorno=1")
            cobranca, erro_pix, meio = compra.pagar(pedido, request.POST, "ingressos", compra.pix_disponivel(),
                                                    obter_api_opcional(), agora, retorno)
            if erro_pix in ("indisponivel", "parcelas"):
                messages.error(request, "Pagamento indisponível no momento. Tente mais tarde." if erro_pix == "indisponivel"
                               else "Escolha o número de parcelas.")
                return redirect("pedidos:pagamento", numero=numero)
            if erro_pix is None:
                if cobranca.meio == "cartao" and cobranca.situacao == "criada" and cobranca.link_pagamento:
                    return redirect(cobranca.link_pagamento)
                return redirect("pedidos:pagamento", numero=numero)
            pedido.refresh_from_db()
            escolha = {"meio_escolhido": meio, "meio_erro": meio, "parcelas_escolhidas": compra.numero_parcelas(request.POST)}
        if acao == "simular" and simulacao_ligada():
            compra.simular_pagamento(pedido, agora)
            return redirect("pedidos:pedido", numero=numero)
    contexto = _contexto_pagamento(pedido, erro_pix) | escolha
    contexto["escolhas"], contexto["escolha_saiu"] = _remarcar(request, pedido.numero, contexto["escolhas"])
    contexto["retorno"] = bool(request.GET.get("retorno"))
    return render(request, "pedidos/pagamento.html", contexto)


def _escolhas_do_pedido(linhas):
    """Ingressos do pedido ainda sem cupom, para "Escolher os ingressos" (UX-017)."""
    return [{"pk": i.pk, "marcado": not i.sem_cupom,
             "rotulo": f"{n}º · {i.tipo_entrada.nome}" + (f" · {i.participante_nome}" if i.participante_nome else "")}
            for n, i in enumerate(linhas, 1)
            if i.preco_unitario and not any(u.situacao != "devolvido" for u in i.usos_cupom.all())]  # R$ 0,00 sem cupom


def _sugerir_cupons(pedido, linhas, cupons):
    """"Usar CÓDIGO neste ingresso" só nos ingressos em que o cupom vale (teste como comprador, 30/12/2026:
    o cupom de kit, só Inteira, era sugerido na Meia e recusado ao clicar)."""
    from cupons.models import Cupom

    agora = timezone.now()
    objetos = {c.codigo: c for c in Cupom.objects.filter(codigo__in=[codigo for codigo, _, _ in cupons])}
    for i in linhas:
        i.sugestoes = [] if i.desconto else [
            codigo for codigo, _, _ in cupons
            if codigo in objetos and not cart.motivo_do_cupom(objetos[codigo], i, pedido.comprador, agora)]


def _contexto_pagamento(pedido, erro_pix=None):
    cobranca = compra.cobranca_aberta(pedido)
    pode_cupom = compra.pode_mudar_cupom(pedido, timezone.now())
    qr = None
    if cobranca and cobranca.pix_copia_e_cola:
        qr = segno.make(cobranca.pix_copia_e_cola, error="m").svg_inline(scale=5, title="QR Code do Pix")
    linhas = _linhas(pedido)
    cupons = compra.cupons_do_pedido(pedido) if pode_cupom else []
    _sugerir_cupons(pedido, linhas, cupons)
    return compra.contexto_meios(pedido, "ingressos", compra.pix_disponivel()) | {
        "pedido": pedido, "linhas": linhas, "cobranca": cobranca, "qr": qr, "erro_pix": erro_pix,
        "meio_erro": cobranca.meio if cobranca else "", "acao_secundaria": "voltar", "rotulo_secundario": "Voltar",
        "simular": simulacao_ligada(), "passo": 3, "passos": _passos(pedido),
        "pode_cupom": pode_cupom, "cupons": cupons,
        "com_desconto": sum(1 for i in linhas if i.desconto),
        "escolhas": _escolhas_do_pedido(linhas) if pode_cupom else [],
        "url_situacao": reverse("pedidos:situacao", args=[pedido.numero]),
        "url_pagamento": reverse("pedidos:pagamento", args=[pedido.numero]),
    }


@login_required
def situacao(request, numero):
    """Fragmento do Pix consultado a cada 5 s; confirmado, leva ao pedido (HU-053)."""
    pedido = _pedido(request, numero)
    if pedido.situacao != Pedido.Situacao.AGUARDANDO_PAGAMENTO:
        resposta = HttpResponse(status=204)
        resposta["HX-Redirect"] = reverse("pedidos:pedido", args=[numero]) if pedido.situacao == Pedido.Situacao.CONFIRMADO \
            else reverse("pedidos:pagamento", args=[numero])
        return resposta
    contexto = _contexto_pagamento(pedido)
    cartao = contexto["cobranca"] and contexto["cobranca"].meio == "cartao"
    return render(request, "pedidos/_cartao.html" if cartao else "pedidos/_pix.html", contexto)


def _marcar_email(pedido, linhas):
    """E-mail do ingresso que falhou: a varredura tenta de novo sozinha a cada 5 min, até
    MAX_TENTATIVAS_EMAIL; a tela diz o que vai acontecer de fato (revisão de UX, 4ª rodada)."""
    falhou = dict(EnvioEmail.objects.filter(pedido=pedido, situacao=EnvioEmail.Situacao.FALHOU)
                  .values_list("ingresso_id", "tentativas"))
    for linha in linhas:
        ingresso = getattr(linha, "ingresso", None)
        linha.email_falhou = ingresso is not None and ingresso.pk in falhou
        linha.email_tentaremos = linha.email_falhou and falhou[ingresso.pk] < emissao.MAX_TENTATIVAS_EMAIL


@login_required
def pedido(request, numero):
    """B07: compra confirmada, ou a situação do pedido (HU-056, HU-120)."""
    p = _pedido(request, numero)
    if request.method == "POST" and request.POST.get("acao") == "refazer":
        if p.situacao == Pedido.Situacao.REEMBOLSADO:
            total, cabem = p.itens.filter(tipo="ingresso").count(), len(compra.cabem_agora(p))
            if compra.refazer(p):
                messages.success(request, f"{cabem} de {total} ingressos voltaram ao carrinho com os preços de agora: "
                                          "só há esses lugares. Confira e continue." if cabem < total
                                 else "Os ingressos voltaram ao carrinho com os preços de agora. Confira e continue.")
            else:
                messages.info(request, "Nenhum ingresso deste pedido tem lugar agora.")
                return redirect("inicio")
        elif compra.refazer(p):
            messages.success(request, "Os ingressos voltaram ao carrinho. Confira e continue.")
        return redirect("pedidos:carrinho")
    acao = request.POST.get("acao", "") if request.method == "POST" else ""
    if acao.startswith("reenviar-") and acao[9:].isdecimal():
        try:
            ing = pessoas.reenviar(p, int(acao[9:]))
        except pessoas.ReenvioRecusado as erro:
            messages.error(request, str(erro))
        else:
            messages.success(request, f"Ingresso de {ing.participante_nome} reenviado para {pessoas._mascarar(ing.participante_email)}.")
        if request.POST.get("voltar") == "meus":  # reenvio pelo menu ⋮ de Meus ingressos
            return redirect("pedidos:meus_ingressos")
        return redirect("pedidos:pedido", numero=numero)
    if p.situacao in compra.ABERTOS:
        return redirect("pedidos:pagamento" if p.situacao == Pedido.Situacao.AGUARDANDO_PAGAMENTO else "pedidos:participantes",
                        numero=numero)
    if p.situacao not in reembolsos.REEMBOLSAVEIS:
        return _encerrado(request, p)
    linhas = _linhas(p)
    _marcar_email(p, linhas)
    _marcar_reembolso(p, linhas)
    regras, agora = correcao.regras_do(p), timezone.now()
    for i in linhas:  # pedido por pessoa: e-mail mascarado, envio, 1ª abertura (HU-059) e correções (HU-061)
        pessoas.pessoa(i)
        correcao.marcar(i, regras, agora)
    ativas = [i for i in linhas if i.situacao == "ativo"]
    prontos = sum(1 for i in ativas if getattr(i, "ingresso", None) and i.ingresso.situacao in ("disponivel", "usado", "cancelado"))
    sessoes = {}
    for i in linhas:  # agrupado por sessão, na ordem da compra
        sessoes.setdefault(i.sessao_id, {"sessao": i.sessao, "itens": []})["itens"].append(i)
    from pagamentos.models import Cobranca

    paga = Cobranca.objects.filter(pedido=p, situacao=Cobranca.Situacao.PAGA).order_by("-pago_em").first()
    return render(request, "pedidos/confirmado.html", {
        "pedido": p, "linhas": ativas, "cobranca": paga, "grupos": list(sessoes.values()), "prontos": prontos,
        "emitindo": len(ativas) - prontos,
        "cancelavel": any(o.pode for o in reembolsos.opcoes(p, timezone.now())),
    })


@login_required
def corrigir(request, numero, ingresso):
    """Corrigir nome e e-mail do participante, para erro de digitação da mesma pessoa (HU-061)."""
    p = _pedido(request, numero)
    ing = get_object_or_404(Ingresso.objects.select_related("item__pedido", "sessao__evento_local__evento"),
                            pk=ingresso, item__pedido=p)
    regras = correcao.regras_do(p)
    motivo = correcao.bloqueio(ing, regras, timezone.now(), ing.item_id in reembolsos._em_reembolso(p))
    if motivo:
        messages.error(request, motivo)
        return redirect("pedidos:pedido", numero=numero)
    dados, erros = {"nome": ing.participante_nome, "email": ing.participante_email}, {}
    if request.method == "POST":
        dados = correcao.ler(request.POST)
        try:
            feita, erros = correcao.corrigir(p, ing.pk, request.user, dados)
        except correcao.CorrecaoRecusada as erro:
            messages.error(request, str(erro))
            return redirect("pedidos:pedido", numero=numero)
        if feita:
            if feita.email_antes.lower() != feita.email_depois:
                messages.success(request, f"Dados corrigidos. O ingresso foi enviado para {pessoas._mascarar(feita.email_depois)}; "
                                          "o link enviado antes deixou de abrir.")
            else:
                messages.success(request, f"Dados corrigidos. O ingresso com o nome novo foi enviado para "
                                          f"{pessoas._mascarar(feita.email_depois)}.")
            return redirect("pedidos:pedido", numero=numero)
    fuso = ing.sessao.evento.fuso_horario
    return render(request, "pedidos/corrigir.html", {
        "pedido": p, "ing": ing, "dados": dados, "erros": erros, "restantes": correcao.restantes(ing, regras),
        "ate": datas.exibir(correcao.prazo(ing, regras), fuso), "historico": correcao.historico(ing),
    })


def _marcar_reembolso(pedido, linhas):
    """Marca nas linhas o cancelamento pedido (em análise) e o que já pode ser cancelado (HU-063)."""
    abertos = reembolsos._em_reembolso(pedido)
    podem = {o.item.pk for o in reembolsos.opcoes(pedido, timezone.now()) if o.pode}
    for i in linhas:
        i.em_reembolso = i.pk in abertos
        i.cancelavel = i.pk in podem


@login_required
def meus_ingressos(request):
    """B08: ingressos do comprador por evento e sessão (HU-060). Pedidos ainda em andamento ficam no
    alto; as sessões futuras vêm primeiro, da mais próxima, e as passadas ficam recolhidas (revisão de UX, lote 4)."""
    agora = timezone.now()
    api = obter_api_opcional()
    andamento, grupos = [], {}
    # Lotes de cortesia das entidades (HU-193) ficam no painel, não nos ingressos de quem emitiu.
    for p in Pedido.objects.filter(comprador=request.user, tipo=Pedido.Tipo.INGRESSOS, lote_cortesia__isnull=True).exclude(
            situacao=Pedido.Situacao.CANCELADO).order_by("-criado_em")[:50]:
        compra.atualizar(p, agora, api)
        if p.situacao == Pedido.Situacao.EXPIRADO:
            continue
        linhas = _linhas(p)
        if p.situacao in (Pedido.Situacao.RESERVADO, Pedido.Situacao.AGUARDANDO_PAGAMENTO):
            andamento.append((p, linhas))
            continue
        _marcar_email(p, linhas)
        _marcar_reembolso(p, linhas)
        for linha in linhas:
            g = grupos.setdefault(linha.sessao_id, {"sessao": linha.sessao, "itens": []})
            g["itens"].append(linha)
    # Ingressos que outras pessoas compraram para o e-mail confirmado desta conta (HU-067).
    for ing in pessoas.em_meu_nome(request.user).select_related(
            "item__pedido__comprador", "item__tipo_entrada", "sessao__evento_local__evento", "sessao__evento_local__local"):
        linha = ing.item
        linha.de_outro, linha.comprado_por = True, pessoas.primeiro_nome(linha.pedido.comprador.nome)
        grupos.setdefault(linha.sessao_id, {"sessao": ing.sessao, "itens": []})["itens"].append(linha)
    for g in grupos.values():
        g["itens"].sort(key=lambda i: (i.pedido.criado_em, i.pk))
        _cartao_da_sessao(g)
        for i in g["itens"]:
            pessoas.pessoa(i)  # i.reenviavel: o mesmo critério do detalhe do pedido
    futuras = sorted((g for g in grupos.values() if g["sessao"].inicio >= agora), key=lambda g: g["sessao"].inicio)
    passadas = sorted((g for g in grupos.values() if g["sessao"].inicio < agora), key=lambda g: g["sessao"].inicio, reverse=True)
    # Carteira (revisão do usuário, 30/12/2026): Próximos, Histórico e Cancelados em abas; só a próxima sessão aberta.
    abas = {
        "proximos": [g for g in futuras if g["ativos"]],
        "historico": [g for g in passadas if g["ativos"]],
        "cancelados": [g for g in futuras + passadas if g["cancelados"]],
    }
    aba = request.GET.get("aba") if request.GET.get("aba") in abas else "proximos"
    return render(request, "pedidos/meus_ingressos.html", {
        "andamento": andamento, "aba": aba, "sessoes": abas[aba],
        "n_proximos": sum(len(g["ativos"]) for g in abas["proximos"]),
        "n_historico": sum(len(g["ativos"]) for g in abas["historico"]),
        "n_cancelados": sum(len(g["cancelados"]) for g in abas["cancelados"]),
        "confirmar_email": pessoas.aguardando_confirmacao(request.user),
    })


def _cartao_da_sessao(g):
    """Data em destaque, válidos e cancelados e um código curto quando nome e tipo se repetem na sessão."""
    inicio = timezone.localtime(g["sessao"].inicio)
    g["dia"], g["mes"], g["ano"] = f"{inicio.day:02d}", MESES[inicio.month - 1], inicio.year
    g["hora"] = f"{inicio.hour}h{inicio.minute:02d}" if inicio.minute else f"{inicio.hour}h"
    g["ativos"] = [i for i in g["itens"] if not _cancelado(i)]
    g["cancelados"] = [i for i in g["itens"] if _cancelado(i)]
    for lista in (g["ativos"], g["cancelados"]):
        vezes = Counter(((i.participante_nome or "").casefold(), i.tipo_entrada_id) for i in lista)
        for i in lista:
            ing = getattr(i, "ingresso", None)
            repetido = vezes[((i.participante_nome or "").casefold(), i.tipo_entrada_id)] > 1
            i.identificador = ing.codigo_curto[-4:] if repetido and ing is not None else ""


def _cancelado(linha):
    """Ingresso que não vale mais: reembolsado ou cancelado."""
    ing = getattr(linha, "ingresso", None)
    return linha.situacao == "reembolsado" or (ing is not None and ing.situacao == "cancelado")


def _ingresso(request, codigo):
    """O comprador logado, o participante logado com o e-mail confirmado (HU-067) ou quem tem o link do e-mail (HU-056)."""
    ingresso = Ingresso.objects.select_related(
        "item__pedido__comprador", "item__tipo_entrada", "sessao__evento_local__evento", "sessao__evento_local__local",
    ).filter(codigo_curto=codigo).first()
    if ingresso is None:
        raise Http404
    chave = request.GET.get("a", "")
    dono = request.user.is_authenticated and ingresso.item.pedido.comprador_id == request.user.pk
    participante = pessoas.e_participante(request.user, ingresso)
    pelo_link = emissao.acesso_valido(ingresso, chave)
    if not dono and not participante and not pelo_link:
        if not request.user.is_authenticated:
            return None, chave, False
        raise Http404
    # 1ª abertura pelo participante: pelo link do e-mail ou pela própria conta; a do comprador não conta (HU-059).
    if participante or (pelo_link and not dono):
        pessoas.registrar_abertura(ingresso)
    return ingresso, chave, dono


def ingresso(request, codigo):
    """B09: Ingresso para entrada, com o QR grande, a situação em texto e "1 de 3" (HU-056)."""
    ing, chave, dono = _ingresso(request, codigo)
    if ing is None:
        return redirect(f"{reverse('login')}?{urlencode({'next': request.get_full_path()})}")
    # Navegação entre os ingressos do comprador na mesma sessão, na ordem de Meus ingressos: a família apresenta
    # todos na portaria passando de um para o outro (revisão do usuário, 30/12/2026). Cancelados ficam de fora.
    irmaos = list(Ingresso.objects.filter(
        item__pedido__comprador_id=ing.item.pedido.comprador_id, sessao=ing.sessao, item__situacao="ativo",
        item__pedido__situacao__in=pessoas.PAGOS, item__pedido__tipo=Pedido.Tipo.INGRESSOS, item__pedido__lote_cortesia__isnull=True,
    ).exclude(situacao=Ingresso.Situacao.CANCELADO).order_by("item__pedido__criado_em", "item_id")
        .values_list("codigo_curto", flat=True)) if dono else []
    if ing.codigo_curto not in irmaos:
        irmaos = [ing.codigo_curto]
    pos = irmaos.index(ing.codigo_curto)
    qr = segno.make(ing.qr_token, error="q").svg_inline(scale=8, border=2, title="QR Code do ingresso", omitsize=True) \
        if emissao.mostra_qr(ing) else None
    from incentivo.servicos import divulgacao

    return render(request, "pedidos/ingresso.html", {
        "ing": ing, "d": emissao.detalhes(ing), "situacao": emissao.situacao_texto(ing), "qr": qr, "chave": chave,
        "posicao": pos + 1, "total": len(irmaos), "anterior": irmaos[pos - 1] if pos else None,
        "proximo": irmaos[pos + 1] if pos + 1 < len(irmaos) else None, "dono": dono,
        "comprado_por": "" if dono else pessoas.primeiro_nome(ing.item.pedido.comprador.nome),
        "na_conta": request.user.is_authenticated, "incentivo": divulgacao(ing.sessao.evento, "ingresso"),
    })


def ingresso_pdf(request, codigo):
    """Baixar PDF: o mesmo conteúdo da tela, para imprimir ou abrir sem internet (HU-056)."""
    ing, _, _ = _ingresso(request, codigo)
    if ing is None:
        return redirect(f"{reverse('login')}?{urlencode({'next': request.get_full_path()})}")
    if ing.situacao in (Ingresso.Situacao.EMITINDO, Ingresso.Situacao.FALHA_EMISSAO):
        raise Http404
    resposta = HttpResponse(emissao.pdf(ing), content_type="application/pdf")
    resposta["Content-Disposition"] = f'attachment; filename="ingresso-{ing.codigo_curto}.pdf"'
    resposta["Cache-Control"] = "private, no-store"
    return resposta


def ingresso_carteira(request, codigo):
    """Apple Wallet (HU-064): o .pkpass assinado, com o mesmo acesso do ingresso."""
    ing, _, _ = _ingresso(request, codigo)
    if ing is None:
        return redirect(f"{reverse('login')}?{urlencode({'next': request.get_full_path()})}")
    cfg = carteira.config()
    if not carteira.disponivel(ing, cfg)["apple"]:
        raise Http404
    resposta = HttpResponse(carteira.pkpass(ing, cfg), content_type="application/vnd.apple.pkpass")
    resposta["Content-Disposition"] = f'attachment; filename="ingresso-{ing.codigo_curto}.pkpass"'
    resposta["Cache-Control"] = "private, no-store"
    return resposta


def agenda_sessao(request, pk):
    """Convite .ics da sessão (HU-045): público, como a página do evento; sem dados do pedido."""
    St = Evento.Status
    sessao = get_object_or_404(Sessao.objects.select_related("evento_local__evento", "evento_local__local"), pk=pk,
                               evento_local__evento__publicado_em__isnull=False,
                               evento_local__evento__status__in=[St.PUBLICADO, St.VENDAS_ENCERRADAS, St.REALIZADO, St.CANCELADO])
    cancelar = not sessao.ativa or sessao.evento.status == St.CANCELADO
    resposta = HttpResponse(agenda.ics([sessao], cancelar=cancelar), content_type="text/calendar; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="{sessao.evento.slug}-{sessao.pk}.ics"'
    return resposta


@login_required
def cancelar(request, numero):
    """B11: o comprador cancela ingressos ou o kit e pede o reembolso (HU-063).

    Sem JavaScript, em dois passos: escolher os ingressos e revisar (automático ou em
    análise, valor que volta), depois confirmar com o motivo opcional.
    """
    p = get_object_or_404(Pedido, numero=numero, comprador=request.user)
    eh_kit = p.tipo == Pedido.Tipo.KITS
    volta = "pedidos:meus_kits" if eh_kit else "pedidos:meus_ingressos"
    if p.situacao not in reembolsos.REEMBOLSAVEIS or p.origem == Pedido.Origem.SEM_COBRANCA:
        messages.error(request, "Este pedido não pode ser cancelado por aqui.")
        return redirect(volta)
    agora = timezone.now()
    opcoes = reembolsos.opcoes(p, agora)
    regras = reembolsos.regras(p)
    contexto = {"pedido": p, "opcoes": opcoes, "regras": regras, "eh_kit": eh_kit, "volta": volta,
                "marcados": {int(x) for x in request.GET.getlist("item") if x.isdecimal()}, "erro": ""}
    if not any(o.pode for o in opcoes):
        contexto["erro"] = ("Não há ingressos que possam ser cancelados neste pedido." if not eh_kit
                            else "Este kit não pode ser cancelado: algum cupom já foi usado ou o cancelamento já foi pedido.")
    if request.method == "POST":
        ids = request.POST.getlist("item")
        contexto["marcados"] = {int(x) for x in ids if x.isdecimal()}
        try:
            if request.POST.get("acao") == "confirmar":
                r = reembolsos.solicitar(p, ids, request.user, request.POST.get("motivo", ""), agora)
                r.refresh_from_db()  # a devolução do Pix roda logo depois do commit
                messages.success(request, _mensagem_cancelamento(r))
                return redirect(volta)
            escolhidos = reembolsos._selecionar(p, ids, agora)
            contexto["avaliacao"] = reembolsos.avaliar(p, escolhidos, agora, regras)
            contexto["motivo"] = request.POST.get("motivo", "")
        except reembolsos.ReembolsoRecusado as erro:
            contexto["erro"] = str(erro)
    return render(request, "pedidos/cancelar.html", contexto)


def _mensagem_cancelamento(r):
    valor = reembolsos.brl(r.valor)
    S = r.Situacao
    if r.situacao == S.SOLICITADO:
        return "Pedido de cancelamento enviado para a análise da produtora. Você recebe a resposta por e-mail."
    if r.situacao == S.CONCLUIDO:
        return f"Cancelamento feito. {valor} devolvidos." if r.valor else "Cancelamento feito. Os lugares voltaram para a venda."
    if r.situacao == S.FAZER_NO_BANCO:
        return f"Cancelamento feito. O estorno de {valor} no cartão é feito pela produtora; você recebe um e-mail quando concluir."
    return f"Cancelamento feito. A devolução de {valor} no Pix está em andamento; você recebe um e-mail quando concluir."
