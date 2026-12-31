"""Gera o kit de campo da validação com pessoas a partir das tarefas de ../validacao-com-pessoas.md.

Uso, na raiz do repositório:
    pip install openpyxl
    python3 docs/planejamento/validacao/gerar_kit.py

Saída nesta pasta: cartoes-tarefas.html e ficha-observador.html (para imprimir), termo-gravacao.html e
resultados-validacao.xlsx (com fórmulas). Com o Node e o Playwright instalados, gera também o PDF de cada HTML.
Rode de novo sempre que as tarefas do roteiro mudarem: o texto dos cartões vem de lá.
"""
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

PASTA = Path(__file__).resolve().parent
ROTEIRO = PASTA.parent / "validacao-com-pessoas.md"
GRUPOS = {"Administrador": "Administrador", "Produtor": "Produtor", "Financeiro": "Financeiro",
          "Comprador": "Comprador", "Portaria e Bilheteria": "Portaria e Bilheteria"}
LINHAS_RESULTADOS = 300
COR = {"tinta": "0B1533", "azul": "1D4ED8", "linha": "D5DBE7", "fundo": "F3F5FA"}


def limpar(texto):
    """Tira links e negrito do Markdown; o cartão é lido por quem participa."""
    texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto)
    return texto.replace("**", "").replace("`", "").strip()


def tarefas():
    """Lê as tabelas da seção 4: grupo, código, fala (o que vai entre aspas), nota ao facilitador, conclui e observar."""
    grupo, lista = None, []
    secao4 = ROTEIRO.read_text(encoding="utf-8").split("## 4.", 1)[1].split("\n## ", 1)[0]
    for linha in secao4.splitlines():
        if linha.startswith("### "):
            grupo = GRUPOS.get(linha[4:].split("(")[0].strip())
            continue
        m = re.match(r"\| ([A-Z]{2}\d+[a-z]?) \| (.+?) \| (.+?) \| (.+?) \|$", linha)
        if not (m and grupo):
            continue
        codigo, tarefa, conclui, observar = m.groups()
        falas = re.findall(r'"([^"]+)"', tarefa)
        nota = limpar(re.sub(r'"[^"]+"', "", tarefa)).strip(" .")
        lista.append({"grupo": grupo, "codigo": codigo, "fala": " ".join(falas) or limpar(tarefa),
                      "nota": re.sub(r"\(\s*\)", "", nota).strip(), "conclui": limpar(conclui),
                      "observar": limpar(observar)})
    if not lista:
        raise SystemExit("Nenhuma tarefa encontrada na seção 4 do roteiro.")
    return lista


ESTILO = """
@page { size: A4; margin: 14mm; }
body { font-family: "Inter", system-ui, sans-serif; color: #0B1533; margin: 0; }
h1 { font-size: 18px; margin: 0 0 4px; } h2 { font-size: 15px; margin: 18px 0 6px; }
.apoio { color: #4B5875; font-size: 12px; }
.cartoes { display: grid; grid-template-columns: 1fr 1fr; gap: 10mm; }
.cartao { border: 1px dashed #7D8BA5; border-radius: 10px; padding: 8mm; min-height: 58mm; break-inside: avoid;
          display: flex; flex-direction: column; justify-content: space-between; }
.cartao .fala { font-size: 19px; line-height: 1.4; margin: 0; }
.cartao .rodape { font-size: 11px; color: #4B5875; display: flex; justify-content: space-between; margin-top: 6mm; }
.quebra { break-before: page; }
table { width: 100%; border-collapse: collapse; font-size: 11px; }
th, td { border: 1px solid #B9C2D3; padding: 5px 6px; vertical-align: top; text-align: left; }
th { background: #F3F5FA; }
.caixa { display: inline-block; width: 10px; height: 10px; border: 1px solid #0B1533; margin-right: 3px; vertical-align: -1px; }
.escala span { display: inline-block; width: 15px; text-align: center; border: 1px solid #B9C2D3; margin-right: 1px; }
.campo { height: 34px; } .linha-assinatura { border-top: 1px solid #0B1533; width: 70mm; margin-top: 18mm; padding-top: 3px; font-size: 12px; }
.termo p, .termo li { font-size: 14px; line-height: 1.5; }
"""


