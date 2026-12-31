"""K01 Kits do evento (aba do painel), K02 Novo/Editar kit, K03 Definir desconto e emitir sem cobrança."""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from contas.permissoes import exige, pode
from cupons.models import Cupom
from eventos.models import Evento
from eventos.views import _acao_com_alvo, _evento, _topo_painel
from ingressos.servicos import ler_dinheiro

from . import regerar as rg
from . import servicos as sv
from .models import ItemKit, Kit


def _do_painel(request, pk):
    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        raise Http404
    return evento


def _kit(evento, kit_id):
    return get_object_or_404(Kit.objects.filter(evento=evento, ativo=True), pk=kit_id)


@exige("participantes")
def lista(request, pk):
    """K01: kits do evento, com vendidos, valor pago, usos por item e descontos pendentes (HU-167)."""
    if _evento(request, pk).status == Evento.Status.RASCUNHO:  # aba do painel: rascunho volta à revisão
        return redirect("eventos:revisar", pk)
    evento = _do_painel(request, pk)
    agora = timezone.now()
    url = reverse("eventos:kits", args=[evento.pk])
    if request.method == "POST":
        if not pode(request.user, "cupons_kits"):
            raise PermissionDenied
        acao, alvo = _acao_com_alvo(request.POST.get("acao", ""))
        if acao == "regerar" and alvo:
            cupom = get_object_or_404(Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.KIT), pk=alvo)
            try:
                novo = rg.regerar(cupom.pk, request.POST.get("motivo", ""), request.user)
            except rg.RegeracaoRecusada as erro:
                messages.error(request, str(erro))
                return redirect(f"{url}?cupom={cupom.codigo}&regerar=1#busca-cupom")
            messages.success(request, f"{cupom.codigo} finalizado. Código novo {novo.codigo} enviado ao titular por e-mail.")
            return redirect(f"{url}?cupom={novo.codigo}#busca-cupom")
        if alvo and acao in ("pausar", "retomar", "duplicar"):
            kit = _kit(evento, alvo)
            if acao == "duplicar":
                copia = sv.duplicar(kit, request.user)
                messages.success(request, f"{copia.nome} criado, pausado. Ajuste e retome a venda.")
                return redirect("eventos:kit_editar", pk=evento.pk, kit=copia.pk)
            sv.pausar(kit, acao == "pausar", request.user)
            messages.success(request, f"{kit.nome} {'pausado' if acao == 'pausar' else 'retomado'}.")
        return redirect(url)
    inteira = sv.preco_inteira(evento)
    linhas = [sv.linha(k, agora, inteira) for k in sv.do_evento(evento)]
    filtro = request.GET.get("situacao", "")
    contagem = {"todas": len(linhas), "a_venda": sum(li["a_venda"] for li in linhas),
                "fechada": sum(not li["a_venda"] for li in linhas), "pendente": sum(bool(li["pendentes"]) for li in linhas)}
    mostradas = [li for li in linhas if filtro not in ("a_venda", "fechada", "pendente") or (
        (filtro == "a_venda" and li["a_venda"]) or (filtro == "fechada" and not li["a_venda"])
        or (filtro == "pendente" and li["pendentes"]))]
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    busca = request.GET.get("cupom", "").strip()
    achado = rg.buscar(evento, busca) if busca else None
    return render(request, "kits/lista.html", {
        "busca": busca, "achado": rg.ficha(achado) if achado else None,
        "confirmar": bool(achado) and request.GET.get("regerar") == "1" and pode(request.user, "cupons_kits"),
        **topo, "linhas": mostradas, "total": len(linhas), "filtro": filtro, "contagem": contagem,
        "resumo": sv.resumo(evento, linhas), "inteira": sv.brl(inteira) if inteira is not None else None,
        "pode_gerir": pode(request.user, "cupons_kits"), "aba": "kits",
        "ingressos_abertos": sv.venda_ingressos_aberta(evento, agora),
    })


