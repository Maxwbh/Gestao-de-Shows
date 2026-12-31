"""Cadastros › Locais (A01, HU-020 e HU-177).

Lista com busca e filtro, formulário completo e inativação com confirmação.
O assistente do evento só escolhe um local daqui e informa a capacidade.
"""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from contas.permissoes import exige

from . import servicos
from .models import Local

SITUACOES = [("ativos", "Ativos"), ("inativos", "Inativos"), ("todos", "Todos")]


@exige("cadastros")
def locais(request):
    q = request.GET.get("q", "").strip()
    situacao = request.GET.get("situacao", "ativos")
    if situacao not in dict(SITUACOES):
        situacao = "ativos"
    return render(request, "cadastros/locais.html", {
        "locais": servicos.listar(q, situacao), "q": q, "situacao": situacao, "situacoes": SITUACOES,
        "menu": "locais",
    })


@exige("cadastros")
def local(request, pk=None):
    obj = get_object_or_404(Local, pk=pk) if pk else None
    dados, erros = servicos.dados_de(obj), {}
    if request.method == "POST":
        dados = servicos.ler(request.POST)
        if request.POST.get("acao") == "buscar-cep":
            # Só preenche o formulário; nada é salvo até o "Salvar" (HU-020).
            dados, erro_cep, aviso = servicos.preencher_pelo_cep(dados)
            if erro_cep:
                erros["cep"] = erro_cep
            # O retorno fica junto ao CEP; se a busca falhar, o formulário segue para o preenchimento à mão (HU-020).
            preenchido = bool(aviso) and not aviso.startswith("A busca do CEP está indisponível")
            foco = "cep" if erro_cep else ("numero" if preenchido and dados.get("logradouro") else "logradouro")
            return _formulario(request, obj, dados, erros, foco=foco, cep_aviso=aviso, cep_ok=preenchido)
        erros = servicos.validar(dados, obj)
        if not erros and obj and request.POST.get("confirmar_sessoes") != "1":
            mudou = servicos.mudancas_sensiveis(obj, dados)
            futuras = servicos.sessoes_futuras(obj) if mudou else []
            if futuras:
                # Endereço ou fuso mudam o que o comprador vê nas sessões já marcadas: confirma com a lista à vista.
                return _formulario(request, obj, dados, erros, afetadas=futuras, mudou=mudou)
        if not erros:
            salvo = servicos.salvar(dados, request.user, obj)
            messages.success(request, f"Local “{salvo.nome}” {'alterado' if obj else 'cadastrado'}.")
            return redirect("cadastros:locais")
    return _formulario(request, obj, dados, erros)


ROTULOS = {"cep": "CEP", "logradouro": "endereço", "numero": "número", "bairro": "bairro", "cidade": "cidade",
           "uf": "UF", "fuso_horario": "fuso horário"}


def _formulario(request, obj, dados, erros, foco="", cep_aviso="", cep_ok=False, afetadas=None, mudou=()):
    return render(request, "cadastros/local.html", {
        "afetadas": afetadas or [], "mudou": [ROTULOS[c] for c in mudou], "fuso_mudou": "fuso_horario" in mudou,
        "proximas": servicos.sessoes_futuras(obj) if obj and not afetadas else [],
        "local": obj, "dados": dados, "erros": erros, "fusos": servicos.FUSOS, "ufs": servicos.UFS, "foco": foco,
        "cep_aviso": cep_aviso, "cep_ok": cep_ok,
        "vinculos": servicos.vinculos(obj) if obj else [], "menu": "locais",
        "confirmar": request.GET.get("confirmar") if request.GET.get("confirmar") in ("inativar", "excluir") else "",
    })


@exige("cadastros")
@require_POST
def situacao(request, pk):
    obj = get_object_or_404(Local, pk=pk)
    acao = request.POST.get("acao")
    if acao in ("inativar", "excluir") and request.POST.get("confirmar") != "1":
        # Inativar e excluir pedem confirmação, com os eventos vinculados à vista (HU-177).
        return redirect(reverse("cadastros:local", args=[obj.pk]) + f"?confirmar={acao}")
    if acao == "excluir":
        nome = obj.nome
        if servicos.excluir(obj, request.user):
            messages.success(request, f"Local “{nome}” excluído.")
            return redirect("cadastros:locais")
        messages.error(request, "Local em uso por evento não é excluído; inative-o.")
    elif acao in ("inativar", "reativar"):
        erros = servicos.mudar_situacao(obj, acao == "reativar", request.user)
        if erros:
            messages.error(request, "Para reativar, corrija: " + "; ".join(erros.values()) + ".")
            return redirect(reverse("cadastros:local", args=[obj.pk]))
        messages.success(request, f"Local “{obj.nome}” {'reativado' if acao == 'reativar' else 'inativado'}.")
        return redirect("cadastros:locais")
    return redirect(reverse("cadastros:local", args=[obj.pk]))
