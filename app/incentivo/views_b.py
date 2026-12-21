"""Telas do lote B do incentivo: entidades e lotes de cortesia (HU-193), relatório de democratização
(HU-195) e ações formativas (HU-196). Funcionam sem JavaScript."""
from django.contrib import messages
from django.core.files.storage import default_storage
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from comum import cnpj, datas
from comum.models import normalizar
from contas.permissoes import exige
from eventos import publicacao
from eventos.models import Sessao
from eventos.views import _evento, _topo_painel

from . import acoes as ac
from . import entidades as ent
from . import relatorio as rel
from . import servicos as sv
from .models import AcaoFormativa, Entidade, LoteCortesia, MedidaAcesso

SITUACOES = [("ativas", "Ativas"), ("inativas", "Inativas"), ("todas", "Todas")]


def _anexo(conteudo, tipo, nome):
    resposta = HttpResponse(conteudo, content_type=tipo)
    resposta["Content-Disposition"] = f'attachment; filename="{nome}"'
    return resposta


def _contexto_evento(request, ev, agora, aba_incentivo):
    return {**_topo_painel(request, ev, agora), "aba": "incentivo", "sub": aba_incentivo, "inc": sv.incentivo_de(ev)}


def _sessoes(ev):
    return list(Sessao.objects.filter(evento_local__evento=ev, ativa=True).select_related("evento_local__local").order_by("inicio"))


# --- Entidades (HU-193) ---

@exige("eventos")
def entidades(request):
    situacao = request.GET.get("situacao", "ativas")
    situacao = situacao if situacao in dict(SITUACOES) else "ativas"
    q = request.GET.get("q", "").strip()
    qs = Entidade.objects.order_by("nome")
    if situacao != "todas":
        qs = qs.filter(ativo=situacao == "ativas")
    if q:
        filtro = Q(nome_normalizado__contains=normalizar(q)) | Q(responsavel__icontains=q)
        documento = cnpj.normalizar(q)
        if len(documento) == 14:
            filtro |= Q(cnpj=documento)
        qs = qs.filter(filtro)
    return render(request, "incentivo/entidades.html", {
        "entidades": qs, "q": q, "situacao": situacao, "situacoes": SITUACOES, "menu": "entidades",
    })


@exige("eventos")
def entidade(request, pk=None):
    obj = get_object_or_404(Entidade, pk=pk) if pk else None
    d, erros, foco = ent.dados_de(obj), {}, ""
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao in ("inativar", "ativar") and obj:
            obj.ativo = acao == "ativar"
            obj.save(update_fields=["ativo", "atualizado_em"])
            messages.success(request, f"Entidade “{obj.nome}” {'ativada' if obj.ativo else 'inativada'}.")
            return redirect("incentivo:entidades")
        d = ent.ler(request.POST)
        if acao == "buscar-cnpj":
            d, erro, aviso = ent.preencher_pelo_cnpj(d)
            if erro:
                erros["cnpj"], foco = erro, "cnpj"
            if aviso:
                messages.info(request, aviso)
            foco = foco or "responsavel"
        else:
            erros = ent.validar(d, obj)
            if not erros:
                salvo = ent.salvar(d, request.user, obj)
                messages.success(request, f"Entidade “{salvo.nome}” salva.")
                return redirect("incentivo:entidades")
    return render(request, "incentivo/entidade.html", {"entidade": obj, "d": d, "erros": erros, "foco": foco,
                                                       "tipos": Entidade.Tipo.choices, "menu": "entidades"})


# --- Lotes de cortesia (HU-193) ---

@exige("eventos")
def lotes(request, pk):
    ev = _evento(request, pk)
    agora = timezone.now()
    inc = sv.incentivo_de(ev)
    if inc is None:
        return redirect("incentivo:evento", pk=ev.pk)
    cotas = inc.regra_copia["cotas"]
    sessoes = _sessoes(ev)
    origem = LoteCortesia.objects.filter(pk=request.GET.get("redistribuir") or 0, evento=ev).first() \
        if (request.GET.get("redistribuir") or "").isdecimal() else None
    dados = {"entidade": "", "sessao": "", "quantidade": str(origem.liberados) if origem else "",
             "cota": origem.cota if origem else next((c["chave"] for c in cotas if c["chave"] == "social"), ""),
             "redistribuir": str(origem.pk) if origem else ""}
    erros = {}
    if request.method == "POST":
        leitura = ent.ler_lote(ev, request.POST, cotas, sessoes)
        dados, erros = {k: v for k, v in leitura.dados.items() if k != "origem"}, leitura.erros
        if not erros:
            try:
                lote = ent.gerar(ev, leitura, request.user, agora)
            except ent.LoteRecusado as erro:
                messages.error(request, str(erro))
            else:
                messages.success(request, f"Lote de {lote.quantidade} cortesias para {lote.entidade.nome} emitido.")
                return redirect("incentivo:lote", pk=lote.pk)
    linhas = [{"lote": lote, **ent.numeros(lote)} for lote in
              LoteCortesia.objects.filter(evento=ev)
              .select_related("entidade", "sessao", "redistribuido_de__entidade", "evento__incentivo")]
    return render(request, "incentivo/lotes.html", {
        **_contexto_evento(request, ev, agora, "lotes"), "linhas": linhas, "dados": dados, "erros": erros, "cotas": cotas,
        "todas_sessoes": sessoes, "entidades": Entidade.objects.filter(ativo=True).order_by("nome"), "origem": origem,
    })