def pagina(titulo, corpo):
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{html.escape(titulo)}</title>'
            f"<style>{ESTILO}</style></head><body>{corpo}</body></html>")


def cartoes(lista):
    """Um cartão por tarefa, dois por linha: o facilitador lê e entrega; o cartão não cita botões nem menus."""
    partes = []
    for grupo in dict.fromkeys(t["grupo"] for t in lista):
        do_grupo = [t for t in lista if t["grupo"] == grupo]
        blocos = "".join(
            f'<section class="cartao"><p class="fala">{html.escape(t["fala"])}</p>'
            f'<div class="rodape"><span>{html.escape(grupo)}</span><strong>{t["codigo"]}</strong></div></section>'
            for t in do_grupo)
        quebra = ' class="quebra"' if partes else ""
        partes.append(f'<h1{quebra}>Cartões de tarefa · {html.escape(grupo)}</h1>'
                      f'<p class="apoio">Recorte e entregue um por vez, depois de ler em voz alta. Dados fictícios.</p>'
                      f'<div class="cartoes">{blocos}</div>')
    return pagina("Cartões de tarefa · validação com pessoas", "".join(partes))


def ficha(lista):
    """Uma folha por grupo para o observador: conclusão, tempo, nota, erros e frases (sem dados pessoais)."""
    partes = []
    for grupo in dict.fromkeys(t["grupo"] for t in lista):
        linhas = "".join(
            f"<tr><td><strong>{t['codigo']}</strong></td>"
            f"<td>{html.escape(t['conclui'])}{'<br><span class=apoio>' + html.escape(t['nota']) + '</span>' if t['nota'] else ''}</td>"
            f"<td>{html.escape(t['observar'])}</td>"
            "<td><span class=caixa></span>Sozinho<br><span class=caixa></span>Com ajuda<br><span class=caixa></span>Não concluiu</td>"
            "<td>início ____<br>fim ____</td>"
            "<td class=escala>" + "".join(f"<span>{n}</span>" for n in range(1, 8)) + "</td>"
            "<td class=campo></td><td class=campo></td></tr>"
            for t in lista if t["grupo"] == grupo)
        quebra = ' class="quebra"' if partes else ""
        partes.append(
            f'<h1{quebra}>Ficha do observador · {html.escape(grupo)}</h1>'
            '<p class="apoio">Participante: P____ · Data: ____/____/______ · Versão: ________ · Aparelho: ____________ · '
            'Anote só o código do participante, sem nome. Gravidade: Alta (impede, perde dinheiro ou acesso, ação errada sem '
            'perceber) · Média (conclui com ajuda, demora ou erro corrigido) · Baixa (incômodo, texto pouco claro).</p>'
            "<table><thead><tr><th>#</th><th>Conclui quando</th><th>Observar</th><th>Conclusão</th><th>Tempo</th>"
            "<th>Nota (1 a 7)</th><th>Erros e caminhos errados</th><th>Frases (palavra por palavra) e gravidade</th></tr></thead>"
            f"<tbody>{linhas}</tbody></table>"
            '<h2>Fechamento</h2><table><tbody><tr><th style="width:38%">O que foi mais confuso?</th><td class=campo></td></tr>'
            "<tr><th>O que esperava que tivesse e não tinha?</th><td class=campo></td></tr>"
            "<tr><th>Usaria isso no dia do espetáculo?</th><td class=campo></td></tr></tbody></table>")
    paisagem = ("<style>@page { size: A4 landscape; } .escala { white-space: nowrap; } td:nth-child(4) { white-space: nowrap; }"
                "th:nth-child(1) { width: 4%; } th:nth-child(2) { width: 17%; } th:nth-child(3) { width: 20%; }"
                "th:nth-child(7), th:nth-child(8) { width: 19%; } .campo { height: 46px; }</style>")
    return pagina("Ficha do observador · validação com pessoas", paisagem + "".join(partes))