@exige("cupons_kits")
def editar(request, pk, kit=None):
    """K02: novo kit ou editar. Com vendas, só o nome muda."""
    evento = _do_painel(request, pk)
    kit = _kit(evento, kit) if kit else None
    agora = timezone.now()
    com_vendas = kit is not None and sv.tem_vendas(kit)
    f = sv.formulario_do_kit(kit) if kit else sv.Formulario()
    erros, revisao = {}, None
    titular = request.GET.get("titular", "").strip()[:80]
    if kit and request.GET.get("formato") == "csv":  # vendas do kit em CSV, com o filtro da tela (HU-167)
        conteudo = sv.csv_vendas(kit, sv.vendas(kit, titular), evento.fuso_horario)
        resposta = HttpResponse(conteudo, content_type="text/csv; charset=utf-8")
        resposta["Content-Disposition"] = f'attachment; filename="vendas-kit-{kit.pk}.csv"'
        return resposta
    if request.method == "POST" and kit and request.POST.get("acao", "").startswith("reenviar-"):
        # Reenviar o e-mail dos cupons ao titular (HU-167, HU-175): chave nova, o histórico fica no log de e-mails.
        _, alvo = _acao_com_alvo(request.POST["acao"])
        venda = next((v for v in sv.vendas(kit) if v["pedido"].pk == alvo and v["reenviar"]), None)
        if venda is None:
            raise Http404
        if sv.enviar_cupons(venda["pedido"].pk, reenvio=timezone.now().strftime("%Y%m%d%H%M%S")):
            messages.success(request, f"E-mail dos cupons do pedido #{venda['pedido'].numero} reenviado ao titular.")
        else:
            messages.error(request, f"Não foi possível reenviar o e-mail do pedido #{venda['pedido'].numero}. "
                                    "Tente de novo em alguns minutos.")
        return redirect(reverse("eventos:kit_editar", args=[evento.pk, kit.pk]) + "#vendas-kit")
    foco = removido = None
    if request.method == "POST":
        acao, alvo = _acao_com_alvo(request.POST.get("acao", ""))
        f = sv.formulario_do_post(request.POST)
        if com_vendas:
            f = sv.formulario_do_kit(kit)
            f.nome = request.POST.get("nome", "").strip()[:120]
            if acao in ("revisar", "salvar"):
                _, erros = sv.validar(evento, f, agora, kit)
                if not erros:
                    sv.salvar(evento, f.nome, request.user, kit)
                    messages.success(request, f"Nome do kit salvo: {f.nome}.")
                    return redirect("eventos:kits", pk=evento.pk)
        elif acao == "adicionar":
            f.itens.append(sv.ItemForm())
            foco = len(f.itens) - 1  # 3.2ª revisão: o foco vai ao cupom novo, sem voltar ao topo
        elif acao == "remover" and alvo is not None and len(f.itens) > 1:
            pos = min(alvo, len(f.itens) - 1)
            item = f.itens.pop(pos)
            # Desfazer: o cupom removido segue em campos ocultos até o próximo envio.
            removido = {"pos": pos, "n": pos + 1, "usos": "" if item.ilimitado else item.usos, "tipo": item.tipo,
                        "valor": item.valor}
            foco = min(pos, len(f.itens) - 1)
        elif acao == "desfazer" and len(f.itens) < 10:
            pos = request.POST.get("desfazer-pos", "")
            pos = min(int(pos), len(f.itens)) if pos.isdecimal() else len(f.itens)
            usos = request.POST.get("desfazer-usos", "").strip()
            f.itens.insert(pos, sv.ItemForm(usos=usos, ilimitado=sv._sem_limite(usos),
                                            tipo=request.POST.get("desfazer-tipo", "percentual"),
                                            valor=request.POST.get("desfazer-valor", "").strip()))
            foco = pos
        elif acao in ("revisar", "salvar"):
            valido, erros = sv.validar(evento, f, agora, kit)
            if valido and acao == "salvar":
                novo = sv.salvar(evento, valido, request.user, kit)
                # A mensagem diz o período escolhido; antes dizia sempre "segue a venda do evento" (ensaio piloto).
                messages.success(request, f"{novo.nome} salvo. Venda do kit: {sv.texto_venda(f).lower()}"
                                          f"{' (pausado)' if novo.pausado else ''}.")
                return redirect("eventos:kits", pk=evento.pk)
            if valido:
                revisao = valido
    resumo = sv.resumo_formulario(evento, f, agora)
    if not erros:  # prévias por item mesmo sem revisar; nada de prévia com valor que a revisão recusaria
        for n, item in enumerate(f.itens, 1):
            if n in resumo["cupons_com_problema"]:
                item.previa = ""
                continue
            valor = ler_dinheiro(item.valor) if item.tipo != "a_definir" else None
            item.previa = item.previa or sv.previa_item(item.tipo, valor, sv.preco_inteira(evento))
    if request.method == "POST" and request.headers.get("HX-Request") and acao == "resumo":
        # Ao digitar: só a coluna do resumo e a prévia de cada cupom, com a mesma conta da página; nada é gravado.
        return render(request, "kits/_resumo.html", {"resumo": resumo, "oob": True, "itens": f.itens})
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    return render(request, "kits/form.html", {
        **topo, "kit": kit, "f": f, "erros": erros, "revisao": revisao, "resumo": resumo, "com_vendas": com_vendas,
        "tipos": sv.TIPOS,
        "vendas": sv.vendas(kit, titular) if kit else [], "titular": titular, "foco": foco, "removido": removido,
        "total_vendas": len(sv.vendas(kit)) if kit and titular else None, "sessoes_evento": topo["ocupacao_todas"],
    })


