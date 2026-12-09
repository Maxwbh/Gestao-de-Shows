// Prints das telas reais da aplicação para a documentação (docs/aplicacao/README.md).
// Pré-requisito: servidor com os dados de `python manage.py dados_demo` (banco vazio).
// Uso: node docs/aplicacao/capturar.js http://localhost:8000 <pasta de saída>
// Depois: python3 prototipo/capturas/otimizar.py <pasta de saída> docs/assets/app
const { chromium } = require('playwright');

const [base, saida] = process.argv.slice(2);

(async () => {
  const navegador = await chromium.launch({ args: ['--lang=pt-BR'] });
  const contexto = await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' });
  const p = await contexto.newPage();
  const foto = (nome) => p.screenshot({ path: `${saida}/${nome}.png`, fullPage: true });
  const evento = async (nome) => {
    await p.goto(base + '/painel/eventos/');
    const linha = p.locator('tr', { hasText: nome });
    return (await linha.locator('a').getAttribute('href')).match(/eventos\/(\d+)\//)[1];
  };

  await p.goto(base + '/entrar/?next=/painel/eventos/');
  await foto('APP-01-entrar');
  await p.fill('#id_username', 'ana@expressar.test');
  await p.fill('#id_password', 'senha-demo-123');
  await p.click('button[type=submit]');
  await foto('APP-02-meus-eventos');

  const festival = await evento('Festival Expressar 2026');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/1/`);
  await foto('APP-03-basico');

  await p.goto(`${base}/painel/eventos/${festival}/assistente/2/`);
  await foto('APP-04-data-e-local');

  // Erros: sessão repetida e capacidade acima do local.
  await p.click('button[value=adicionar]');
  await p.fill('#s2-data', '2026-12-19');
  await p.fill('#s2-inicio', '16:30');
  await p.selectOption('#s2-local', { label: 'Sede da Expressar — Sala de espetáculos · Sete Lagoas/MG · 120 lugares' });
  await p.fill('input[name^=capacidade-]', '650');
  await p.press('input[name^=capacidade-]', 'Enter'); // Enter salva (botão padrão do formulário)
  await p.waitForLoadState();
  await foto('APP-05-data-e-local-erros');

  await p.goto(`${base}/painel/eventos/${festival}/assistente/2/`);
  await p.click('button[value=novo-local]');
  await p.locator('fieldset.novo-local').scrollIntoViewIfNeeded();
  await foto('APP-06-novo-local');

  await p.goto(`${base}/painel/eventos/${festival}/assistente/3/`);
  await foto('APP-07-ingresso');
  await p.click('button[value=modelo-inteira_meia]');
  await foto('APP-08-ingresso-modelo');
  await p.fill('#preco_inteira', '');
  await p.fill('#quantidade_por_sessao', '700');
  await p.click('.botao[value=salvar-ingresso]');
  await foto('APP-09-ingresso-erros');

  // Etapa 4: revisão, cupom, prévia e correção a partir do checklist.
  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/`);
  await foto('APP-12-revisar');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/cupom/`);
  await p.check('input[name=vale_para][value=so_inteira]');
  await p.click('button.botao-secundario[value=atualizar]');
  await foto('APP-13-cupom');
  await p.goto(`${base}/painel/eventos/${festival}/previa/`);
  await foto('APP-14-previa');
  await p.goto(`${base}/painel/eventos/${festival}/previa/?modo=celular`);
  await foto('APP-15-previa-celular');
  const rascunho = await evento('Festival Expressar 2027');
  await p.goto(`${base}/painel/eventos/${rascunho}/assistente/1/?revisao=1`);
  await foto('APP-16-corrigir-pela-revisao');

  // Publicar o festival e abrir a página pública.
  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/`);
  await p.click('button[value=publicar]');
  await foto('APP-17-publicado');
  await p.goto(await p.inputValue('#link'));
  await foto('APP-18-pagina-do-evento');

  // Celular (360 px).
  await p.setViewportSize({ width: 360, height: 800 });
  await p.goto(base + '/painel/eventos/');
  await foto('APP-10-celular-meus-eventos');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/3/`);
  await foto('APP-11-celular-ingresso');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/`);
  await foto('APP-19-celular-revisar');

  await navegador.close();
})();
