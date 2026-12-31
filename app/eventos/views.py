"""Painel: Meus eventos (T01), assistente de criação (T02 a T05), prévia (T06),
evento publicado (T07) e a página pública do evento.

As telas funcionam sem JavaScript: cada botão envia o formulário com uma ``acao``
e a tela volta com o que foi digitado. O HTMX entra depois, só
para evitar recarregar a página inteira.
"""
from datetime import timedelta
from urllib.parse import urlencode
from uuid import uuid4
from zoneinfo import ZoneInfo

import segno
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db.models import Max, Min, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from cadastros.models import Local
from comum import datas, planilha
from comunicacao.avisos import cupons_de_kit_ilimitados, usos_de_cupons_disponiveis
from contas.permissoes import eventos_visiveis, exige

from . import imagens, publicacao, servicos
from .models import Evento, ImagemEvento, JanelaVenda

ETAPAS = ["Básico", "Data e local", "Ingresso", "Revisar e publicar"]


IMAGENS_ABERTAS = "evento_imagens_abertas"

def _evento(request, pk):
    return get_object_or_404(eventos_visiveis(request.user, Evento.objects.all()), pk=pk)


def _revisao(request):
    """Etapa aberta pelo botão de correção do checklist (HU-143): volta direto ao ⓸."""
    return (request.GET.get("revisao") or request.POST.get("revisao")) == "1"


def _ir(rota, evento, revisao=False):
    url = reverse(f"eventos:{rota}", args=[evento.pk])
    return redirect(f"{url}?revisao=1" if revisao else url)


def _acao_com_alvo(acao):
    """"excluir-12" → ("excluir", 12); sem número → (acao, None)."""
    if "-" in acao and acao.rsplit("-", 1)[1].isdecimal():
        nome, alvo = acao.rsplit("-", 1)
        return nome, int(alvo)
    return acao, None


def _id(texto):
    return int(texto) if (texto or "").isdecimal() else None


def _posicao(acao, linhas):
    """"duplicar-2" → índice 1, se existir a linha."""
    n = acao.rsplit("-", 1)[1]
    return int(n) - 1 if n.isdecimal() and 1 <= int(n) <= len(linhas) else None


PERIODOS = [("", "Qualquer data"), ("proximos", "A partir de hoje"), ("30dias", "Próximos 30 dias"),
            ("realizados", "Só passadas"), ("sem_data", "Data a definir")]
_FILTRO_SESSAO = "meus_eventos_filtro"


@exige("eventos")
def lista(request):
    """Meus eventos (HU-011): próxima sessão e quantidade, filtros de situação e período e busca guardada."""
    campos = ("q", "situacao", "periodo")
    if request.GET.get("limpar"):
        request.session.pop(_FILTRO_SESSAO, None)
        return redirect("eventos:lista")
    if not any(k in request.GET for k in campos):
        # Ao voltar de um evento (ou pelo menu), a lista volta com a busca e os filtros de antes.
        guardado = request.session.get(_FILTRO_SESSAO)
        if guardado:
            return redirect(reverse("eventos:lista") + "?" + urlencode(guardado))
    filtro = {k: request.GET.get(k, "").strip() for k in campos}
    if filtro["situacao"] not in Evento.Status.values:
        filtro["situacao"] = ""
    if filtro["periodo"] not in dict(PERIODOS):
        filtro["periodo"] = ""
    ativo = {k: v for k, v in filtro.items() if v}
    if ativo:
        request.session[_FILTRO_SESSAO] = ativo
    else:
        request.session.pop(_FILTRO_SESSAO, None)

    agora = timezone.now()
    eventos = eventos_visiveis(request.user, Evento.objects.all()).annotate(
        primeira=Min("locais__sessoes__inicio"), ultima=Max("locais__sessoes__inicio")
    )
    if filtro["q"]:
        eventos = eventos.filter(Q(nome__icontains=filtro["q"]) | Q(locais__local__nome__icontains=filtro["q"])).distinct()
    if filtro["situacao"]:
        eventos = eventos.filter(status=filtro["situacao"])
    periodo = filtro["periodo"]
    if periodo == "proximos":
        eventos = eventos.filter(ultima__gte=agora)
    elif periodo == "30dias":
        eventos = eventos.filter(locais__sessoes__inicio__gte=agora, locais__sessoes__inicio__lt=agora + timedelta(days=30)).distinct()
    elif periodo == "realizados":
        eventos = eventos.filter(ultima__lt=agora)
    elif periodo == "sem_data":
        eventos = eventos.filter(primeira__isnull=True)
    eventos = eventos.prefetch_related("locais__local", "locais__sessoes").order_by("-primeira", "-criado_em")
    linhas = []
    for e in eventos:
        sessoes = sorted((s for el in e.locais.all() for s in el.sessoes.all()), key=lambda s: s.inicio)
        futuras = [s for s in sessoes if s.inicio >= agora]
        locais = sorted({el.local.nome for el in e.locais.all()})
        etapa = 4 if e.status != Evento.Status.RASCUNHO else min(max(e.etapa_assistente, 1), 4)
        rota = ["eventos:basico", "eventos:data_e_local", "eventos:ingresso", "eventos:revisar"][etapa - 1]
        if e.status != Evento.Status.RASCUNHO:
            rota = "eventos:painel"
        linhas.append({"evento": e, "total_sessoes": len(sessoes), "proxima": futuras[0] if futuras else None,
                       "outras_futuras": len(futuras) - 1 if futuras else 0, "ultima": sessoes[-1] if sessoes else None,
                       "locais": locais, "etapa": ETAPAS[etapa - 1], "continuar": reverse(rota, args=[e.pk])})
    return render(request, "eventos/lista.html", {
        "linhas": linhas, "q": filtro["q"], "filtro": filtro, "filtrado": bool(ativo), "menu": "eventos",
        "situacoes": Evento.Status.choices, "periodos": PERIODOS,
    })


