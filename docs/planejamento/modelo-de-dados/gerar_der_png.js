// Gera os PNGs do DER (der/*.png) a partir dos blocos Mermaid do README.md.
// Uso: NODE_PATH=<node_modules com playwright e mermaid> node gerar_der_png.js
// Os PNGs são usados nos quadros do canvas do protótipo (o canvas não desenha Mermaid).
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const md = fs.readFileSync(path.join(__dirname, 'README.md'), 'utf8');
const blocos = [...md.matchAll(/<!-- der:([a-z-]+):inicio -->[\s\S]*?```mermaid\n([\s\S]*?)```[\s\S]*?<!-- der:\1:fim -->/g)]
  .map(m => ({ nome: m[1], codigo: m[2] }));
const mermaidJs = require.resolve('mermaid/dist/mermaid.min.js');
const saida = path.join(__dirname, 'der');
fs.mkdirSync(saida, { recursive: true });

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2 });
  await p.setContent('<html><body style="margin:0;background:#FFFFFF"></body></html>');
  await p.addScriptTag({ path: mermaidJs });
  for (const { nome, codigo } of blocos) {
    await p.evaluate(async ({ nome, codigo }) => {
      mermaid.initialize({
        startOnLoad: false, theme: 'base', er: { useMaxWidth: false },
        themeVariables: {
          fontFamily: 'Inter, Arial, sans-serif', primaryColor: '#E8EEFB', primaryBorderColor: '#1D4ED8',
          primaryTextColor: '#0B1533', lineColor: '#3D4B6B', tertiaryColor: '#F4F7FC'
        }
      });
      document.body.innerHTML = '';
      const r = await mermaid.render('der-' + nome, codigo);
      document.body.insertAdjacentHTML('beforeend', '<div id="w" style="display:inline-block;padding:16px;background:#FFFFFF">' + r.svg + '</div>');
    }, { nome, codigo });
    await (await p.$('#w')).screenshot({ path: path.join(saida, nome + '.png') });
    console.log(nome);
  }
  await b.close();
})();
