"""Gera os quadros do DER e da UML para o canvas do protótipo (prototipo/canvas/DER.dc.html e prototipo/canvas/UML*.dc.html).

Cada quadro mostra um tipo de diagrama, com a lista à esquerda e a imagem à direita.
Rode depois de gerar os SVGs da UML e os PNGs do DER:

    python3 docs/planejamento/uml/gerar_quadros.py
    python3 docs/planejamento/uml/gerar_quadros.py --canvas <pasta project/ da publicação>

Sem opção, grava em prototipo/canvas/ com caminhos relativos (abrem no computador).
Com --canvas, grava cópias na pasta indicada com os endereços /_blob/ de
prototipo/canvas/canvas-assets.json: o canvas só mostra imagens enviadas como assets.
"""
import json
import re
import sys
from pathlib import Path

UML = Path(__file__).parent
PROTO = UML.parent.parent.parent / "prototipo" / "canvas"
SVG_REL = "../../docs/planejamento/uml/svg/"
DER_REL = "../../docs/planejamento/modelo-de-dados/der/"
DER = [
    ("geral", "DER geral (núcleo)", "visão resumida"),
    ("contas", "Contas e configurações", "contas, configuracoes, cadastros"),
    ("evento", "Evento, sessões e ingressos", "eventos, ingressos"),
    ("kits-cupons", "Kits e cupons", "kits, cupons"),
    ("pedidos", "Pedidos, pagamentos e reembolsos", "pedidos, pagamentos, financeiro"),
    ("portaria", "Portaria", "portaria"),
    ("comunicacao-lgpd", "Comunicação, auditoria e LGPD", "comunicacao, privacidade"),
]

GRUPOS = [
    ("DER", "der:", "DER — modelo de dados",
     "Tabelas do PostgreSQL geradas dos modelos Django (gerar_der.py). Imagem PNG do Mermaid do modelo de dados."),
    ("UMLClasses", "classes-", "Diagramas de classes",
     "Gerados dos modelos Django (gerar_uml_classes.py). Composição = apaga junto (CASCADE)."),
    ("UMLCasosDeUso", "casos-de-uso-", "Casos de uso", "Atores e casos de uso do MVP, com as HUs."),
    ("UMLSequencia", "sequencia-", "Diagramas de sequência",
     "Estoque com UPDATE atômico, aviso de pagamento idempotente e check-in concorrente."),
    ("UMLEstados", "estados-", "Diagramas de estados", "Situações de cada entidade, iguais às choices dos modelos."),
    ("UMLAtividades", "atividade-", "Diagramas de atividades", "Decisões de negócio passo a passo."),
]