@exige("eventos")
def basico(request, pk=None):
    """Etapa 1: nome, classificação, descrição e imagens do carrossel (HU-010, HU-145)."""
    evento = _evento(request, pk) if pk else None
    revisao = _revisao(request)
    dados = {
        "nome": evento.nome if evento else "",
        "classificacao": evento.classificacao if evento else Evento.Classificacao.LIVRE,
        "descricao": evento.descricao if evento else "",
    }
    erros, recusadas = {}, []
    if request.method == "GET" and revisao and evento:
        erros = {k: v for k, v in publicacao.erros_para_corrigir(evento, timezone.now()).items() if k in ("nome", "imagens")}
    if request.method == "POST":
        dados = {k: request.POST.get(k, "") for k in dados}
        if dados["classificacao"] not in Evento.Classificacao.values:
            dados["classificacao"] = Evento.Classificacao.LIVRE
        if request.POST.get("acao") == "autosalvar":
            return _autosalvar_basico(request, evento, dados)
        acao, alvo = _acao_com_alvo(request.POST.get("acao", "proximo"))
        erros = servicos.validar_basico(dados["nome"])
        if not erros:
            retomado = False
            if evento:
                servicos.atualizar_basico(evento, **dados)
            else:
                evento, retomado = servicos.criar_ou_retomar(request.user, request.POST.get("rascunho_chave"), **dados)
            if not retomado or evento.status == Evento.Status.RASCUNHO:
                textos = {int(k[4:]): v for k, v in request.POST.items() if k.startswith("alt-") and k[4:].isdecimal()}
                imagens.salvar_textos(evento, textos)
            # Reenvio do mesmo formulário (duplo clique, queda de conexão): as imagens já entraram no 1º envio (C1).
            arquivos = [] if retomado else request.FILES.getlist("imagens")
            if arquivos:
                enviadas, recusadas = imagens.enviar(evento, arquivos)
                if enviadas:
                    messages.success(request, f"{len(enviadas)} imagem(ns) enviada(s).")
            if arquivos or (acao in ("capa", "subir", "descer", "excluir") and alvo) or acao == "enviar-imagens":
                request.session[IMAGENS_ABERTAS] = True  # volta com a seção de imagens aberta
            if acao in ("capa", "subir", "descer", "excluir") and alvo:
                imagem = get_object_or_404(ImagemEvento, evento=evento, pk=alvo)
                if acao == "capa":
                    imagens.definir_capa(imagem)
                    messages.success(request, "Capa definida.")
                elif acao == "excluir":
                    imagens.excluir(imagem)
                    messages.success(request, "Imagem excluída.")
                else:
                    imagens.mover(imagem, -1 if acao == "subir" else 1)
                acao = "salvar"
            if not recusadas:
                if acao == "sair":
                    messages.success(request, "Rascunho salvo.")
                    return redirect("eventos:lista")
                if acao == "revisao":
                    return _ir("revisar", evento)
                if acao in ("salvar", "enviar-imagens"):
                    return _ir("basico", evento, revisao)
                return _ir("data_e_local", evento)
    lista_imagens = list(ImagemEvento.objects.filter(evento=evento)) if evento else []
    # Seção de imagens recolhida (2ª revisão de UX); abre com erro, imagem recusada ou logo após mexer nas imagens.
    abrir_imagens = bool(erros.get("imagens") or recusadas or request.session.pop(IMAGENS_ABERTAS, False))
    for im in lista_imagens:
        im.texto_digitado = request.POST.get(f"alt-{im.pk}", im.texto_alternativo) if request.method == "POST" else im.texto_alternativo
    return render(
        request,
        "eventos/assistente_basico.html",
        {"evento": evento, "dados": dados, "erros": erros, "classificacoes": Evento.Classificacao.choices,
         "imagens": lista_imagens, "recusadas": recusadas, "abrir_imagens": abrir_imagens,
         # A imagem só barra a publicação com sessão; sem sessão, barra a venda (publicacao.erros_para_corrigir).
         "com_sessao": bool(evento) and publicacao.tem_data_e_local(evento), "maximo": imagens.MAXIMO, "revisao": revisao,
         # Evento novo: uma chave por formulário, para o reenvio não criar outro evento (C1).
         "rascunho_chave": servicos.chave_rascunho(request.POST.get("rascunho_chave")) or uuid4().hex,
         **_passos(1, evento)},
    )


def _salvo(campos=None):
    return JsonResponse({"ok": True, "hora": timezone.localtime().strftime("%H:%M"), "campos": campos or {}})


def _nao_salvo(texto, status=422):
    return JsonResponse({"ok": False, "erro": texto}, status=status)


PUBLICADO_NAO_AUTOSALVA = "Evento publicado: as mudanças só valem ao usar os botões de salvar."


def _autosalvar_basico(request, evento, dados):
    """Salvamento automático do rascunho (HU-141): só textos, sem imagens; responde em JSON.

    Evento publicado não salva sozinho, para a página no ar não mudar enquanto se digita.
    """
    if evento and evento.status != Evento.Status.RASCUNHO:
        return _nao_salvo(PUBLICADO_NAO_AUTOSALVA, 409)
    if servicos.validar_basico(dados["nome"]):
        return _nao_salvo("Informe o nome do evento para salvar o rascunho.")
    if evento:
        servicos.atualizar_basico(evento, **dados)
    else:
        evento, retomado = servicos.criar_ou_retomar(request.user, request.POST.get("rascunho_chave"), **dados)
        if retomado and evento.status != Evento.Status.RASCUNHO:
            return _nao_salvo(PUBLICADO_NAO_AUTOSALVA, 409)  # formulário antigo de um evento que já saiu do rascunho
    textos = {int(k[4:]): v for k, v in request.POST.items() if k.startswith("alt-") and k[4:].isdecimal()}
    imagens.salvar_textos(evento, textos)
    return JsonResponse({"ok": True, "hora": timezone.localtime().strftime("%H:%M"),
                         "url": reverse("eventos:basico", args=[evento.pk])})


def _passos(atual, evento):
    feita = evento.etapa_assistente - 1 if evento else 0
    return {"passos": [{"n": i, "nome": nome, "atual": i == atual, "feito": i <= feita} for i, nome in enumerate(ETAPAS, 1)]}


# --- Etapa 2 ---


def _linhas_do_banco(evento):
    fuso = ZoneInfo(evento.fuso_horario)
    linhas = []
    for el in evento.locais.select_related("local").all():
        for s in el.sessoes.all():
            ini = s.inicio.astimezone(fuso)
            linhas.append(
                {
                    "id": str(s.pk),
                    "data": datas.exibir_data(ini),
                    "inicio": ini.strftime("%H:%M"),
                    "termino": s.termino.astimezone(fuso).strftime("%H:%M") if s.termino else "",
                    "abertura_portoes": s.abertura_portoes.astimezone(fuso).strftime("%H:%M") if s.abertura_portoes else "",
                    "local": str(el.local_id),
                    "_ordem": s.inicio,
                }
            )
    linhas.sort(key=lambda x: x.pop("_ordem"))
    capacidades = {str(el.local_id): str(el.capacidade) for el in evento.locais.all()}
    return linhas or [_linha_vazia()], capacidades


def _linha_vazia(local=""):
    return {"id": "", "data": "", "inicio": "", "termino": "", "abertura_portoes": "", "local": local}


def _linhas_do_post(post):
    n = min(int(post.get("n_sessoes", "")), 200) if post.get("n_sessoes", "").isdecimal() else 0
    campos = ["id", "data", "inicio", "termino", "abertura_portoes", "local"]
    linhas = [{c: post.get(f"sessao-{i}-{c}", "").strip() for c in campos} for i in range(1, n + 1)]
    capacidades = {k.removeprefix("capacidade-"): v.strip() for k, v in post.items() if k.startswith("capacidade-")}
    return linhas, capacidades


def _ler(texto, tipo):
    return datas.ler_data(texto) if tipo == "data" else datas.ler_hora(texto)


def _para_servico(linhas):
    sessoes, erros = [], {}
    for n, li in enumerate(linhas, start=1):
        for campo in ("data", "inicio", "termino", "abertura_portoes"):
            if li[campo] and _ler(li[campo], "data" if campo == "data" else "hora") is None:
                erros[f"sessao-{n}-{campo}"] = "Data inválida" if campo == "data" else "Horário inválido"
        sessoes.append(
            servicos.SessaoInformada(
                id=int(li["id"]) if li["id"].isdecimal() else None,
                data=_ler(li["data"], "data") if li["data"] else None,
                inicio=_ler(li["inicio"], "hora") if li["inicio"] else None,
                termino=_ler(li["termino"], "hora") if li["termino"] else None,
                abertura_portoes=_ler(li["abertura_portoes"], "hora") if li["abertura_portoes"] else None,
                local_id=int(li["local"]) if li["local"].isdecimal() else None,
            )
        )
    return sessoes, erros


ROTULOS_SESSAO = {"data": "data", "inicio": "início", "termino": "término", "abertura_portoes": "abertura dos portões",
                  "local": "local"}


def _autosalvar_data_e_local(request, evento):
    """Salvamento automático da etapa 2 (HU-141). Sessões ainda vazias ficam de fora; as novas
    voltam com o id, que a tela guarda para o próximo salvamento não criar outra."""
    if evento.status != Evento.Status.RASCUNHO:
        return _nao_salvo(PUBLICADO_NAO_AUTOSALVA, 409)
    linhas, capacidades = _linhas_do_post(request.POST)
    numeradas = [(n, li) for n, li in enumerate(linhas, start=1)
                 if li["id"] or any(li[c] for c in ("data", "inicio", "termino", "abertura_portoes"))]
    if not numeradas:
        return _nao_salvo("Preencha a data e o horário de uma sessão para salvar o rascunho.")
    sessoes, erros = _para_servico([li for _, li in numeradas])
    caps = {int(k): v for k, v in capacidades.items() if k.isdecimal()}
    for s in sessoes:
        # Local escolhido agora ainda não tem o campo de capacidade na tela: vale a capacidade máxima.
        if s.local_id and s.local_id not in caps:
            local = Local.objects.filter(pk=s.local_id).first()
            if local:
                caps[s.local_id] = str(local.capacidade_maxima)
    r = None
    if not erros:
        r = servicos.salvar_data_e_local(evento, sessoes, caps, timezone.now())
        erros = r.erros
    if erros:
        chave, texto = next(iter(erros.items()))
        partes = chave.split("-")
        if partes[0] == "sessao" and len(partes) == 3:
            texto = f"Sessão {numeradas[int(partes[1]) - 1][0]}, {ROTULOS_SESSAO.get(partes[2], partes[2])}: {texto}"
        return _nao_salvo(f"Rascunho não salvo. {texto}.".replace("..", "."))
    return _salvo({f"sessao-{n}-id": str(i) for (n, _), i in zip(numeradas, r.ids, strict=True)})