@exige("eventos")
def lote(request, pk):
    obj = get_object_or_404(LoteCortesia.objects.select_related("entidade", "sessao", "evento__incentivo"), pk=pk)
    ev = _evento(request, obj.evento_id)
    agora = timezone.now()
    confirmar = ""
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao in ("liberar", "cancelar") and obj.situacao == LoteCortesia.Situacao.ATIVO:
            if request.POST.get("confirmar") != "1":
                confirmar = acao
            else:
                n = ent.liberar_nao_usados(obj, request.user, cancelar=acao == "cancelar")
                messages.success(request, ("Lote cancelado. " if acao == "cancelar" else "")
                                 + f"{n} ingresso{'s' if n != 1 else ''} sem uso liberado{'s' if n != 1 else ''} para redistribuir.")
                return redirect("incentivo:lote", pk=obj.pk)
    baixar = request.GET.get("baixar")
    if baixar == "comprovante":
        publicacao.auditar(request.user, "incentivo.lote_comprovante", ev, {"lote": obj.pk})
        return _anexo(ent.comprovante_pdf(obj, agora), "application/pdf", f"comprovante-lote-{obj.pk}.pdf")
    if baixar == "ingressos":
        publicacao.auditar(request.user, "incentivo.lote_pdf", ev, {"lote": obj.pk})
        return _anexo(ent.pdf_ingressos(obj), "application/pdf", f"ingressos-lote-{obj.pk}.pdf")
    obj.refresh_from_db()
    return render(request, "incentivo/lote.html", {
        **_contexto_evento(request, ev, agora, "lotes"), "lote": obj, "n": ent.numeros(obj), "ingressos": ent.ingressos(obj),
        "link_entidade": ent.link(obj), "confirmar": confirmar, "resgatado": ent.resgatado,
    })


@require_http_methods(["GET", "POST"])
def lote_publico(request, chave):
    """Página da entidade (sem login): ingressos do lote, PDF e nomes dos beneficiários."""
    obj = ent.lote_do_link(chave)
    if obj is None:
        raise Http404
    if request.GET.get("pdf") == "1":
        return _anexo(ent.pdf_ingressos(obj), "application/pdf", f"ingressos-{obj.entidade.nome_normalizado[:30]}.pdf")
    if request.method == "POST":
        n = ent.nomear(obj, request.POST)
        messages.success(request, f"{n} nome{'s' if n != 1 else ''} salvo{'s' if n != 1 else ''}." if n else "Nada mudou.")
        return redirect("incentivo_pub:lote", chave=chave)
    from pedidos import emissao

    linhas = [{"ing": i, "link": emissao.link_acesso(i), "nome": i.participante_nome if ent.resgatado(i) else ""}
              for i in ent.ingressos(obj).exclude(situacao="cancelado")]
    return render(request, "incentivo/lote_publico.html", {
        "lote": obj, "linhas": linhas, "sessao": datas.exibir(obj.sessao.inicio, obj.evento.fuso_horario)})


# --- Relatório de democratização (HU-195) ---

