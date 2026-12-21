"""Gera o PDF de cada manual (docs/manuais/pdf/), com os prints e os fluxos desenhados.

Uso, na raiz do repositório:
    pip install markdown pillow
    python3 docs/manuais/gerar_pdf.py

Precisa do Node com o Playwright (Chromium) e de internet para baixar o Mermaid uma vez.
"""
import json
import re
import subprocess
import tempfile
import unicodedata
import urllib.request
from datetime import date
from pathlib import Path

import markdown
from PIL import Image

PASTA = Path(__file__).resolve().parent
SAIDA = PASTA / "pdf"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"
MANUAIS = ["README", "administrador", "produtor", "financeiro", "portaria", "bilheteria", "cliente", "faq"]
NOMES = {"README": "manuais-indice"}


def ancora(texto, separador="-"):
    """Mesmo id que o GitHub dá ao título: minúsculas, sem pontuação, espaços viram hífen."""
    texto = unicodedata.normalize("NFC", texto).strip().lower()
    texto = re.sub(r"[^\w\- ]", "", texto)
    return texto.replace(" ", separador)


def pdf_de(nome):
    return NOMES.get(nome, f"manual-{nome}" if nome != "faq" else "faq") + ".pdf"


def reduzir(corpo, tmp):
    """Prints em JPEG de até 1400 px só no PDF: o arquivo fica leve e a leitura não muda."""
    def trocar(m):
        origem = (PASTA / m.group(2)).resolve()
        destino = Path(tmp) / (origem.stem + ".jpg")
        if not destino.exists():
            im = Image.open(origem).convert("RGB")
            if im.width > 1400:
                im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
            im.save(destino, "JPEG", quality=82, optimize=True)
        return f'{m.group(1)}"{destino.as_uri()}"'
    return re.sub(r'(src=)"(\.\./imagens/[^"]+\.png)"', trocar, corpo)


def para_html(nome):
    texto = (PASTA / f"{nome}.md").read_text(encoding="utf-8")
    corpo = markdown.markdown(texto, extensions=["tables", "fenced_code", "toc"], extension_configs={"toc": {"slugify": ancora}})
    # Fluxos: o bloco ```mermaid vira um desenho.
    corpo = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',
                   lambda m: '<div class="mermaid">' + m.group(1).replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&") + "</div>",
                   corpo, flags=re.S)
    # Links entre manuais apontam para o PDF do outro manual.
    corpo = re.sub(r'href="([A-Za-z]+)\.md(#[^"]*)?"', lambda m: f'href="{pdf_de(m.group(1))}{m.group(2) or ""}"', corpo)
    titulo = re.search(r"^# (.+)$", texto, re.M).group(1)
    return titulo, corpo


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm; }
body { font-family: "Inter", "Segoe UI", Arial, sans-serif; color: #0f1b3d; font-size: 10.5pt; line-height: 1.5; }
.capa { border-bottom: 3px solid #1d4ed8; padding-bottom: 8mm; margin-bottom: 8mm; }
.capa p { margin: 0; color: #475569; }
.capa .produto { font-weight: 700; color: #0f1b3d; font-size: 12pt; }
h1 { font-size: 22pt; margin: 4mm 0 2mm; }
h2 { font-size: 15pt; margin-top: 9mm; border-bottom: 1px solid #e2e8f0; padding-bottom: 1.5mm; break-after: avoid; }
h3 { font-size: 12pt; break-after: avoid; }
a { color: #1d4ed8; text-decoration: none; }
code { background: #f1f5f9; padding: 0 3px; border-radius: 3px; font-size: 9.5pt; }
table { border-collapse: collapse; width: 100%; margin: 3mm 0; break-inside: avoid; font-size: 9.5pt; }
th, td { border: 1px solid #e2e8f0; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #f1f5f9; }
img { max-width: 100%; max-height: 225mm; height: auto; display: block; margin: 3mm auto; border: 1px solid #e2e8f0; border-radius: 4px; break-inside: avoid; }
p > img + img { display: inline-block; margin: 2mm; }
blockquote { border-left: 4px solid #f59e0b; background: #fffbeb; margin: 3mm 0; padding: 2mm 4mm; }
.mermaid { text-align: center; margin: 4mm 0; break-inside: avoid; }
.mermaid svg { max-width: 100%; max-height: 215mm; height: auto; }
li { margin: 1mm 0; }
"""


def pagina(titulo, corpo, mermaid_js):
    hoje = date.today().strftime("%d/%m/%Y")
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{titulo}</title>
<base href="{PASTA.as_uri()}/"><style>{CSS}</style></head><body>
<div class="capa"><p class="produto">Gestão de Shows · Escola de Dança Expressar</p>
<p>Manual do usuário · atualizado em {hoje} · dados fictícios da demonstração</p></div>
{corpo}
<script>{mermaid_js}</script>
<script>mermaid.initialize({{startOnLoad: false, theme: "neutral", flowchart: {{useMaxWidth: true}}}});
mermaid.run().then(() => document.body.dataset.pronto = "1");</script>
</body></html>"""


NODE = r"""
const { chromium } = require('playwright');
const trabalhos = JSON.parse(process.argv[1]);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const [html, pdf] of trabalhos) {
    await p.goto('file://' + html);
    await p.waitForSelector('body[data-pronto="1"]', { timeout: 30000 });
    await p.pdf({ path: pdf, format: 'A4', printBackground: true, displayHeaderFooter: true,
      headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-size:8px;color:#64748b;width:100%;padding:0 16mm;display:flex;justify-content:space-between">' +
        '<span>Gestão de Shows · M&amp;S do Brasil</span><span><span class="pageNumber"></span> de <span class="totalPages"></span></span></div>',
      margin: { top: '18mm', bottom: '20mm', left: '16mm', right: '16mm' } });
    console.log(pdf);
  }
  await b.close();
})();
"""


def main():
    SAIDA.mkdir(exist_ok=True)
    with urllib.request.urlopen(MERMAID) as r:
        mermaid_js = r.read().decode("utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        trabalhos = []
        for nome in MANUAIS:
            titulo, corpo = para_html(nome)
            corpo = reduzir(corpo, tmp)
            html = Path(tmp) / f"{nome}.html"
            html.write_text(pagina(titulo, corpo, mermaid_js), encoding="utf-8")
            trabalhos.append([str(html), str(SAIDA / pdf_de(nome))])
        subprocess.run(["node", "-e", NODE, json.dumps(trabalhos)], check=True)


if __name__ == "__main__":
    main()