def termo():
    return pagina("Autorização de gravação · validação com pessoas", """
<div class="termo">
<h1>Autorização de gravação da tela</h1>
<p class="apoio">Rodada de validação do sistema Gestão de Shows · Escola de Dança Expressar</p>
<p>Esta sessão testa o sistema, não a pessoa. Para não perder detalhes, pedimos para gravar <strong>a tela e a voz</strong>
durante as tarefas. O rosto não é gravado.</p>
<ul>
<li>Os dados usados nas tarefas são fictícios: e-mail e CPF de teste, entregues por quem conduz. Não digite dados seus.</li>
<li>Nas anotações, você aparece só como um código (P1, P2…), sem nome.</li>
<li>A gravação fica com a Escola de Dança Expressar, serve só para melhorar o sistema e é apagada depois do relatório
da rodada.</li>
<li>Você pode não autorizar, parar a gravação ou desistir da sessão a qualquer momento, sem dar motivo.</li>
</ul>
<p><span class="caixa"></span> Autorizo a gravação da tela e da voz nesta sessão.<br>
<span class="caixa"></span> Não autorizo a gravação; participo só com anotações.</p>
<p>Código do participante: P______ &nbsp;&nbsp; Data: ____/____/______</p>
<div class="linha-assinatura">Assinatura do participante</div>
<div class="linha-assinatura">Quem conduziu a sessão</div>
<p class="apoio">Guarde esta folha separada das fichas do observador, para que o código P não fique ligado ao nome.</p>
</div>""")


