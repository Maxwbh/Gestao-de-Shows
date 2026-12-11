"""Configurações › Produtora (S01, HU-003). Só o Administrador (HU-005)."""
from django.contrib import messages
from django.shortcuts import redirect, render

from cadastros.servicos import UFS
from contas.permissoes import exige

from . import servicos


@exige("configuracoes")
def produtora(request):
    atual = servicos.atual()
    dados, erros, foco = servicos.dados_de(atual), {}, ""
    if request.method == "POST":
        dados = servicos.ler(request.POST)
        acao = request.POST.get("acao")
        if acao == "buscar-cnpj":
            dados, erro, avisos = servicos.preencher_pelo_cnpj(dados)
            if erro:
                erros["cnpj"], foco = erro, "cnpj"
            for aviso in avisos:
                (messages.warning if aviso.startswith("Situação") else messages.info)(request, aviso)
            foco = foco or "nome_fantasia"
        elif acao == "buscar-cep":
            dados, erro, aviso = servicos.preencher_pelo_cep(dados)
            if erro:
                erros["cep"], foco = erro, "cep"
            if aviso:
                messages.info(request, aviso)
            foco = foco or "numero"
        else:
            erros = servicos.validar(dados)
            if not erros:
                servicos.salvar(dados, request.user)
                messages.success(request, "Dados da produtora salvos.")
                return redirect("configuracoes:produtora")
    return render(request, "configuracoes/produtora.html", {
        "dados": dados, "erros": erros, "foco": foco, "ufs": UFS, "nova": atual is None, "menu": "produtora",
    })