@exige("cupons_kits")
def definir(request, pk, kit, item):
    """K03: definir o desconto que ficou a definir (HU-162)."""
    evento = _do_painel(request, pk)
    kit = _kit(evento, kit)
    item = get_object_or_404(ItemKit, kit=kit, pk=item)
    if item.tipo_desconto != "a_definir":
        messages.info(request, "O desconto deste cupom já foi definido.")
        return redirect("eventos:kits", pk=evento.pk)
    agora = timezone.now()
    escolha, erro = request.POST.get("valor", "") or request.POST.get("outro", ""), ""
    valor = None
    if request.method == "POST":
        valor = ler_dinheiro(escolha)
        if valor is None or not (0 < valor <= 100) or valor != valor.to_integral_value():
            erro, valor = "Escolha um percentual inteiro de 1 a 100.", None
        elif request.POST.get("confirmar") == "1":
            try:
                n = sv.definir_desconto(item, valor, request.user)
            except sv.KitRecusado as e:
                messages.error(request, str(e))
            else:
                messages.success(request, f"Desconto definido: {sv._pct(valor)} em {n} cupons do {kit.nome}. "
                                          "Os titulares foram avisados por e-mail.")
            return redirect("eventos:kits", pk=evento.pk)
    op = sv.opcoes_definir(item, agora)
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    return render(request, "kits/definir.html", {
        **topo, "kit": kit, "item": item, "op": op, "valor": valor, "erro": erro, "escolha": escolha,
        "texto_valor": sv._pct(valor) if valor else "", "previa": sv.previa_item("percentual", valor, op["inteira"]),
        "rapidas": [10, 15, 20, 25], "outros": [i for i in kit.itens.all() if i.pk != item.pk],
    })


@exige("cupons_kits")
def emitir(request, pk, kit):
    """Emitir o kit sem cobrança para a conta de um comprador (HU-035, HU-163)."""
    evento = _do_painel(request, pk)
    kit = _kit(evento, kit)
    agora = timezone.now()
    email, erro, titular = request.POST.get("email", "").strip()[:254], "", None
    if request.method == "POST":
        titular = sv.conta_do_comprador(email)
        if titular is None:
            erro = ("Não há conta de comprador com este e-mail. Peça para a pessoa criar a conta "
                    "(Entrar › Criar conta) e tente de novo.")
        elif request.POST.get("confirmar") == "1":
            try:
                pedido, cupons, enviado = sv.emitir_sem_cobranca(kit, titular, request.user, agora)
            except sv.KitRecusado as e:
                messages.error(request, str(e))
            else:
                texto = f"{kit.nome} emitido sem cobrança para {titular.nome} (pedido #{pedido.numero}): " + \
                        ", ".join(c.codigo for c in cupons) + "."
                (messages.success if enviado else messages.warning)(
                    request, texto + ("" if enviado else " O e-mail não foi enviado agora; o worker tenta de novo."))
            return redirect("eventos:kits", pk=evento.pk)
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    return render(request, "kits/emitir.html", {
        **topo, "kit": kit, "email": email, "erro": erro, "titular": titular, "composicao": sv.composicao(kit),
        "restam": kit.quantidade_disponivel - kit.ocupados,
    })