HTML = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{titulo}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:focus-visible{{outline:2px solid #1D4ED8;outline-offset:2px}}
body{{margin:0;background:#F4F7FC}}
a{{color:#1D4ED8}}a:hover{{color:#1E40AF}}
</style>
</helmet>
<div style="font-family: Inter, system-ui, sans-serif; color: #0B1533; background: #F4F7FC; min-height: {altura}px">
  <header style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; padding: 16px 32px; background: #FFFFFF; border-bottom: 1px solid #DDE5F2">
    <span style="color: #0D1B4B; font-weight: 800; font-size: 20px; letter-spacing: -0.01em">Gestão de Shows · DER e UML do MVP</span>
    <nav aria-label="Tipos de diagrama" style="display: flex; flex-wrap: wrap; gap: 4px">{nav}</nav>
  </header>
  <main style="display: grid; grid-template-columns: 260px minmax(0, 1fr); gap: 20px; padding: 24px 32px">
    <aside style="background: #FFFFFF; border: 1px solid #DDE5F2; border-radius: 8px; padding: 10px; align-self: start">
      <h1 style="margin: 4px 8px 4px; font-size: 18px; font-weight: 800">{titulo}</h1>
      <p style="margin: 0 8px 10px; font-size: 13px; color: #5F6C88; line-height: 1.45">{descricao}</p>
      <sc-for list="{{{{ itens }}}}" as="d" hint-placeholder-count="{n}">
        <button onClick="{{{{ d.abrir }}}}" style="{{{{ d.estilo }}}}"><span>{{{{ d.titulo }}}}</span><span style="font-size: 12px; color: #5F6C88; font-weight: 500">{{{{ d.hus }}}}</span></button>
      </sc-for>
    </aside>
    <section style="background: #FFFFFF; border: 1px solid #DDE5F2; border-radius: 8px; padding: 16px; min-width: 0">
      <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px">
        <h2 style="margin: 0; font-size: 18px; font-weight: 700">{{{{ atual.titulo }}}}</h2>
        <div style="display: flex; gap: 8px">
          <button onClick="{{{{ ajustar }}}}" style="{{{{ estiloAjustar }}}}">Ajustar à largura</button>
          <button onClick="{{{{ real }}}}" style="{{{{ estiloReal }}}}">Tamanho real</button>
          <a href="{{{{ atual.svg }}}}" target="_blank" rel="noopener" style="min-height: 40px; display: inline-flex; align-items: center; padding: 0 12px; border: 1px solid #CBD5E1; border-radius: 8px; font-size: 13px; font-weight: 600; text-decoration: none">Abrir imagem</a>
        </div>
      </div>
      <div style="{{{{ caixa }}}}">
        <img src="{{{{ atual.svg }}}}" alt="{{{{ atual.titulo }}}}" style="{{{{ imagem }}}}">
      </div>
      <p style="margin: 12px 0 0; font-size: 12px; color: #5F6C88">Fonte: {{{{ atual.fonte }}}}</p>
    </section>
  </main>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1280,"height":{altura}}}}}'>

const D = {dados};
const lado = (on) => 'display:flex;flex-direction:column;align-items:flex-start;gap:2px;width:100%;min-height:44px;padding:8px 10px;border:0;border-radius:8px;text-align:left;font:inherit;font-size:14px;cursor:pointer;background:' + (on ? '#E6EDFA' : 'transparent') + ';color:' + (on ? '#1E3A8A' : '#0B1533') + ';font-weight:' + (on ? '600' : '500');
const pill = (on) => 'min-height:40px;padding:0 12px;border-radius:8px;font:inherit;font-size:13px;cursor:pointer;border:1px solid ' + (on ? '#1D4ED8' : '#CBD5E1') + ';background:' + (on ? '#E6EDFA' : '#FFFFFF') + ';color:' + (on ? '#1E3A8A' : '#0B1533') + ';font-weight:' + (on ? '600' : '500');

class Component extends DCLogic {{
  constructor(p) {{ super(p); this.state = {{ i: 0, real: false }}; }}
  renderVals() {{
    const s = this.state;
    const atual = D[s.i];
    return {{
      itens: D.map((d, i) => ({{ titulo: d.titulo, hus: d.hus, estilo: lado(i === s.i), abrir: () => this.setState({{ i }}) }})),
      atual,
      ajustar: () => this.setState({{ real: false }}),
      real: () => this.setState({{ real: true }}),
      estiloAjustar: pill(!s.real),
      estiloReal: pill(s.real),
      caixa: 'border:1px solid #EEF2F8;border-radius:6px;background:#FFFFFF;overflow:auto;max-height:{caixa}px',
      imagem: s.real ? 'display:block;max-width:none' : 'display:block;width:100%;height:auto;max-height:{caixa}px;object-fit:contain'
    }};
  }}
}}
</script>
</body>
</html>
"""

ALTURA = {"DER": 1000, "UMLClasses": 1000, "UMLCasosDeUso": 1000, "UMLSequencia": 1000, "UMLEstados": 900, "UMLAtividades": 1000}


def itens(prefixo):
    if prefixo == "der:":
        return [{"nome": n, "titulo": t, "hus": h, "img": DER_REL + n + ".png", "chave": f"der/{n}.png",
                 "fonte": "docs/planejamento/modelo-de-dados/README.md (Mermaid)"} for n, t, h in DER]
    dados = []
    for f in sorted((UML / "puml").glob(prefixo + "*.puml")):
        t = re.search(r"^title (.+)$", f.read_text(encoding="utf-8"), re.M).group(1)
        t = re.sub(r"^[^—]+— ", "", t)
        hus = re.search(r"\(([^()]*HU-[^()]*)\)\s*$", t)
        t_curto = re.sub(r"\s*\([^()]*HU-[^()]*\)\s*$", "", t)
        dados.append({"nome": f.stem, "titulo": t_curto, "hus": hus.group(1) if hus else "",
                      "img": SVG_REL + f.stem + ".svg", "chave": f"uml/{f.stem}.svg",
                      "fonte": f"docs/planejamento/uml/puml/{f.stem}.puml"})
    # a visão geral dos pacotes primeiro
    dados.sort(key=lambda d: (d["nome"] != "classes-pacotes", d["nome"]))
    return dados


def main():
    canvas_dir = None
    if "--canvas" in sys.argv:
        canvas_dir = Path(sys.argv[sys.argv.index("--canvas") + 1])
        blobs = json.loads((PROTO / "canvas-assets.json").read_text(encoding="utf-8"))
    destino = canvas_dir or PROTO
    quadros = {}
    for nome, prefixo, titulo, descricao in GRUPOS:
        dados = itens(prefixo)
        for d in dados:
            if canvas_dir:
                d["img"] = blobs[d["chave"]]
            d["svg"] = d.pop("img")
            del d["chave"]
        nav = "".join(
            f'<a href="{n}.dc.html" style="padding: 10px 14px; border-radius: 8px; font-size: 14px; text-decoration: none; '
            + ("background: #E6EDFA; color: #1E3A8A; font-weight: 600" if n == nome else "color: #5F6C88; font-weight: 500")
            + f'">{rot}</a>'
            for n, rot in [(g[0], "DER" if g[0] == "DER" else g[2].replace("Diagramas de ", "").capitalize()) for g in GRUPOS])
        altura = ALTURA[nome]
        html = HTML.format(titulo=titulo, descricao=descricao, nav=nav, n=len(dados), altura=altura,
                           caixa=altura - 230, dados=json.dumps(dados, ensure_ascii=False))
        (destino / f"{nome}.dc.html").write_text(html, encoding="utf-8")
        quadros[nome] = (titulo, len(dados), altura)
    # posição no canvas: duas linhas abaixo da operação do evento
    canvas_p = PROTO / "canvas.json"
    canvas = json.loads(canvas_p.read_text(encoding="utf-8"))
    y0 = 7300
    canvas["notes"]["t7"] = {"x": 0, "y": y0 - 260, "text": "Modelo de dados (DER) e UML do MVP",
                             "kind": "title1", "maxW": 4000}
    for i, (nome, (titulo, n, altura)) in enumerate(quadros.items()):
        arq = f"{nome}.dc.html"
        rotulo = f"{titulo} ({n})" if nome == "DER" else f"UML · {titulo} ({n})"
        canvas["boards"][arq] = {"x": (i % 3) * 1360, "y": y0 + (i // 3) * 1120, "w": 1280, "h": altura,
                                 "title": rotulo, "expand": "fill", "is_interactive": True}
    canvas["order"] = [a for a in canvas["order"] if a not in {f"{n}.dc.html" for n in quadros}] + [f"{n}.dc.html" for n in quadros]
    canvas_p.write_text(json.dumps(canvas, ensure_ascii=False), encoding="utf-8")
    if canvas_dir:
        (canvas_dir / "canvas.json").write_text(json.dumps(canvas, ensure_ascii=False), encoding="utf-8")
    print(len(quadros), "quadros em", destino)


if __name__ == "__main__":
    main()
