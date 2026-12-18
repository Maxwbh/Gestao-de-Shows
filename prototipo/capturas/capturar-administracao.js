// Captura cada tela de prototipo/administracao/administracao.html (rota #código) e o formulário de edição.
// Uso: node prototipo/capturas/capturar-administracao.js <pasta-de-saída>
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const file = path.join(__dirname, '..', 'administracao', 'administracao.html'); const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const src = fs.readFileSync(file, 'utf8'); const ids = eval(src.match(/const screens=(\[.*?\]\]);/s)[1]).map(r => r[0]);
(async () => {
  const b = await chromium.launch();
  for (const id of ids.concat(['A01-editar'])) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
    const screen = id.replace('-editar', '');
    await page.goto('file://' + file + '#' + screen); await page.waitForTimeout(300);
    if (id.endsWith('-editar')) { await page.click('#new'); await page.waitForTimeout(300); }
    await page.evaluate(() => document.fonts.ready);
    const h = id.endsWith('-editar') ? 800 : await page.evaluate(() => {
      let m = 0; for (const e of document.querySelectorAll('.card > *')) { if (e.offsetParent && e.textContent.trim()) m = Math.max(m, e.getBoundingClientRect().bottom); }
      return Math.max(600, Math.ceil(m + 48)); });
    await page.setViewportSize({ width: 1280, height: h }); await page.waitForTimeout(100);
    await page.screenshot({ path: path.join(out, id + '.png') });
    console.log(id, errs.length ? 'ERR ' + errs.join(' | ') : 'ok'); await ctx.close();
  }
  await b.close();
})();