@exige("eventos")
def relatorio(request, pk):
    ev = _evento(request, pk)
    agora = timezone.now()
    inc = sv.incentivo_de(ev)
    if inc is None:
        return redirect("incentivo:evento", pk=ev.pk)
    erros, medida = {}, {"tipo": "acessibilidade", "descricao": "", "sessao": ""}
    sessoes = _sessoes(ev)
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao == "medida":
            medida = {k: request.POST.get(k, "").strip() for k in ("tipo", "descricao", "sessao")}
            foto = request.FILES.get("foto")
            if medida["tipo"] not in MedidaAcesso.Tipo.values:
                erros["tipo"] = "Escolha o tipo"
            if not medida["descricao"]:
                erros["descricao"] = "Descreva a medida"
            if erro := rel.validar_foto(foto):
                erros["foto"] = erro
            sessao = next((s for s in sessoes if str(s.pk) == medida["sessao"]), None)
            if not erros:
                m = MedidaAcesso.objects.create(evento=ev, tipo=medida["tipo"], descricao=medida["descricao"][:300], sessao=sessao,
                                                **({"foto": foto} if foto else {}))
                publicacao.auditar(request.user, "incentivo.medida_criar", ev, {"medida": m.pk, "tipo": m.tipo})
                messages.success(request, "Medida registrada.")
                return redirect("incentivo:relatorio", pk=ev.pk)
        elif acao.startswith("remover-") and acao[8:].isdecimal():
            m = get_object_or_404(MedidaAcesso, pk=acao[8:], evento=ev)
            if m.foto:
                m.foto.delete(save=False)
            m.delete()
            publicacao.auditar(request.user, "incentivo.medida_remover", ev, {"medida": int(acao[8:])})
            messages.success(request, "Medida removida.")
            return redirect("incentivo:relatorio", pk=ev.pk)
        elif acao == "avisos":
            dias = rel.ler_avisos(request.POST.get("avisos_prazo", ""))
            if dias is None:
                erros["avisos_prazo"] = "Informe os dias separados por vírgula, de 1 a 120 (ex.: 15, 5)"
            else:
                inc.avisos_prazo = ", ".join(str(d) for d in dias)
                inc.save(update_fields=["avisos_prazo", "atualizado_em"])
                messages.success(request, "Avisos do prazo salvos.")
                return redirect("incentivo:relatorio", pk=ev.pk)
    r = rel.montar(ev, agora)
    formato = request.GET.get("exportar")
    if formato in ("pdf", "csv"):
        publicacao.auditar(request.user, "incentivo.relatorio_exportar", ev, {"formato": formato})
        if formato == "csv":
            return _anexo(rel.csv_texto(r), "text/csv; charset=utf-8", f"democratizacao-{ev.slug}.csv")
        return _anexo(rel.pdf(r, agora), "application/pdf", f"democratizacao-{ev.slug}.pdf")
    return render(request, "incentivo/relatorio.html", {
        **_contexto_evento(request, ev, agora, "relatorio"), "r": r, "erros": erros, "medida": medida,
        "tipos_medida": MedidaAcesso.Tipo.choices, "todas_sessoes": sessoes,
        "avisos_prazo": request.POST.get("avisos_prazo", inc.avisos_prazo) if erros.get("avisos_prazo") else inc.avisos_prazo,
        "partes_total": r.partes + ([r.total] if len(r.partes) > 1 else []),
    })


def _servir(arquivo):
    if not arquivo or not default_storage.exists(arquivo.name):
        raise Http404
    resposta = FileResponse(default_storage.open(arquivo.name, "rb"))
    resposta["Cache-Control"] = "private, no-store"
    return resposta


@exige("eventos")
def foto_medida(request, pk):
    m = get_object_or_404(MedidaAcesso, pk=pk)
    _evento(request, m.evento_id)
    return _servir(m.foto)


@exige("eventos")
def foto_acao(request, pk):
    a = get_object_or_404(AcaoFormativa, pk=pk)
    _evento(request, a.evento_id)
    return _servir(a.foto)


# --- Ações formativas (HU-196) ---

@exige("eventos")
def acoes(request, pk):
    ev = _evento(request, pk)
    agora = timezone.now()
    if sv.incentivo_de(ev) is None:
        return redirect("incentivo:evento", pk=ev.pk)
    d, erros = ac.dados_de(), {}
    if request.method == "POST":
        d = ac.ler(request.POST)
        valores, erros = ac.validar(d, ev.fuso_horario)
        if not erros:
            nova = ac.salvar(ev, d, valores, request.user)
            messages.success(request, f"Ação “{nova.titulo}” criada. Divulgue o link de inscrição.")
            return redirect("incentivo:acao", pk=nova.pk)
    return render(request, "incentivo/acoes.html", {
        **_contexto_evento(request, ev, agora, "acoes"), "resumo": ac.resumo(ev), "d": d, "erros": erros,
        "entidades": Entidade.objects.filter(ativo=True).order_by("nome"),
    })


