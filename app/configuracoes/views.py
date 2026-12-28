"""Configurações › Produtora (S01, HU-003) e Conta de recebimento (S02, HU-007). Só o Administrador (HU-005)."""
from django.contrib import messages
from django.shortcuts import redirect, render

from cadastros.servicos import UFS
from contas.permissoes import exige
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi

from . import conta, servicos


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


@exige("configuracoes")
def conta_recebimento(request):
    """S02 (HU-007): salvar pede a senha de novo; testar cria e cancela um Pix de R$ 0,01."""
    atual = conta.atual()
    dados, erros = conta.dados_de(atual), {}
    if request.method == "POST":
        acao = request.POST.get("acao")
        if acao == "testar":
            atual, erro = conta.testar(request.user)
            if erro:
                messages.error(request, erro)
            else:
                messages.success(request, "Conexão testada: Pix de R$ 0,01 criado e cancelado. Conta conectada.")
            return redirect("configuracoes:conta_recebimento")
        dados = conta.ler(request.POST, request.FILES)
        if acao == "salvar":
            erros = conta.validar(dados, atual)
            if not request.user.check_password(request.POST.get("senha_atual", "")):
                erros["senha_atual"] = "Senha incorreta. Toda alteração da conta pede a sua senha."
            if not erros:
                try:
                    salvo = conta.salvar(dados, request.user)
                except (RecusaDaApi, FalhaTemporaria, RuntimeError) as e:
                    erros["certificado"] = f"O banco não aceitou as credenciais: {e}"
                else:
                    if salvo.situacao == salvo.Situacao.NAO_TESTADA:
                        messages.success(request, "Conta salva. Agora use Testar conexão.")
                    else:
                        messages.success(request, "Conta salva.")
                    return redirect("configuracoes:conta_recebimento")
    situacoes, linhas = conta.grade(dados)
    linha_certificado, certificado_atencao = conta.certificado(atual)
    return render(request, "configuracoes/conta_recebimento.html", {
        "dados": dados, "erros": erros, "conta": atual, "bancos": conta.BANCOS, "ambientes": conta.AMBIENTES,
        "situacoes": situacoes, "linhas": linhas, "exemplo": conta.EXEMPLO, "parcelas": range(1, 13),
        "parcelas_pix_automatico": range(2, 7),
        "linha_certificado": linha_certificado, "certificado_atencao": certificado_atencao, "menu": "conta",
        "orientacao": conta.orientacao(atual),
        # MS-UX03: conta conectada abre só com o resumo; cada seção abre sob demanda (com erro, tudo aberto).
        "recolher": bool(atual and atual.situacao == atual.Situacao.CONECTADA and not erros),
        "resumos": conta.resumos(atual),
    })


CORES_CATALOGO = [("--ms-marinho", "Marinho · topo"), ("--ms-acao", "Ação · botão principal e links"),
                  ("--ms-tinta", "Tinta · títulos"), ("--ms-texto", "Texto"), ("--ms-apoio", "Apoio · dicas"),
                  ("--ms-linha", "Linha · divisores"), ("--ms-borda-campo", "Borda de campo"),
                  ("--ms-nevoa", "Névoa · fundos"), ("--ms-informacao", "Informação"), ("--ms-sucesso", "Sucesso"),
                  ("--ms-alerta", "Alerta"), ("--ms-erro", "Erro")]


@exige("configuracoes")
def componentes(request):
    """Catálogo de componentes (MS-UX14): referência viva do padrão M&S, feita com as classes reais da aplicação."""
    return render(request, "configuracoes/componentes.html", {"menu": "componentes", "cores": CORES_CATALOGO})
