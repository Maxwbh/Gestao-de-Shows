// Rodada de teste do Resumo do kit: preenche o formulário de Novo kit em vários cenários e compara o resumo
// mostrado com o esperado. Uso: node rodada.js [base] [pasta de saída]. Base de demonstração, dados fictícios.
// Evento: Mostra de Dança Contemporânea Expressar (Inteira R$ 50,00), com a venda de ingressos fechada.
const { chromium } = require('playwright');
const fs = require('fs');
const base = process.argv[2] || 'http://127.0.0.1:8041';
const saida = process.argv[3] || __dirname;

// Cada cenário: o que preencher e, por campo do resumo, o texto esperado (exato) ou /regex/.
// cupons: [quantidade, tipo, valor]; tipo: percentual | valor_ingresso | a_definir.
const CENARIOS = [
  { id: 'R01', nome: 'Modelo Expressar: 5 × 100% + 10 × a definir', modelo: 'expressar', dados: { preco: '150,00', quantidade: '30' },
    esperado: { destaque: 'Gera 2 cupons por kit', composicao: /^100% \(ingresso gratuito\) × 5 usos \+ desconto a definir × 10 usos/,
      codigo: 'MOSTRA-XXXXX', preco: 'R$ 150,00', potencial: /30 kits à venda · até R\$ 4\.500,00/,
      maximo: 'Não dá para calcular: Cupom 2 sem desconto definido', conta: ['Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00', 'Cupom 2: desconto a definir × 10'],
      aviso: /venda de ingressos não abre/, previa: ['Inteira R$ 50,00 → paga R$ 0,00 por uso', ''] } },
  { id: 'R02', nome: '5 × 100% + 10 × 20%', cupons: [['5', 'percentual', '100'], ['10', 'percentual', '20']], dados: { preco: '250,00', quantidade: '40' },
    esperado: { destaque: 'Gera 2 cupons por kit', composicao: /100% \(ingresso gratuito\) × 5 usos \+ 20% × 10 usos/, preco: 'R$ 250,00',
      potencial: /até R\$ 10\.000,00/, maximo: 'R$ 350,00', conta: ['Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00', 'Cupom 2: 20% de R$ 50,00 × 10 = R$ 100,00'],
      aviso: null, previa: ['Inteira R$ 50,00 → paga R$ 0,00 por uso', 'Inteira R$ 50,00 → paga R$ 40,00 por uso'] } },
  { id: 'R03', nome: 'Um cupom de R$ 20 × 4', cupons: [['4', 'valor_ingresso', '20,00']], dados: { preco: '60,00', quantidade: '10' },
    esperado: { destaque: 'Gera 1 cupom por kit', composicao: /R\$ 20,00 por ingresso × 4 usos/, maximo: 'R$ 80,00', conta: [],
      previa: ['Inteira R$ 50,00 → paga R$ 30,00 por uso'] } },
  { id: 'R04', nome: '100% × 5 + 10% com Quantidade vazia (ilimitado)', cupons: [['5', 'percentual', '100'], ['', 'percentual', '10']], dados: { preco: '200,00', quantidade: '20' },
    esperado: { composicao: /10% × usos ilimitados/, maximo: 'Sem limite: Cupom 2 é ilimitado',
      conta: ['Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00', 'Cupom 2: 10% de R$ 50,00 × ilimitado'] } },
  { id: 'R05', nome: 'Quantidade 0 = ilimitado', cupons: [['0', 'percentual', '50']], dados: { preco: '100,00', quantidade: '5' },
    esperado: { composicao: /50% × usos ilimitados/, maximo: 'Sem limite: Cupom 1 é ilimitado', conta: ['Cupom 1: 50% de R$ 50,00 × ilimitado'] } },
  { id: 'R06', nome: 'Desconto em R$ maior que a Inteira (R$ 80 × 2)', cupons: [['2', 'valor_ingresso', '80,00']], dados: { preco: '50,00', quantidade: '5' },
    esperado: { maximo: 'R$ 100,00', previa: ['Inteira R$ 50,00 → paga R$ 0,00 por uso'] } },
  { id: 'R07', nome: 'Três cupons, dois a definir', cupons: [['2', 'percentual', '100'], ['3', 'a_definir', ''], ['4', 'a_definir', '']], dados: { preco: '90,00', quantidade: '8' },
    esperado: { destaque: 'Gera 3 cupons por kit', maximo: 'Não dá para calcular: Cupons 2 e 3 sem desconto definido',
      conta: ['Cupom 1: 100% de R$ 50,00 × 2 = R$ 100,00', 'Cupom 2: desconto a definir × 3', 'Cupom 3: desconto a definir × 4'], aviso: /venda de ingressos não abre/ } },
  { id: 'R08', nome: 'Percentual 150 (inválido)', cupons: [['5', 'percentual', '150']], dados: { preco: '100,00', quantidade: '5' },
    esperado: { maximo: 'Não dá para calcular: confira o desconto do Cupom 1', conta: [], previa: [''] } },
  { id: 'R09', nome: 'Desconto em branco num cupom de %', cupons: [['5', 'percentual', '']], dados: { preco: '100,00', quantidade: '5' },
    esperado: { maximo: 'Não dá para calcular: confira o desconto do Cupom 1', conta: [], previa: [''] } },
  { id: 'R10', nome: 'Quantidade com letras', cupons: [['abc', 'percentual', '100']], dados: { preco: '100,00', quantidade: '5' },
    esperado: { maximo: 'Não dá para calcular: confira a quantidade do Cupom 1', composicao: /^— · /, conta: [] } },
  { id: 'R11', nome: 'Preço e kits à venda vazios', cupons: [['5', 'percentual', '100']], dados: { preco: '', quantidade: '' },
    esperado: { preco: '—', potencial: null, maximo: 'R$ 250,00' } },
  { id: 'R12', nome: 'Prefixo próprio', cupons: [['1', 'percentual', '100']], dados: { prefixo: 'FEST27', preco: '30,00', quantidade: '3' },
    esperado: { codigo: 'FEST27-XXXXX', maximo: 'R$ 50,00' } },
  { id: 'R13', nome: 'Venda do kit com datas próprias', cupons: [['1', 'percentual', '100']], dados: { preco: '30,00', quantidade: '3' },
    venda: ['10/01/2027 10:00', '10/02/2027 18:00'],
    esperado: { venda: /^10\/01\/2027 10:00 a 10\/02\/2027 18:00$/ } },
  { id: 'R14', nome: 'Uso dos cupons com data de fim', cupons: [['1', 'percentual', '100']], dados: { preco: '30,00', quantidade: '3' },
    uso: ['', '20/03/2027 23:00'],
    esperado: { uso: 'Até 20/03/2027 23:00' } },
  { id: 'R15', nome: 'Uso dos cupons com início e fim', cupons: [['1', 'percentual', '100']], dados: { preco: '30,00', quantidade: '3' },
    uso: ['01/03/2027 08:00', '20/03/2027 23:00'],
    esperado: { uso: '01/03/2027 08:00 a 20/03/2027 23:00' } },
];