@exige("eventos")
def data_e_local(request, pk):
    evento = _evento(request, pk)
    revisao = _revisao(request)
    erros, avisos, local_form, local_erros = {}, [], None, {}
    if request.method == "GET":
        linhas, capacidades = _linhas_do_banco(evento)
        if revisao:
            erros = publicacao.problemas_de_sessoes(evento, timezone.now())
    else:
        acao = request.POST.get("acao", "salvar")
        if acao == "autosalvar":
            return _autosalvar_data_e_local(request, evento)
        linhas, capacidades = _linhas_do_post(request.POST)
        if acao == "adicionar":
            linhas.append(_linha_vazia(local=linhas[-1]["local"] if linhas else ""))
        elif acao.startswith("duplicar-") and _posicao(acao, linhas) is not None:
            i = _posicao(acao, linhas)
            linhas.insert(i + 1, {**linhas[i], "id": ""})
        elif acao.startswith("remover-") and len(linhas) > 1 and _posicao(acao, linhas) is not None:
            del linhas[_posicao(acao, linhas)]
        elif acao == "novo-local":
            local_form = {"nome": "", "endereco": "", "cidade_uf": "", "capacidade": ""}
        elif acao == "salvar-local":
            local_form = {k: request.POST.get(f"novo-{k}", "") for k in ("nome", "endereco", "cidade_uf", "capacidade")}
            local, local_erros = servicos.criar_local_rapido(**local_form)
            if local:
                local_form = None
                messages.success(request, f"Local “{local.nome}” cadastrado e escolhido para o evento.")
                vazias = [li for li in linhas if not li["local"]] or linhas[-1:]
                for li in vazias:
                    li["local"] = str(local.pk)
        elif acao == "definir-depois" and not publicacao.tem_data_e_local(evento):
            # Evento só idealizado (venda dos kits): segue sem sessão; data e local entram depois.
            if evento.etapa_assistente < 3:
                evento.etapa_assistente = 3
                evento.save(update_fields=["etapa_assistente", "atualizado_em"])
            messages.info(request, f"{publicacao.TEXTO_A_DEFINIR}. {publicacao.TEXTO_DEFINIR_DEPOIS}")
            return _ir("revisar" if revisao else "ingresso", evento)
        elif acao in ("salvar", "proximo", "sair", "revisao"):
            sessoes, erros = _para_servico(linhas)
            caps = {int(k): v for k, v in capacidades.items() if k.isdecimal()}
            if not erros:
                r = servicos.salvar_data_e_local(evento, sessoes, caps, timezone.now())
                erros, avisos = r.erros, r.avisos
                if r.ok:
                    for texto, importante in avisos:
                        (messages.warning if importante else messages.info)(request, texto)
                    if acao == "revisao":
                        return _ir("revisar", evento)
                    if acao == "proximo":
                        return _ir("ingresso", evento)
                    if acao == "sair":
                        messages.success(request, "Rascunho salvo.")
                        return redirect("eventos:lista")
                    messages.success(request, "Data e local salvos.")
                    return _ir("data_e_local", evento, revisao)

    locais = Local.objects.filter(ativo=True).order_by("nome")
    por_id = {str(lc.pk): lc for lc in Local.objects.all()}
    usados = []
    for li in linhas:
        if li["local"] in por_id and por_id[li["local"]] not in usados:
            usados.append(por_id[li["local"]])
    capacidade_linhas = [
        {
            "local": lc,
            "valor": capacidades.get(str(lc.pk)) or str(lc.capacidade_maxima),
            "erro": erros.get(f"capacidade-{lc.pk}"),
            "alterado": (capacidades.get(str(lc.pk)) or str(lc.capacidade_maxima)) != str(lc.capacidade_maxima),
            # Sessões afetadas pelo limite deste local (lote 3).
            "sessoes": [f"{li['data']} {li['inicio']}".strip() for li in linhas if li["local"] == str(lc.pk) and li["data"]],
        }
        for lc in usados
    ]
    for n, li in enumerate(linhas, start=1):
        li["n"] = n
        li["erros"] = {c: erros.get(f"sessao-{n}-{c}") for c in ("data", "inicio", "termino", "abertura_portoes", "local")}
        lc = por_id.get(li["local"])
        li["capacidade"] = capacidades.get(li["local"]) or (lc.capacidade_maxima if lc else None)
        # Sessão salva e completa vira uma linha de resumo com Editar (revisão de UX, 4ª rodada).
        li["local_nome"] = lc.nome if lc else ""
        li["pronta"] = bool(request.method == "GET" and li.get("id") and li["data"] and li["inicio"] and lc
                            and not any(li["erros"].values()))
    return render(
        request,
        "eventos/assistente_data_e_local.html",
        {
            "evento": evento,
            "linhas": linhas,
            "locais": locais,
            "capacidades": capacidade_linhas,
            "erro_geral": erros.get("sessoes"),
            "tem_erros": bool(erros),
            "sem_data_e_local": not publicacao.tem_data_e_local(evento),
            "a_definir": not publicacao.tem_data_e_local(evento) and evento.etapa_assistente >= 3,
            "texto_definir_depois": publicacao.TEXTO_DEFINIR_DEPOIS,
            "usos_de_cupons": usos_de_cupons_disponiveis(evento),
            "cupons_ilimitados": cupons_de_kit_ilimitados(evento),
            "capacidade_total": sum(el.capacidade * el.sessoes.count() for el in evento.locais.all()),
            "local_form": local_form,
            "local_erros": local_erros,
            "revisao": revisao,
            **_passos(2, evento),
        },
    )


MAIS_OPCOES = ("descricao", "tipos_meia", "meia_regra", "meia_percentual", "meia_valor", "max_meias_por_sessao",
               "limite_por_pedido", "periodo", "venda_inicio", "venda_fim", "visivel", "codigo_acesso")


def _ler_formulario_ingresso(request, evento, tipos):
    """Lê e valida o formulário aberto; grava se estiver certo. Devolve (form, editando, erros, tipo salvo)."""
    from ingressos import servicos as ing

    editando = tipos.filter(pk=_id(request.POST.get("editando"))).first()
    form = {
        **{k: request.POST.get(k, "") for k in ing.formulario_vazio(evento)},
        "tem_meia": bool(request.POST.get("tem_meia")),
        "tipos_meia": request.POST.getlist("tipos_meia"),
        "visivel": request.POST.get("visivel", "1") == "1",
    }
    leitura = ing.validar(evento, {**request.POST.dict(), "tipos_meia": form["tipos_meia"]}, editando)
    if not leitura.ok:
        return form, editando, leitura.erros, None
    tipo = ing.salvar(evento, leitura, editando)
    for aviso in leitura.avisos:
        messages.warning(request, aviso)
    messages.success(request, f"Ingresso “{tipo.nome}” salvo.")
    return form, editando, {}, tipo