def planilha(lista, destino):
    """Resultados (uma linha por pessoa e tarefa), Resumo com fórmulas, Problemas agrupados e a lista de tarefas."""
    wb = Workbook()
    fino = Side(style="thin", color=COR["linha"])
    borda = Border(left=fino, right=fino, top=fino, bottom=fino)
    cab = Font(bold=True, color="FFFFFF")
    cab_fundo = PatternFill("solid", fgColor=COR["tinta"])
    entrada = Font(color="0000FF")

    def cabecalho(ws, nomes, larguras):
        for i, (nome, largura) in enumerate(zip(nomes, larguras, strict=True), 1):
            c = ws.cell(row=1, column=i, value=nome)
            c.font, c.fill, c.border = cab, cab_fundo, borda
            c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.column_dimensions[get_column_letter(i)].width = largura
        ws.freeze_panes = "A2"

    # Tarefas (do roteiro): fonte das listas da aba Resultados.
    wt = wb.active
    wt.title = "Tarefas"
    cabecalho(wt, ["Tarefa", "Grupo", "O que se lê", "Conclui quando", "Observar"], [9, 22, 60, 45, 50])
    for r, t in enumerate(lista, 2):
        for col, v in enumerate([t["codigo"], t["grupo"], t["fala"], t["conclui"], t["observar"]], 1):
            c = wt.cell(row=r, column=col, value=v)
            c.alignment, c.border = Alignment(wrap_text=True, vertical="top"), borda
    ultima_tarefa = len(lista) + 1

    # Resultados: o observador preenche (azul); Grupo vem da tarefa.
    wr = wb.create_sheet("Resultados", 0)
    cabecalho(wr, ["Participante", "Tarefa", "Grupo", "Conclusão", "Tempo (min)", "Nota (1 a 7)", "Problema observado",
                   "Gravidade", "Problema (nome curto, para juntar iguais)", "Data", "Versão", "Ambiente"],
              [12, 9, 20, 15, 11, 11, 48, 11, 30, 12, 10, 14])
    for r in range(2, LINHAS_RESULTADOS + 2):
        wr.cell(row=r, column=3, value=f'=IF(B{r}="","",IFERROR(INDEX(Tarefas!$B$2:$B${ultima_tarefa},'
                                       f'MATCH(B{r},Tarefas!$A$2:$A${ultima_tarefa},0)),"Tarefa?"))')
        for col in (1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12):
            wr.cell(row=r, column=col).font = entrada
        wr.cell(row=r, column=10).number_format = "dd/mm/yyyy"
        wr.cell(row=r, column=5).number_format = "0.0"
    fim = LINHAS_RESULTADOS + 1
    for formula, alvo in [(f'"Sozinho,Com ajuda,Não concluiu"', f"D2:D{fim}"), ('"Alta,Média,Baixa"', f"H2:H{fim}"),
                          (f"=Tarefas!$A$2:$A${ultima_tarefa}", f"B2:B{fim}")]:
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        dv.add(alvo)
        wr.add_data_validation(dv)
    nota = DataValidation(type="whole", operator="between", formula1="1", formula2="7", allow_blank=True,
                          error="Nota de 1 a 7", errorTitle="Nota")
    nota.add(f"F2:F{fim}")
    wr.add_data_validation(nota)
    wr.conditional_formatting.add(f"H2:H{fim}", FormulaRule(formula=['H2="Alta"'], fill=PatternFill("solid", fgColor="FDECEC")))
    exemplo = ["P0 (exemplo, apague)", lista[0]["codigo"], None, "Com ajuda", 3.5, 5,
               "Procurou o botão no topo antes de achar no menu da lista", "Média", "Acesso escondido no menu"]
    for col, v in enumerate(exemplo, 1):
        if v is not None:
            wr.cell(row=2, column=col, value=v)

    # Resumo por grupo: tudo em fórmula sobre a aba Resultados.
    ws = wb.create_sheet("Resumo", 1)
    rng = lambda col: f"Resultados!${col}$2:${col}${fim}"  # noqa: E731
    cabecalho(ws, ["Grupo", "Participantes", "Tarefas feitas", "Sozinho", "Com ajuda", "Não concluiu",
                   "Taxa de conclusão (sozinho)", "Taxa de conclusão (com ajuda)", "Nota média", "Tempo médio (min)",
                   "Problemas Alta", "Problemas Média", "Problemas Baixa"],
              [22, 13, 13, 10, 11, 12, 16, 16, 11, 14, 12, 13, 13])
    grupos = list(dict.fromkeys(t["grupo"] for t in lista))
    for r, g in enumerate(grupos + ["Total"], 2):
        ws.cell(row=r, column=1, value=g).font = Font(bold=g == "Total")
        filtro = f'{rng("C")},$A{r}' if g != "Total" else None
        if g == "Total":
            a, b = 2, len(grupos) + 1
            for col in (2, 3, 4, 5, 6, 11, 12, 13):
                L = get_column_letter(col)
                ws.cell(row=r, column=col, value=f"=SUM({L}{a}:{L}{b})")
            ws.cell(row=r, column=9, value=f'=IFERROR(AVERAGE({rng("F")}),"—")')
            ws.cell(row=r, column=10, value=f'=IFERROR(AVERAGE({rng("E")}),"—")')
        else:
            # Participantes distintos do grupo: soma de 1/contagem de cada participante no grupo.
            ws.cell(row=r, column=2, value=f'=SUMPRODUCT(({rng("C")}=$A{r})*({rng("A")}<>"")/'
                                           f'COUNTIFS({rng("A")},{rng("A")}&"",{rng("C")},{rng("C")}&""))')
            ws.cell(row=r, column=3, value=f'=COUNTIFS({filtro},{rng("D")},"<>")')
            for col, valor in ((4, "Sozinho"), (5, "Com ajuda"), (6, "Não concluiu")):
                ws.cell(row=r, column=col, value=f'=COUNTIFS({filtro},{rng("D")},"{valor}")')
            ws.cell(row=r, column=9, value=f'=IFERROR(AVERAGEIFS({rng("F")},{filtro}),"—")')
            ws.cell(row=r, column=10, value=f'=IFERROR(AVERAGEIFS({rng("E")},{filtro}),"—")')
            for col, valor in ((11, "Alta"), (12, "Média"), (13, "Baixa")):
                ws.cell(row=r, column=col, value=f'=COUNTIFS({filtro},{rng("H")},"{valor}")')
        ws.cell(row=r, column=7, value=f'=IFERROR(D{r}/C{r},"—")').number_format = "0%"
        ws.cell(row=r, column=8, value=f'=IFERROR((D{r}+E{r})/C{r},"—")').number_format = "0%"
        ws.cell(row=r, column=9).number_format = "0.0"
        ws.cell(row=r, column=10).number_format = "0.0"
        for col in range(1, 14):
            ws.cell(row=r, column=col).border = borda
    meta = len(grupos) + 4
    ws.cell(row=meta, column=1, value="Pronta quando").font = Font(bold=True)
    ws.cell(row=meta, column=2, value="cada grupo com 3 pessoas ou mais (2 na Portaria e Bilheteria) e os problemas Alta "
                                      "com correção ou decisão registrada.")
    ws.cell(row=meta + 1, column=1, value="Participantes")
    ws.cell(row=meta + 1, column=2, value="conta pessoas distintas por grupo (pelo código P), não linhas.")

    # Por tarefa: onde as pessoas travam.
    wp = wb.create_sheet("Por tarefa", 2)
    cabecalho(wp, ["Tarefa", "Grupo", "Feitas", "Sozinho", "Taxa (sozinho)", "Nota média", "Tempo médio (min)",
                   "Problemas Alta"], [9, 22, 9, 10, 14, 11, 16, 14])
    for r, t in enumerate(lista, 2):
        f = f'{rng("B")},$A{r}'
        valores = [t["codigo"], t["grupo"], f'=COUNTIFS({f},{rng("D")},"<>")', f'=COUNTIFS({f},{rng("D")},"Sozinho")',
                   f'=IFERROR(D{r}/C{r},"—")', f'=IFERROR(AVERAGEIFS({rng("F")},{f}),"—")',
                   f'=IFERROR(AVERAGEIFS({rng("E")},{f}),"—")', f'=COUNTIFS({f},{rng("H")},"Alta")']
        for col, v in enumerate(valores, 1):
            c = wp.cell(row=r, column=col, value=v)
            c.border = borda
        wp.cell(row=r, column=5).number_format = "0%"
        wp.cell(row=r, column=6).number_format = "0.0"
        wp.cell(row=r, column=7).number_format = "0.0"

    # Instruções.
    wi = wb.create_sheet("Como usar", 0)
    wi.column_dimensions["A"].width = 110
    textos = ["Planilha de resultados · validação com pessoas (dados fictícios; sem nome de participante)",
              "1. Em Resultados, uma linha por pessoa e tarefa. Preencha as colunas em azul; Grupo vem sozinho da tarefa.",
              "2. Conclusão: Sozinho, Com ajuda ou Não concluiu. Nota: 1 (muito difícil) a 7 (muito fácil). "
              "Gravidade: Alta, Média ou Baixa (critérios na seção 5 do roteiro).",
              "3. Dê o mesmo nome curto aos problemas iguais (coluna I) para contar em quantas pessoas apareceram: "
              "use um filtro ou uma tabela dinâmica nessa coluna.",
              "4. Resumo e Por tarefa se calculam sozinhos. Apague a linha de exemplo (P0) antes da rodada.",
              "5. Cada problema Alta, ou Média visto em 2 pessoas ou mais, vira uma issue sem dados pessoais.",
              "Gerada por docs/planejamento/validacao/gerar_kit.py a partir das tarefas do roteiro."]
    for r, t in enumerate(textos, 1):
        c = wi.cell(row=r, column=1, value=t)
        c.alignment = Alignment(wrap_text=True)
        if r == 1:
            c.font = Font(bold=True, size=13)
    wb.active = 0
    wb.save(destino)