const comparar = (esp, obs) => {
  if (esp === null) return obs === null || obs === '' || (Array.isArray(obs) && !obs.length);
  if (esp instanceof RegExp) return obs != null && esp.test(Array.isArray(obs) ? obs.join(' | ') : obs);
  if (Array.isArray(esp)) return JSON.stringify(esp) === JSON.stringify(obs || []);
  return esp === obs;
};
const mostrar = v => v === null ? '(nada)' : v instanceof RegExp ? `≈ ${v.source.replace(/\\/g, '')}` : Array.isArray(v) ? (v.length ? v.map(x => x || '(oculto)').join(' / ') : '(nada)') : (v === '' ? '(vazio)' : v);

(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 })).newPage();
  await p.goto(base + '/entrar/'); await p.fill('#id_username', 'ana@expressar.test'); await p.fill('#id_password', 'senha-demo-123');
  await p.click('button[type=submit]'); await p.waitForLoadState();
  const evento = await p.evaluate(async (base) => { const r = await fetch(base + '/painel/eventos/'); const t = await r.text();
    const m = t.match(/href="\/painel\/eventos\/(\d+)\/painel\/"[^>]*>\s*Mostra de Dança/); return m ? m[1] : null; }, base) || '3';
  await p.goto(`${base}/painel/eventos/${evento}/painel/vendas/`);
  if (await p.locator('button[value=fechar-ingressos]').count()) { await p.click('button[value=fechar-ingressos]'); await p.click('.confirmacao button[value=fechar-ingressos]'); await p.waitForLoadState(); }
  const resultados = [];
  for (const c of CENARIOS) {
    await p.goto(`${base}/painel/eventos/${evento}/painel/kits/novo/`);
    if (c.modelo) { await p.click(`button[value="exemplo:${c.modelo}"]`); await p.waitForLoadState(); }
    else {
      for (let i = 1; i < c.cupons.length; i++) { await p.click('button[value=adicionar]'); await p.waitForLoadState(); }
      for (const [i, [q, t, v]] of c.cupons.entries()) {
        await p.selectOption(`#tipo-${i}`, t);
        await p.fill(`#usos-${i}`, q);
        if (t !== 'a_definir') await p.fill(`#valor-${i}`, v);
      }
    }
    if (!c.modelo) await p.fill('#nome', `Kit rodada ${c.id}`);
    if (c.dados.prefixo !== undefined) await p.fill('#prefixo', c.dados.prefixo); else if (!c.modelo) await p.fill('#prefixo', 'RODADA');
    await p.fill('#preco', c.dados.preco); await p.fill('#quantidade', c.dados.quantidade);
    if (c.venda) { await p.check('input[name=venda][value=datas]');
      await p.fill('#venda_inicio', c.venda[0]); await p.fill('#venda_fim', c.venda[1]); }
    if (c.uso) { await p.check('input[name=uso][value=entre]'); if (c.uso[0]) await p.fill('#uso_de', c.uso[0]); await p.fill('#uso_ate', c.uso[1]); }
    await p.locator('#nome').focus();  // tira o foco do último campo, como quem termina de digitar
    await p.waitForTimeout(700); await p.waitForSelector('[data-resumo-estado]', { state: 'hidden' }); await p.waitForTimeout(300);
    const obs = await p.evaluate(() => {
      const r = document.querySelector('#kit-resumo-dados'); const h3 = t => [...r.querySelectorAll('h3')].find(h => h.textContent.trim().startsWith(t));
      const depois = t => { const h = h3(t); return h ? h.nextElementSibling : null; };
      const linhas = el => el ? el.innerText.split('\n').map(s => s.trim()).filter(Boolean) : [];
      const preco = linhas(depois('Preço do kit'));
      const dest = linhas(r.querySelector('.kit-destaque'));
      return { destaque: dest[0] || null, composicao: dest[1] || null, codigo: linhas(depois('Códigos'))[0] || null, preco: preco[0] || null, potencial: preco[1] || null,
        maximo: linhas(depois('Desconto máximo'))[0] || null, conta: linhas(r.querySelector('.kit-conta')),
        venda: linhas(depois('Venda do kit'))[0] || null, uso: linhas(depois('Uso dos cupons'))[0] || null,
        aviso: linhas(r.querySelector('.aviso'))[0] || null,
        previa: [...document.querySelectorAll('[id^=previa-]')].map(e => e.hidden ? '' : e.innerText.trim()),
        erros: [...document.querySelectorAll('.kit-item .erro, .campo .erro')].filter(e => e.getClientRects().length).map(e => e.innerText.trim()) };
    });
    const linhasCenario = Object.entries(c.esperado).map(([campo, esp]) => ({ campo, esperado: mostrar(esp), mostrado: mostrar(obs[campo] ?? null), ok: comparar(esp, obs[campo] ?? null) }));
    await p.locator('.kit-colunas').screenshot({ path: `${saida}/${c.id}.png` });
    resultados.push({ ...c, obs, linhas: linhasCenario });
    console.log(c.id, linhasCenario.every(l => l.ok) ? 'OK' : 'DIVERGE', linhasCenario.filter(l => !l.ok).map(l => `${l.campo}: ${l.mostrado}`).join(' · '));
  }
  // Relatório em Markdown.
  const ok = resultados.filter(r => r.linhas.every(l => l.ok)).length;
  let md = `# Rodada de teste do Resumo do kit\n\nGerado por \`rodada.js\` em ${new Date().toISOString().slice(0, 16).replace('T', ' ')} (UTC), na base de demonstração (dados fictícios). ` +
    `Evento: Mostra de Dança Contemporânea Expressar, Inteira R$ 50,00, venda de ingressos fechada. Tela de 1280 px.\n\n**${ok} de ${resultados.length} cenários conferem.**\n\n`;
  md += '| Cenário | Preenchido | Resultado |\n|---|---|---|\n';
  for (const r of resultados) {
    const pre = r.modelo ? 'Usar o modelo Expressar' : r.cupons.map(([q, t, v], i) => `Cupom ${i + 1}: ${q === '' ? '(vazio)' : q} × ${t === 'a_definir' ? 'A definir' : (t === 'percentual' ? `${v || '(vazio)'}%` : `R$ ${v}`)}`).join('<br>');
    md += `| ${r.id} ${r.nome} | ${pre}<br>Preço ${r.dados.preco || '(vazio)'} · Kits ${r.dados.quantidade || '(vazio)'} | ${r.linhas.every(l => l.ok) ? 'Confere' : '**Diverge**'} |\n`;
  }
  for (const r of resultados) {
    md += `\n## ${r.id} ${r.nome}\n\n![Resumo ${r.id}](${r.id}.png)\n\n| Campo | Esperado | Mostrado | Confere |\n|---|---|---|---|\n`;
    for (const l of r.linhas) md += `| ${l.campo} | ${l.esperado} | ${l.mostrado} | ${l.ok ? 'Sim' : '**Não**'} |\n`;
    if (r.obs.erros.length) md += `\nErros na tela: ${[...new Set(r.obs.erros)].join(' · ')}\n`;
  }
  fs.writeFileSync(`${saida}/RODADA.md`, md);
  await b.close();
})();