def _autosalvar_ingresso(request, evento, tipos):
    """Salvamento automático do ingresso aberto na etapa 3 (HU-141); o novo volta com o id em "editando"."""
    from ingressos import servicos as ing

    if evento.status != Evento.Status.RASCUNHO:
        return _nao_salvo(PUBLICADO_NAO_AUTOSALVA, 409)
    if not request.POST.get("form_aberto"):
        return _salvo()
    editando = tipos.filter(pk=_id(request.POST.get("editando"))).first()
    leitura = ing.validar(evento, {**request.POST.dict(), "tipos_meia": request.POST.getlist("tipos_meia")}, editando)
    if not leitura.ok:
        return _nao_salvo(f"Ingresso não salvo. {next(iter(leitura.erros.values()))}.".replace("..", "."))
    tipo = ing.salvar(evento, leitura, editando)
    campos = {"editando": str(tipo.pk)}
    if tipo.codigo_acesso:
        campos["codigo_acesso"] = tipo.codigo_acesso  # código gerado volta para o campo (HU-034)
    return _salvo(campos)


@exige("eventos")
def ingresso(request, pk):
    """Etapa 3: ingressos do evento (T04; HU-030, 032, 144). Começa com Configurar ingressos ou Configurar depois."""
    from ingressos import servicos as ing
    from ingressos.models import TipoIngresso

    evento = _evento(request, pk)
    revisao = _revisao(request)
    tipos = TipoIngresso.objects.filter(evento=evento)
    form, editando, erros, modelo = None, None, {}, None
    configurando = bool(request.GET.get("configurar"))
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao == "autosalvar":
            return _autosalvar_ingresso(request, evento, tipos)
        configurando = True
        alvo = None
        if "-" in acao and acao.rsplit("-", 1)[1].isdecimal():
            acao, alvo_pk = acao.rsplit("-", 1)
            alvo = get_object_or_404(tipos, pk=int(alvo_pk))
        if acao.startswith("modelo-"):
            modelo = acao.removeprefix("modelo-")
            if modelo in ing.MODELOS:
                form = ing.formulario_do_modelo(evento, modelo)
        elif acao == "novo":
            form = ing.formulario_vazio(evento)
        elif acao in ("editar", "duplicar", "excluir", "subir", "descer") and alvo is None:
            raise Http404
        elif acao == "editar":
            form, editando = ing.formulario_do_ingresso(alvo), alvo
        elif acao == "duplicar":
            ing.duplicar(alvo)
            messages.success(request, f"Ingresso “{alvo.nome}” criado.")
            return _ir("ingresso", evento, revisao)
        elif acao == "excluir":
            erro = ing.excluir(alvo)
            (messages.error if erro else messages.success)(request, erro or "Ingresso excluído.")
            return _ir("ingresso", evento, revisao)
        elif acao in ("subir", "descer"):
            ing.mover(alvo, -1 if acao == "subir" else 1)
            return _ir("ingresso", evento, revisao)
        elif acao == "salvar-ingresso":
            form, editando, erros, salvo = _ler_formulario_ingresso(request, evento, tipos)
            if salvo:
                return _ir("ingresso", evento, revisao)
        elif acao in ("proximo", "sair", "revisao", "depois"):
            # Formulário aberto: salva o ingresso antes de seguir, para não perder o que foi digitado.
            if acao != "depois" and request.POST.get("form_aberto"):
                form, editando, erros, salvo = _ler_formulario_ingresso(request, evento, tipos)
            if not erros:
                if evento.etapa_assistente < 4:
                    evento.etapa_assistente = 4
                evento.save()
                if acao == "depois":
                    messages.success(request, "Ingressos ficam para depois. Você já pode publicar a página; "
                                              "a venda de ingressos fica fechada até cadastrar um ingresso.")
                if acao == "sair":
                    messages.success(request, "Rascunho salvo.")
                    return redirect("eventos:lista")
                return _ir("revisar", evento)

    linhas = []
    for t in tipos.prefetch_related("tipos_entrada"):
        meias = [te for te in t.tipos_entrada.all() if te.eh_meia_entrada]
        linhas.append({
            "tipo": t,
            "preco": ing.dinheiro(t.preco_inteira),
            "meia": ing.dinheiro(ing.preco_da_meia(t.preco_inteira, t.meia_regra, t.meia_percentual, t.meia_valor))
            if t.tem_meia else None,
            "n_meias": len(meias),
            "vendas": ing.tem_vendas(t),
        })
    meia_previa = None
    if form and form["tem_meia"]:
        meia_previa = ing.dinheiro(ing.preco_da_meia(
            ing.ler_dinheiro(form["preco_inteira"]), form["meia_regra"],
            ing.ler_dinheiro(form["meia_percentual"]), ing.ler_dinheiro(form["meia_valor"]),
        ))
    modelos = [{"chave": k, "nome": n, "descricao": ing.DESCRICAO_MODELOS[k]} for k, n in ing.MODELOS.items()]
    return render(request, "eventos/assistente_ingresso.html", {
        "evento": evento, "linhas": linhas, "form": form, "editando": editando, "erros": erros,
        "modelo": ing.MODELOS.get(modelo), "modelos": modelos, "tipos_meia": ing.tipos_de_meia(),
        "inicio": not linhas and form is None and not configurando,
        "abrir_mais": any(k in erros for k in MAIS_OPCOES),
        "capacidade": ing.capacidade_maxima(evento), "resumo": ing.resumo_por_sessao(evento),
        "meia_previa": meia_previa, "revisao": revisao, **_passos(3, evento),
    })


# --- Etapa 4: Revisar e publicar (T05) ---


def _resumo(evento, agora):
    """Dados do resumo da revisão e da página do evento: sessões, locais, preços com cupom, vendas."""
    from cupons import rapido
    from ingressos import servicos as ing
    from ingressos.models import TipoIngresso

    sessoes = publicacao._sessoes(evento)
    cupons = list(rapido.cupons_do_evento(evento))
    cupom = rapido.da_pagina(evento, agora)  # nunca um cupom privado, pausado, vencido ou esgotado
    precos = []
    for t in TipoIngresso.objects.filter(evento=evento, ativo=True, visivel=True):
        linhas = [("Inteira", "inteira", t.preco_inteira)]
        if t.tem_meia:
            linhas.append(("Meia", "meia", ing.preco_da_meia(t.preco_inteira, t.meia_regra, t.meia_percentual, t.meia_valor)))
        for rotulo, chave, preco in linhas:
            com = None
            if cupom and rapido.vale(cupom.vale_para, chave):
                com = rapido.aplicar(preco, cupom.tipo_desconto, cupom.valor_desconto)
            precos.append({"ingresso": t.nome, "rotulo": rotulo, "preco": rapido.brl(preco),
                           "com_cupom": rapido.brl(com) if com is not None and com != preco else None})
    locais = {}
    for s in sessoes:
        locais.setdefault(s.evento_local_id, s.evento_local)
        s.disponiveis = max(s.evento_local.capacidade - s.ocupados, 0)
    return {
        "imagens": list(ImagemEvento.objects.filter(evento=evento)),
        "sessoes": sessoes,
        "locais": list(locais.values()),
        "precos": precos,
        "cupons": [{"cupom": c, "descricao": rapido.descricao(c)} for c in cupons],
        "cupom": cupom,
    }