def pdfs(arquivos):
    """Imprime cada HTML em PDF com o Chromium do Playwright, se houver Node; sem ele, ficam só os HTML."""
    if not shutil.which("node"):
        print("Sem Node: PDFs não gerados (os HTML imprimem direto do navegador).")
        return
    script = ("const { chromium } = require('playwright');(async () => { const b = await chromium.launch();"
              "const p = await b.newPage(); for (const [a, s] of JSON.parse(process.argv[2])) {"
              "await p.goto('file://' + a); await p.pdf({ path: s, format: 'A4', printBackground: true,"
              "preferCSSPageSize: true }); } await b.close(); })();")
    import json

    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write(script)
    pares = [[str(a), str(a.with_suffix(".pdf"))] for a in arquivos]
    subprocess.run(["node", f.name, json.dumps(pares)], check=True)


def main():
    lista = tarefas()
    arquivos = []
    for nome, conteudo in (("cartoes-tarefas", cartoes(lista)), ("ficha-observador", ficha(lista)),
                           ("termo-gravacao", termo())):
        caminho = PASTA / f"{nome}.html"
        caminho.write_text(conteudo, encoding="utf-8")
        arquivos.append(caminho)
    planilha(lista, PASTA / "resultados-validacao.xlsx")
    pdfs(arquivos)
    print(f"{len(lista)} tarefas · kit em {PASTA}")


if __name__ == "__main__":
    main()