@exige("eventos")
def acao(request, pk):
    obj = get_object_or_404(AcaoFormativa.objects.select_related("evento", "entidade"), pk=pk)
    ev = _evento(request, obj.evento_id)
    agora = timezone.now()
    d, erros, erros_csv = ac.dados_de(obj, ev.fuso_horario), {}, []
    if request.method == "POST":
        op = request.POST.get("acao", "")
        if op == "salvar":
            d = ac.ler(request.POST)
            valores, erros = ac.validar(d, ev.fuso_horario)
            if not erros:
                ac.salvar(ev, d, valores, request.user, obj)
                messages.success(request, "Ação salva.")
                return redirect("incentivo:acao", pk=obj.pk)
        elif op == "inscrever":
            _, erro = ac.inscrever(obj, request.POST.get("nome", ""), request.POST.get("email", ""),
                                   request.POST.get("escola", ""), origem="painel")
            (messages.error if erro else messages.success)(request, erro or "Inscrição incluída.")
            return redirect("incentivo:acao", pk=obj.pk)
        elif op == "importar":
            arquivo = request.FILES.get("arquivo")
            if arquivo is None:
                messages.error(request, "Escolha o arquivo CSV.")
            else:
                n, erros_csv = ac.importar_csv(obj, arquivo)
                publicacao.auditar(request.user, "incentivo.acao_importar", ev, {"acao": obj.pk, "incluidos": n, "erros": len(erros_csv)})
                messages.success(request, f"{n} inscriç{'ões' if n != 1 else 'ão'} importada{'s' if n != 1 else ''}.")
                if not erros_csv:
                    return redirect("incentivo:acao", pk=obj.pk)
        elif op == "presenca":
            n = ac.marcar_presenca(obj, request.POST.getlist("presente"), agora)
            publicacao.auditar(request.user, "incentivo.acao_presenca", ev, {"acao": obj.pk, "presentes": n})
            messages.success(request, f"Presença salva: {n} presente{'s' if n != 1 else ''}.")
            return redirect("incentivo:acao", pk=obj.pk)
        elif op in ("abrir", "fechar"):
            obj.inscricao_aberta = op == "abrir"
            obj.save(update_fields=["inscricao_aberta", "atualizado_em"])
            messages.success(request, "Inscrições abertas." if obj.inscricao_aberta else "Inscrições encerradas.")
            return redirect("incentivo:acao", pk=obj.pk)
        elif op == "foto":
            foto = request.FILES.get("foto")
            erro = rel.validar_foto(foto) if foto else "Escolha a foto"
            if erro:
                messages.error(request, erro)
            else:
                if obj.foto:
                    obj.foto.delete(save=False)
                obj.foto = foto
                obj.save(update_fields=["foto", "atualizado_em"])
                messages.success(request, "Foto salva. Ela entra no relatório de democratização.")
            return redirect("incentivo:acao", pk=obj.pk)
    baixar = request.GET.get("baixar")
    if baixar == "lista":
        return _anexo(ac.pdf_lista(obj, agora), "application/pdf", f"lista-de-presenca-{obj.pk}.pdf")
    if baixar == "csv":
        publicacao.auditar(request.user, "incentivo.acao_exportar", ev, {"acao": obj.pk})
        return _anexo(ac.csv_presenca(obj), "text/csv; charset=utf-8", f"presenca-{obj.pk}.csv")
    return render(request, "incentivo/acao.html", {
        **_contexto_evento(request, ev, agora, "acoes"), "acao": obj, "n": ac.numeros(obj), "d": d, "erros": erros,
        "erros_csv": erros_csv, "link_inscricao": ac.link(obj), "inscricoes": obj.inscricoes.all(),
        "entidades": Entidade.objects.filter(ativo=True).order_by("nome"),
        "inicio": datas.exibir(obj.inicio, ev.fuso_horario),
    })


@require_http_methods(["GET", "POST"])
def acao_publica(request, chave):
    """Inscrição gratuita pelo link (sem login)."""
    obj = ac.acao_do_link(chave)
    if obj is None:
        raise Http404
    form, erro, feito = {"nome": "", "email": "", "escola": ""}, "", False
    if request.method == "POST" and obj.inscricao_aberta:
        form = {k: request.POST.get(k, "").strip() for k in form}
        _, erro = ac.inscrever(obj, form["nome"], form["email"], form["escola"])
        feito = not erro
    return render(request, "incentivo/acao_publica.html", {
        "acao": obj, "form": form, "erro": erro, "feito": feito, "n": ac.numeros(obj),
        "inicio": datas.exibir(obj.inicio, obj.evento.fuso_horario)})