@exige("eventos")
def revisar(request, pk):
    """Etapa 4: resumo, checklist, cupom opcional, publicação e vendas (HU-012, 130, 143, 147, 148, 181)."""
    evento = _evento(request, pk)
    agora = timezone.now()
    dados, erros = publicacao.formulario(evento), {}
    if request.method == "POST":
        acao = request.POST.get("acao", "salvar")
        if acao == "cancelar-agendamento":
            publicacao.cancelar_agendamento(evento, request.user)
            messages.success(request, "Agendamento cancelado. O evento continua como rascunho.")
            return _ir("revisar", evento)
        dados = {k: request.POST.get(k, "") for k in dados}
        cfg = publicacao.validar(evento, dados, agora)
        erros = cfg.erros
        if cfg.ok:
            publicacao.salvar(evento, cfg, request.user)
            if acao == "sair":
                messages.success(request, "Rascunho salvo." if evento.status == Evento.Status.RASCUNHO else "Alterações salvas.")
                return redirect("eventos:lista")
            if acao == "publicar" and evento.status == Evento.Status.RASCUNHO:
                if cfg.publicar_em:
                    pendencias = publicacao.agendar(evento, request.user, cfg.publicar_em, agora)
                else:
                    pendencias = publicacao.publicar(evento, request.user, agora)
                if not pendencias:
                    return _ir("publicado", evento)
                messages.error(request, "Ainda falta: " + "; ".join(i.falta for i in pendencias))
                return _ir("revisar", evento)
            messages.success(request, "Alterações salvas.")
            return _ir("revisar", evento)
    evento.refresh_from_db()
    janelas = {
        tipo: publicacao.estado(evento, publicacao.janela(evento, tipo), agora, publicado=True, tipo=tipo)
        for tipo in (JanelaVenda.Tipo.KITS, JanelaVenda.Tipo.INGRESSOS)
    }
    return render(request, "eventos/assistente_revisar.html", {
        "evento": evento, "dados": dados, "erros": erros, "check": publicacao.checklist(evento, agora),
        "janelas": janelas, "vendas": publicacao.situacao_vendas(evento, agora, publicado=True),
        "efeito": publicacao.efeito(evento, dados, agora),
        "publicado": evento.status == Evento.Status.PUBLICADO, **_resumo(evento, agora), **_passos(4, evento),
    })


@exige("eventos")
@require_POST
def efeito(request, pk):
    """Parte da etapa 4 atualizada pelo HTMX quando o produtor muda publicação, visibilidade ou vendas."""
    evento = _evento(request, pk)
    dados = {k: request.POST.get(k, "") for k in publicacao.formulario(evento)}
    return render(request, "eventos/_efeito.html", {"efeito": publicacao.efeito(evento, dados, timezone.now())})


@exige("cupons_kits")
def cupom(request, pk, cupom_pk=None):
    """Cupom de lançamento aberto pela revisão (C02, HU-130); salvar ou fechar volta à revisão."""
    from cupons import rapido

    evento = _evento(request, pk)
    existente = get_object_or_404(rapido.cupons_do_evento(evento), pk=cupom_pk) if cupom_pk else None
    form, erros = rapido.formulario(evento, existente), {}
    if request.method == "POST":
        acao = request.POST.get("acao", "salvar")
        if acao == "fechar":
            return _ir("revisar", evento)
        form = {k: request.POST.get(k, "") for k in form}
        if acao == "gerar":
            form["codigo"] = rapido.gerar_codigo(evento, form["valor"])
        elif acao == "salvar":
            leitura = rapido.validar(evento, form, existente)
            erros = leitura.erros
            if leitura.ok:
                salvo, erros = rapido.salvar(evento, leitura, request.user, existente)
                if salvo:
                    messages.success(request, f"Cupom {salvo.codigo} salvo: {rapido.descricao(salvo)}.")
                    return _ir("revisar", evento)
    valor = None if erros.get("valor") else rapido.ing.ler_dinheiro(form["valor"])
    lida = datas.ler_data_hora(form["valido_ate"], evento.fuso_horario)
    validade = datas.exibir(lida) if lida else ""
    return render(request, "eventos/assistente_cupom.html", {
        "evento": evento, "form": form, "erros": erros, "existente": existente, "tipos": rapido.TIPOS.items(),
        "vale_para": rapido.Cupom.ValePara.choices,
        "efeito": rapido.efeito(evento, form["tipo_desconto"], valor, form["vale_para"]), "validade": validade,
        **_passos(4, evento),
    })


@exige("eventos")
def painel(request, pk):
    """E01: painel do evento publicado — vendas, indicadores e ocupação (HU-100, HU-181)."""
    from . import painel as pn

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    if request.method == "POST":  # os botões de abrir e fechar ficam na aba Sessões e ingressos
        return redirect("eventos:vendas", evento.pk)
    topo = _topo_painel(request, evento, agora)
    sessoes = topo.pop("sessoes")
    escolhida = topo["escolhida"]
    ocupacao = [li for li in topo["ocupacao_todas"] if escolhida is None or li["sessao"] == escolhida]
    return render(request, "eventos/painel.html", {
        **topo,
        "ind": pn.indicadores(evento, sessoes, escolhida is None, agora),
        "disponiveis": sum(li["disponiveis"] for li in ocupacao),
        "grafico": pn.vendas_por_dia(evento, sessoes, agora),
        "ocupacao": ocupacao,
        "cartoes": pn.janelas(evento, agora),
    })


def _efeito_da_venda(evento, tipo, abrir):
    """Texto da confirmação de abrir ou fechar uma venda no painel: o que muda para o comprador."""
    itens = "kits" if tipo == JanelaVenda.Tipo.KITS else "ingressos"
    if abrir:
        quem = "Quem tiver o link do evento" if evento.visibilidade == Evento.Visibilidade.PRIVADO else "Quem abrir a página do evento"
        return (f"{quem} pode comprar {itens} a partir de agora. A venda fica aberta até você fechar aqui; "
                "as datas de abertura e fechamento da etapa 4 deixam de valer.")
    return (f"Ninguém consegue comprar {itens} até você abrir de novo; as datas de abertura e fechamento da etapa 4 "
            "deixam de valer. A página continua no ar, e as compras já pagas não mudam.")


@exige("eventos")
def vendas(request, pk):
    """Aba Sessões e ingressos do painel: abrir e fechar vendas com confirmação, ocupação e vendas por ingresso."""
    from . import painel as pn

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    url = reverse("eventos:vendas", args=[evento.pk])
    confirmacao = None
    if request.method == "POST":
        acao, tipo = (request.POST.get("acao", "").split("-", 1) + [""])[:2]
        sessao = request.POST.get("sessao", "")
        volta = f"{url}?sessao={sessao}" if sessao.isdecimal() else url
        if acao not in ("abrir", "fechar") or tipo not in JanelaVenda.Tipo.values or evento.status != Evento.Status.PUBLICADO:
            return redirect(volta)
        rotulo = JanelaVenda.Tipo(tipo).label
        if request.POST.get("confirmar") != "1":
            confirmacao = {"acao": acao, "tipo": tipo, "rotulo": rotulo,
                           "titulo": f"{'Abrir' if acao == 'abrir' else 'Fechar'} {rotulo.lower()}?",
                           "efeito": _efeito_da_venda(evento, tipo, acao == "abrir")}
        else:
            motivos = pn.alternar_venda(evento, tipo, acao == "abrir", request.user, agora)
            if motivos:
                messages.error(request, f"{rotulo} não abriu: " + "; ".join(motivos) + ".")
            else:
                messages.success(request, f"{rotulo} {'aberta' if acao == 'abrir' else 'fechada'}.")
            return redirect(volta)
    topo = _topo_painel(request, evento, agora)
    sessoes = topo.pop("sessoes")
    escolhida = topo["escolhida"]
    return render(request, "eventos/vendas.html", {
        **topo,
        "confirmacao": confirmacao,
        "cartoes": pn.janelas(evento, agora),
        "ocupacao": [li for li in topo["ocupacao_todas"] if escolhida is None or li["sessao"] == escolhida],
        "ingressos": pn.por_ingresso(sessoes),
    })


@exige("participantes")
def participantes(request, pk):
    """E02: participantes do evento, com busca, filtros, reenvio e CSV (HU-101)."""
    from django.core.paginator import Paginator
    from django.http import HttpResponse

    from cadastros.models import TipoEntrada
    from contas.permissoes import pode
    from pedidos import emissao

    from . import participantes as pt

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    url = reverse("eventos:participantes", args=[evento.pk])
    if request.method == "POST":
        if not pode(request.user, "eventos"):
            raise PermissionDenied
        acao, alvo = _acao_com_alvo(request.POST.get("acao", ""))
        if acao == "reenviar" and alvo:
            item = get_object_or_404(pt.consulta(publicacao._sessoes(evento)), pk=alvo)
            li = pt.linha(item)
            if not li["pode_reenviar"]:
                messages.error(request, "Este ingresso não pode ser reenviado.")
            else:
                situacao = emissao.enviar(li["ingresso"].pk, chave=f"reenvio:{uuid4().hex}")
                publicacao.auditar(request.user, "ingresso.reenviar", evento, {"ingresso": li["ingresso"].codigo_curto,
                                                                                   "email": li["email"]})
                if situacao == "enviado":
                    messages.success(request, f"Ingresso reenviado para {li['email']}.")
                else:
                    messages.error(request, "Não foi possível enviar agora. O envio será tentado de novo.")
        volta = request.POST.get("volta", "")
        return redirect(f"{url}?{volta}" if volta else url)

    topo = _topo_painel(request, evento, agora)
    sessoes = topo.pop("sessoes")
    filtros = {k: request.GET.get(k, "") for k in ("q", "situacao", "origem", "entrada")}
    itens = pt.filtrar(pt.consulta(sessoes), **filtros)
    if request.GET.get("exportar") == "csv":
        if not pode(request.user, "exportar_dados"):
            raise PermissionDenied
        publicacao.auditar(request.user, "participantes.exportar", evento,
                           {"formato": "csv", "linhas": itens.count(), "filtros": {k: v for k, v in filtros.items() if v},
                            "sessao": topo["escolhida"].pk if topo["escolhida"] else None})
        resposta = HttpResponse(pt.csv_texto(itens, publicacao._fuso(evento)), content_type="text/csv; charset=utf-8")
        resposta["Content-Disposition"] = f'attachment; filename="participantes-{evento.slug}.csv"'
        return resposta
    pagina = Paginator(itens, pt.POR_PAGINA).get_page(request.GET.get("pagina"))
    consulta = request.GET.copy()
    consulta.pop("pagina", None)
    exportar = consulta.copy()
    exportar["exportar"] = "csv"
    return render(request, "eventos/participantes.html", {
        **topo, "filtros": filtros, "pagina": pagina, "linhas": [pt.linha(i) for i in pagina],
        "situacoes": pt.SITUACOES.items(), "origens": pt.ORIGENS.items(),
        "entradas": TipoEntrada.objects.filter(pk__in=pt.consulta(sessoes).values("tipo_entrada")).order_by("nome"),
        "consulta": consulta.urlencode(), "exportar": exportar.urlencode(), "total_filtrado": pagina.paginator.count,
        "com_filtro": any(filtros.values()),
        "pode_exportar": pode(request.user, "exportar_dados"),
    })


@exige("participantes")
def cortesias(request, pk):
    """E03: cortesias via cupom — emitir, enviar, pausar, retomar e cancelar (HU-035)."""
    from contas.permissoes import pode
    from cupons import cortesias as ct

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    url = reverse("eventos:cortesias", args=[evento.pk])
    from incentivo.servicos import cotas_do_evento

    cotas = [c for c in cotas_do_evento(evento) if c["tipo"] == "gratuita"]
    form, erros, confirmar = {"nome": "", "email": "", "cota": ""}, {}, None
    if request.method == "POST":
        if not pode(request.user, "cupons_kits"):
            raise PermissionDenied
        acao, alvo = _acao_com_alvo(request.POST.get("acao", ""))
        if acao == "emitir":
            nome, email, erros = ct.validar(request.POST.get("nome", ""), request.POST.get("email", ""))
            cota = request.POST.get("cota", "")
            cota = cota if cota in {c["chave"] for c in cotas} else ""
            form = {"nome": nome, "email": email, "cota": cota}
            if not erros:
                try:
                    cupom, enviado = ct.emitir(evento, nome, email, request.user, cota)
                except ct.CortesiaRecusada as erro:
                    messages.error(request, str(erro))
                else:
                    if enviado:
                        messages.success(request, f"Cortesia {cupom.codigo} enviada para {email}.")
                    else:
                        messages.warning(request, f"Cortesia {cupom.codigo} criada, mas o e-mail não foi enviado. "
                                                  "Use Reenviar.")
                    return redirect(url)
        elif alvo and acao == "reenviar":
            cupom = get_object_or_404(ct.do_evento(evento), pk=alvo)
            if not ct.linha(cupom, agora)["pode_reenviar"]:
                messages.error(request, "Esta cortesia não pode ser reenviada.")
            elif ct.enviar(cupom, evento, reenvio=True):
                publicacao.auditar(request.user, "cortesia.reenviar", evento, {"cupom": cupom.codigo})
                messages.success(request, f"Cortesia {cupom.codigo} reenviada para {cupom.destinatario_email}.")
            else:
                messages.error(request, "Não foi possível enviar agora. Tente de novo em instantes.")
            return redirect(url)
        elif alvo and acao in ("pausar", "retomar", "cancelar"):
            alvo_cupom = get_object_or_404(ct.do_evento(evento), pk=alvo)
            if acao == "cancelar" and request.POST.get("confirmar") != "1":
                confirmar = alvo_cupom
            else:
                try:
                    cupom = ct.mudar(evento, alvo, acao, request.user, agora)
                except ct.CortesiaRecusada as erro:
                    messages.error(request, str(erro))
                else:
                    feito = {"pausar": "pausada", "retomar": "retomada", "cancelar": "cancelada"}[acao]
                    messages.success(request, f"Cortesia {cupom.codigo} {feito}.")
                return redirect(url)
    topo = _topo_painel(request, evento, agora)
    topo.pop("sessoes")
    cupons = list(ct.do_evento(evento))
    return render(request, "eventos/cortesias.html", {
        **topo, "linhas": [ct.linha(c, agora) for c in cupons], "resumo": ct.resumo(cupons, agora),
        "form": form, "erros": erros, "confirmar": confirmar, "pode_emitir": pode(request.user, "cupons_kits"),
        "cotas": cotas,
    })


@exige("eventos")
def portaria(request, pk):
    """E06: equipe da portaria do evento, presença por sessão e ocorrências (HU-176, HU-075)."""
    from portaria import equipe as eq

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    todas = publicacao._sessoes(evento)
    if request.method == "POST":
        acao, alvo = _acao_com_alvo(request.POST.get("acao", ""))
        try:
            if acao == "adicionar":
                usuario = request.POST.get("usuario", "")
                acesso = eq.adicionar(evento, todas, int(usuario) if usuario.isdecimal() else 0,
                                      request.POST.get("portao", "").strip()[:40], request.user, agora)
                messages.success(request, f"{acesso.usuario.nome} entrou na equipe da portaria deste evento.")
            elif acao == "revogar" and alvo:
                acesso = eq.revogar(evento, alvo, request.user, agora)
                messages.success(request, f"Acesso de {acesso.usuario.nome} revogado. Vale na próxima leitura.")
        except eq.AcessoRecusado as erro:
            messages.error(request, str(erro))
        return redirect("eventos:portaria", pk=evento.pk)
    from portaria import correcoes

    topo = _topo_painel(request, evento, agora)
    sessoes = topo.pop("sessoes")
    fim = eq.fim_do_acesso(todas)
    ocorrencias = eq.ocorrencias(sessoes)
    for o in ocorrencias:
        o.entrada_para_desfazer = correcoes.entrada_da_ocorrencia(o)
    busca = request.GET.get("busca", "").strip()
    link_checkin = request.build_absolute_uri(reverse("portaria:sessao", args=[evento.pk]))
    return render(request, "eventos/portaria.html", {
        **topo, "acessos": eq.acessos(evento, todas, agora), "disponiveis": eq.disponiveis(evento), "fim": fim,
        "encerrado": fim is not None and fim <= agora,
        "presenca": eq.presenca(sessoes), "ocorrencias": ocorrencias, "busca": busca,
        "encontradas": correcoes.buscar_entradas(evento, busca) if busca else None, "desfeitas": correcoes.desfeitas(sessoes),
        "link_checkin": link_checkin, "qr_checkin": segno.make(link_checkin, error="m").svg_inline(
            scale=4, border=2, title="QR Code da tela de check-in"),
    })


@exige("eventos")
def desfazer_entrada(request, pk, entrada):
    """HU-077: mostra a entrada original e desfaz com o motivo (Administrador ou Produtor)."""
    from portaria import correcoes

    evento = _evento(request, pk)
    e = correcoes.entrada_do_evento(evento, entrada)
    if e is None:
        messages.error(request, "Esta entrada já foi desfeita ou não é deste evento.")
        return redirect("eventos:portaria", pk=evento.pk)
    erro, motivo = None, ""
    if request.method == "POST":
        motivo = request.POST.get("motivo", "")
        try:
            correcoes.desfazer(evento, e.pk, motivo, request.user, timezone.now())
        except correcoes.DesfazerRecusado as recusa:
            erro = str(recusa)
        else:
            messages.success(request, f"Entrada de {e.ingresso.participante_nome} desfeita. O ingresso pode entrar de novo, "
                                      "com nova validação na leitura.")
            return redirect("eventos:portaria", pk=evento.pk)
    return render(request, "eventos/desfazer_entrada.html", {
        "evento": evento, "menu": "eventos", "e": e, "erro": erro, "motivo": motivo,
        "fuso": publicacao._fuso(evento),
    })


@exige("eventos")
def relatorio_checkin(request, pk):
    """HU-103: presença por sessão, horário de pico, entradas por faixa de 15 min e recusas por motivo; CSV."""
    from django.http import HttpResponse

    from portaria import correcoes

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    topo = _topo_painel(request, evento, agora)
    sessoes = topo.pop("sessoes")
    linhas = correcoes.relatorio(evento, sessoes)
    if request.GET.get("exportar") == "csv":
        import io

        publicacao.auditar(request.user, "checkin.relatorio_exportar", evento,
                           {"formato": "csv", "sessao": topo["escolhida"].pk if topo["escolhida"] else None})
        saida = io.StringIO()
        planilha.escritor(saida).writerows(correcoes.csv_linhas(linhas, evento.fuso_horario))
        resposta = HttpResponse("\ufeff" + saida.getvalue(), content_type="text/csv; charset=utf-8")
        resposta["Content-Disposition"] = f'attachment; filename="checkin-{evento.slug}.csv"'
        return resposta
    return render(request, "eventos/relatorio_checkin.html", {**topo, "linhas": linhas})


def _topo_painel(request, evento, agora):
    """Cabeçalho comum às abas do painel: sessões com vendidos/capacidade e a sessão escolhida."""
    from contas.permissoes import pode

    from . import painel as pn

    todas = publicacao._sessoes(evento)
    escolhida = next((s for s in todas if str(s.pk) == request.GET.get("sessao")), None)
    ocupacao = pn.ocupacao(todas)
    return {
        "evento": evento, "menu": "eventos", "agora": agora, "escolhida": escolhida, "varias": len(todas) > 1,
        "sessoes": [escolhida] if escolhida else todas, "ocupacao_todas": ocupacao,
        "chips": [{"sessao": li["sessao"], "texto": f"{li['vendidos']}/{li['capacidade']}",
                   "reservados": li["reservados"]} for li in ocupacao],
        "lugares": {"vendidos": sum(li["vendidos"] for li in ocupacao), "capacidade": sum(li["capacidade"] for li in ocupacao),
                    "reservados": sum(li["reservados"] for li in ocupacao)},
        "pode_editar": pode(request.user, "eventos"),
        "link": request.build_absolute_uri(reverse("pagina_evento", args=[evento.slug])),
    }


@exige("eventos")
def publicado(request, pk):
    """T07: evento no ar (ou agendado), link e próximos passos."""
    evento = _evento(request, pk)
    if request.method == "POST" and request.POST.get("acao") == "cancelar-agendamento":
        publicacao.cancelar_agendamento(evento, request.user)
        messages.success(request, "Agendamento cancelado. O evento continua como rascunho.")
        return _ir("revisar", evento)
    link = request.build_absolute_uri(reverse("pagina_evento", args=[evento.slug]))
    return render(request, "eventos/publicado.html", {"evento": evento, "link": link})


def _endereco(local):
    partes = [local.logradouro + (f", {local.numero}" if local.numero else ""), local.bairro,
              f"{local.cidade}/{local.uf}", local.cep]
    return " — ".join(p for p in partes if p)


SEMANA = "segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo".split()


def _datas_da_pagina(contexto):
    """Selo da data e dia da semana de cada sessão e o período do evento, já em texto (30/12/2026).

    Os templates só formatam datas como dd/mm/aaaa e hh:mm; o resto vem pronto daqui."""
    from pedidos.views import MESES

    sessoes = contexto["sessoes"]
    for s in sessoes:
        local = timezone.localtime(s.inicio)
        s.selo_dia, s.selo_mes, s.dia_semana = f"{local.day:02d}", MESES[local.month - 1], SEMANA[local.weekday()].capitalize()
    if sessoes:
        p, u = timezone.localtime(sessoes[0].inicio).date(), timezone.localtime(sessoes[-1].inicio).date()
        contexto["periodo"] = p.strftime("%d/%m/%Y") if p == u else f"{p:%d/%m/%Y} a {u:%d/%m/%Y}"


def _pagina(request, evento, previa):
    """Contexto comum da página pública e da prévia: política, local com mapa, produtora e meios de pagamento."""
    from configuracoes import conta
    from configuracoes.models import Produtora
    from kits import compra as kits_compra
    from pedidos.compra import politica_vigente

    agora = timezone.now()
    contexto = {
        "evento": evento, "previa": previa, "celular": request.GET.get("modo") == "celular",
        "vendas": publicacao.situacao_vendas(evento, agora, publicado=True if previa else None),
        "politica": politica_vigente(evento), "produtora": Produtora.objects.first(),
        "pagamento": conta.pagamento_da_venda(conta.atual()),
        "kits": kits_compra.cartoes(evento, agora),
        **_resumo(evento, agora),
    }
    from pedidos.carrinho import marcar_vendas_ate

    marcar_vendas_ate(evento, contexto["sessoes"])
    _datas_da_pagina(contexto)
    from incentivo.servicos import divulgacao

    contexto["incentivo"] = divulgacao(evento, "pagina")
    if contexto["produtora"] and not previa:
        from configuracoes.servicos import link_whatsapp

        pagina = request.build_absolute_uri(reverse("pagina_evento", args=[evento.slug]))
        contexto["whatsapp"] = link_whatsapp(contexto["produtora"].telefone,
                                             f"Olá! Tenho uma dúvida sobre o evento {evento.nome}: {pagina}")
    for el in contexto["locais"]:
        el.endereco = _endereco(el.local)
        el.mapa = "https://www.google.com/maps/search/?" + urlencode({"api": 1, "query": f"{el.local.nome}, {el.endereco}"})
    return contexto


def _so_ingressos(contexto):
    """Página do evento: só a venda de ingressos. O kit é outra venda, com página própria (usuário, 30/12/2026)."""
    linhas = [li for li in contexto["vendas"]["linhas"] if not li.startswith("Kits")]
    contexto["vendas"] = {**contexto["vendas"], "linhas": linhas or ["Vendas em breve"]}


def _so_kits(contexto):
    """Página dos kits: só a venda de kits; sessões e ingressos ficam na página do evento."""
    linhas = [li for li in contexto["vendas"]["linhas"] if li.startswith("Kits")]
    contexto["vendas"] = {**contexto["vendas"], "linhas": linhas or ["Kits em breve"]}


@exige("eventos")
def previa(request, pk):
    """T06: prévia só para a equipe, sem compra (HU-142)."""
    evento = _evento(request, pk)
    contexto = _pagina(request, evento, previa=True)
    _so_ingressos(contexto)
    contexto["link_previa"] = request.build_absolute_uri(reverse("eventos:previa", args=[evento.pk]))
    return render(request, "eventos/pagina.html", contexto)


@exige("eventos")
def previa_kits(request, pk):
    """Prévia do bloco do evento na venda de kits, só para a equipe, sem compra."""
    evento = _evento(request, pk)
    grupo = _grupo_kits(request, evento, previa=True)
    contexto = {**grupo, "grupos": [grupo], "previa": True, "celular": request.GET.get("modo") == "celular",
                "produtora": grupo["produtora"],
                "link_previa": request.build_absolute_uri(reverse("eventos:previa_kits", args=[evento.pk]))}
    return render(request, "kits/pagina.html", contexto)


AVISO_STATUS = {
    Evento.Status.VENDAS_ENCERRADAS: "As vendas deste evento estão encerradas.",
    Evento.Status.REALIZADO: "Este evento já aconteceu. Obrigado a quem esteve com a gente!",
    Evento.Status.CANCELADO: ("Este evento foi cancelado. Quem comprou recebe o reembolso pelo mesmo meio de pagamento, "
                              "sem precisar pedir, e um e-mail com os detalhes."),
}


def _publicado(slug):
    St = Evento.Status
    return get_object_or_404(Evento, slug=slug, publicado_em__isnull=False,
                             status__in=[St.PUBLICADO, St.VENDAS_ENCERRADAS, St.REALIZADO, St.CANCELADO])


def _grupo_kits(request, evento, previa):
    """Bloco de um evento na venda de kits: galeria, data, local e os kits dele."""
    contexto = _pagina(request, evento, previa=previa)
    _so_kits(contexto)
    if not previa and evento.status != Evento.Status.PUBLICADO:
        contexto["situacao_evento"] = AVISO_STATUS[evento.status]
    return contexto


def venda_kits(request):
    """/VendaKit: a venda de kits num endereço só dela, independente do evento (usuário, 30/12/2026).

    Uma página com todos os kits; cada evento é um bloco com as suas imagens, data e local. O kit é uma venda e
    o ingresso é outra: as duas não aparecem na mesma página."""
    from kits import compra as kits_compra

    agora = timezone.now()
    from django.db.models import Q

    # Evento só por link (HU-148): fica fora da lista, mas entra quando o link traz ?evento=<endereço>.
    so_link = request.GET.get("evento", "").strip()[:200]
    eventos = Evento.objects.filter(Q(visibilidade=Evento.Visibilidade.PUBLICO) | Q(slug=so_link),
                                    status=Evento.Status.PUBLICADO, publicado_em__isnull=False).order_by("publicado_em", "pk")
    grupos = [_grupo_kits(request, e, previa=False) for e in eventos if kits_compra.cartoes(e, agora)]
    from configuracoes.models import Produtora

    return render(request, "kits/pagina.html", {"grupos": grupos, "produtora": Produtora.objects.first()})


def _link_kits(evento):
    base = reverse("venda_kits")
    if evento.visibilidade != Evento.Visibilidade.PUBLICO:
        base += "?" + urlencode({"evento": evento.slug})
    return f"{base}#kits-{evento.slug}"


def pagina_kits(request, slug):
    """Endereço antigo da venda de kits do evento: leva ao bloco dele no /VendaKit (links já enviados)."""
    from kits import compra as kits_compra

    evento = _publicado(slug)
    if not kits_compra.cartoes(evento, timezone.now()):
        raise Http404("Este evento não tem kits.")
    return redirect(_link_kits(evento))


def pagina(request, slug):
    """Página pública do evento publicado, com a escolha de sessão e quantidades (HU-042, B02/B03).

    Público ou só por link (HU-148): os dois abrem pelo link; a vitrine lista só os públicos.
    """
    from pedidos import carrinho

    St = Evento.Status
    evento = _publicado(slug)
    if not publicacao._sessoes(evento):
        # Sem data e local, o evento ainda não tem página: só a venda de kits (usuário, 30/12/2026).
        from kits import compra as kits_compra

        if kits_compra.cartoes(evento, timezone.now()):
            return redirect(_link_kits(evento))
        raise Http404("Evento sem sessões.")
    contexto = _pagina(request, evento, previa=False)
    _so_ingressos(contexto)
    if evento.status != St.PUBLICADO:
        # HU-011/HU-018: a página continua no ar para quem tem o link, com o aviso e sem compra.
        contexto["situacao_evento"] = AVISO_STATUS[evento.status]
        contexto["vendas"] = {"linhas": [evento.get_status_display()], "ingressos_abertos": False}
    codigo = request.GET.get("cupom", "").strip()[:40]
    if codigo:
        # Link do e-mail aos titulares de kit (HU-164): o código fica preenchido no carrinho.
        request.session["codigo_cupom"] = codigo
        contexto["cupom_do_link"] = codigo
    # Ingresso oculto (HU-034): código digitado no quadro ou no link ?acesso=CÓDIGO.
    from ingressos.models import TipoIngresso

    contexto["tem_ocultos"] = TipoIngresso.objects.filter(evento=evento, ativo=True, visivel=False).exists()
    acesso = request.GET.get("acesso", "").strip()[:40]
    if acesso and contexto["tem_ocultos"]:
        liberados = carrinho.liberar_codigo(request, evento, acesso)
        if liberados:
            nomes = ", ".join(f"“{t.nome}”" for t in liberados)
            contexto["acesso_ok"] = f"Código aceito: {nomes} liberado{'s' if len(liberados) > 1 else ''} para compra."
        else:
            contexto["acesso_erro"] = "Código não encontrado para este evento. Confira as letras e os números."
            contexto["acesso_digitado"] = acesso
    if contexto["vendas"]["ingressos_abertos"]:
        contexto["venda_sessoes"], contexto["venda_linhas"] = carrinho.opcoes_de_compra(
            evento, timezone.now(), carrinho.codigos_liberados(request, evento))
        contexto["venda_varios_locais"] = len({s.evento_local.local_id for s in contexto["venda_sessoes"]}) > 1
        if contexto["venda_linhas"]:
            menor = min(linha["preco"] for linha in contexto["venda_linhas"])
            contexto["a_partir"] = carrinho.brl(menor) if menor else "Gratuito"
    return render(request, "eventos/pagina.html", contexto)


@exige("participantes")
def bordero(request, pk):
    """Aba Borderô: bilheteria e público da sessão ou do evento todo, com PDF para assinar e CSV (HU-194)."""
    from django.http import HttpResponse

    from configuracoes.models import Produtora

    from . import bordero as bd

    evento = _evento(request, pk)
    if evento.status == Evento.Status.RASCUNHO:
        return _ir("revisar", evento)
    agora = timezone.now()
    topo = _topo_painel(request, evento, agora)
    b = bd.calcular(evento, topo.pop("sessoes"), agora)
    produtora = Produtora.objects.filter(pk=1).first()
    formato = request.GET.get("formato")
    if formato in ("pdf", "csv"):
        sufixo = topo["escolhida"].inicio.astimezone(publicacao._fuso(evento)).strftime("%Y%m%d-%H%M") if topo["escolhida"] else "todas"
        nome = f"bordero-{evento.slug}-{sufixo}"
        publicacao.auditar(request.user, "evento.bordero", evento, {"formato": formato, "sessao": b.titulo_sessao, "parcial": b.parcial})
        if formato == "pdf":
            resposta = HttpResponse(bd.pdf_bordero(b, produtora, request.user), content_type="application/pdf")
            resposta["Content-Disposition"] = f'attachment; filename="{nome}.pdf"'
        else:
            resposta = HttpResponse(bd.csv_bordero(b, produtora, request.user), content_type="text/csv; charset=utf-8")
            resposta["Content-Disposition"] = f'attachment; filename="{nome}.csv"'
        return resposta
    return render(request, "eventos/bordero.html", {
        **topo, "b": b, "resumo": bd.resumo(b), "publico": bd.publico(b), "cabecalho": bd.cabecalho(b, produtora),
        "emissao": bd.texto_emissao(b, request.user, situacao=False), "brl": bd.brl,
        "linhas": [{**li, "preco_txt": bd.brl(li["preco"]), "bruta_txt": bd.brl(li["bruta"]), "descontos_txt": bd.brl(li["descontos"]),
                    "pago_txt": bd.brl(li["pago"])} for li in b.linhas],
        "totais": {"bruta": bd.brl(b.bruta), "descontos": bd.brl(b.descontos), "pago": bd.brl(b.pago_validos)},
    })
