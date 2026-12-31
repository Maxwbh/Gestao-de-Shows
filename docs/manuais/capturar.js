// Prints dos manuais com o menu de cada perfil: Paulo (Produtor) e Fabiana (Financeiro).
// Pré-requisito: servidor com CELERY_EAGER=1 sobre um banco recém-criado com `python manage.py dados_demo`.
// Uso: node docs/manuais/capturar.js http://localhost:8000 <pasta de saída>
// Depois: python3 prototipo/capturas/otimizar.py <pasta de saída> docs/imagens/manuais
// Administrador: só os prints de Usuários (ADM-74 a 76). Os demais do Administrador, a Portaria, a Bilheteria e o Cliente
// usam os prints de docs/aplicacao/capturar.js (mesmo menu).
const { chromium } = require('playwright');

const [base, saida] = process.argv.slice(2);

// Combobox (static/combobox.js): escolhe pela opção do select original e redesenha o campo de pesquisa.
async function escolher(pagina, seletor, rotulo) {
  await pagina.$eval(seletor, (s, r) => {
    const o = [...s.options].find(x => x.textContent.trim() === r);
    if (!o) throw new Error('opção não encontrada: ' + r);
    s.value = o.value;
    s.dispatchEvent(new Event('change', { bubbles: true }));
    if (window.Combobox) window.Combobox.atualizar(s);
  }, rotulo);
}
const SENHA = 'senha-demo-123';

(async () => {
  const navegador = await chromium.launch({ args: ['--lang=pt-BR'] });
  const entrar = async (email) => {
    const contexto = await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' });
    const p = await contexto.newPage();
    await p.goto(base + '/entrar/');
    await p.fill('#id_username', email);
    await p.fill('#id_password', SENHA);
    await Promise.all([p.waitForNavigation(), p.click('button[type=submit]')]);
    return p;
  };
  const foto = (p, prefixo) => async (nome) => {
    await p.addStyleTag({ content: '.acoes-fixas { position: static !important; }' });
    await p.screenshot({ path: `${saida}/${prefixo}-${nome}.png`, fullPage: true });
  };

  // Telas iniciais (MAN-01 a 03): Financeiro em Recebimentos, Produtor em Meus eventos e o site com o menu da conta aberto.
  {
    const fin = await entrar('fabiana@expressar.test');
    await fin.goto(base + '/painel/financeiro/');
    await foto(fin, 'MAN')('01-financeiro-inicio');
    await fin.context().close();
    const prod = await entrar('paulo@expressar.test');
    await prod.goto(base + '/painel/eventos/');
    await prod.screenshot({ path: `${saida}/MAN-02-produtor-inicio.png` });
    await prod.goto(base + '/');
    await prod.click('header [data-menu-conta] summary');
    await prod.screenshot({ path: `${saida}/MAN-03-site-com-link-do-painel.png` });
    await prod.context().close();
  }

  // Produtor: o menu sem Configurações.
  const p = await entrar('paulo@expressar.test');
  const f = foto(p, 'PRODUTOR');
  const evento = async (nome) => {
    await p.goto(base + '/painel/eventos/');
    const href = await p.locator('tr', { hasText: nome }).locator('a').first().getAttribute('href');
    return href.match(/eventos\/(\d+)\//)[1];
  };
  const festival = await evento('Festival Expressar 2026');
  const mostra = await evento('Mostra de Dança Contemporânea Expressar');

  await p.goto(`${base}/painel/eventos/${festival}/assistente/1/`);
  await f('03-basico');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/2/`);
  await f('04-data-e-local');
  await p.click('button[value=adicionar]');
  await p.fill('#s2-data', '19/12/2026');
  await p.fill('#s2-inicio', '16:30');
  await escolher(p, '#s2-local', 'Sede da Expressar — Sala de espetáculos · Sete Lagoas/MG · capacidade 120');
  await p.fill('input[name^=capacidade-]', '650');
  await p.press('input[name^=capacidade-]', 'Enter');
  await p.waitForLoadState();
  await f('05-data-e-local-erros');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/3/`);
  await f('07-ingresso');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/`);
  await f('12-revisar');
  await p.goto(`${base}/painel/eventos/${festival}/previa/`);
  await f('14-previa');

  // Local novo pelo CEP (BrasilAPI; precisa de rede no servidor).
  await p.goto(base + '/painel/cadastros/locais/novo/');
  await p.fill('#nome', 'Teatro Municipal de Sete Lagoas');
  await p.fill('#cep', '35701-242');
  await p.click('#buscar-cep');
  await p.waitForTimeout(1500);
  await f('39-local-pelo-cep');

  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/`);
  await Promise.all([p.waitForNavigation(), p.click('button[value=publicar]')]);
  await f('17-publicado');

  // Painel da Mostra: visão geral, participantes, cortesias e portaria.
  await p.goto(`${base}/painel/eventos/${mostra}/painel/`);
  await f('43-painel-do-evento');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/participantes/`);
  await f('44-participantes');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/cortesias/`);
  for (const [nome, email] of [['João Pires', 'joao.pires@exemplo.test'], ['Rita Gomes', 'rita@exemplo.test']]) {
    await p.fill('#nome', nome);
    await p.fill('#email', email);
    await Promise.all([p.waitForNavigation(), p.click('button[value=emitir]')]);
  }
  await Promise.all([p.waitForNavigation(), p.locator('button[value^=pausar-]').first().click()]);
  await f('45-cortesias');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/portaria/`);
  await escolher(p, '#usuario', 'Eva Martins · eva@expressar.test');
  await Promise.all([p.waitForNavigation(), p.click('button[value=adicionar]')]);
  await f('46-portaria');

  // Fechar a venda (confirmação), kit novo e emissão sem cobrança para a Maria.
  await p.goto(`${base}/painel/eventos/${mostra}/painel/vendas/`);
  await p.click('button[value=fechar-ingressos]');
  await f('67-confirmar-fechar-venda');
  await Promise.all([p.waitForNavigation(), p.click('.confirmacao button[value=fechar-ingressos]')]);
  await p.goto(`${base}/painel/eventos/${mostra}/painel/kits/novo/`);
  // Sem modelo pronto: os dois cupons do Kit Expressar preenchidos à mão (5 × 100% + 10 × a definir).
  await p.fill('#nome', 'Kit Mostra de Dança Contemporânea Expressar');
  await p.fill('#prefixo', 'MOSTRA');
  await p.click('button[value=adicionar]'); await p.waitForLoadState();
  await p.fill('#usos-0', '5'); await p.selectOption('#tipo-0', 'percentual'); await p.fill('#valor-0', '100');
  await p.fill('#usos-1', '10'); await p.selectOption('#tipo-1', 'a_definir');
  await p.fill('#preco', '150,00');
  await p.fill('#quantidade', '30');
  await p.fill('#descricao', '5 ingressos gratuitos e mais 10 com desconto');
  await p.waitForTimeout(600); await p.waitForSelector('[data-resumo-estado]', { state: 'hidden' });  // resumo já atualizado
  await f('53-kit-formulario');
  await p.click('button[value=revisar]');
  await p.waitForSelector('text=Revisão antes de salvar');
  await p.click('button[value=salvar]');
  await p.click('.kit-mais summary');
  await p.click('a:has-text("Emitir sem cobrança")');
  await p.fill('#email', 'maria@exemplo.test');
  await p.click('button:has-text("Continuar")');
  await p.click('button:has-text("Confirmar emissão")');
  await f('54-kits-do-evento');

  // Cupom novo com Mais opções e o cupom salvo.
  await p.goto(base + '/painel/cupons/novo/');
  await p.check('input[name=eventos] >> nth=0');
  await p.fill('#codigo', 'ALUNO15');
  await p.check('input[name=tipo_desconto][value=percentual]');
  await p.fill('#valor', '15');
  await p.click('.mais-opcoes > summary');
  await p.fill('#limite_usos', '50');
  await p.fill('#usos_por_cpf', '1');
  await p.click('.secao-faixas > summary');
  await p.fill('#faixa_quantidade_0', '10');
  await p.selectOption('#faixa_tipo_0', 'percentual');
  await p.fill('#faixa_valor_0', '30');
  await Promise.all([p.waitForNavigation(), p.click('.resumo-cupom button[value=atualizar]')]);
  await f('69-cupom-novo');
  await Promise.all([p.waitForNavigation(), p.click('button[value=salvar]')]);
  await f('70-cupom-salvo');

  // E-mails, borderô, regerar cupom de kit, incentivo, adiar e cancelar (sem confirmar).
  await p.goto(base + '/painel/cadastros/emails/');
  await p.click('a:has-text("Confirmação do pedido com ingresso")');
  await p.fill('#corpo', 'Olá, {nome}.\n\nSeu ingresso para {evento} ({sessao}) está pronto: {link_ingresso}\n\nLocal: {local}. Portões às {abertura}.\n{aviso_meia}\nNos vemos lá!\nEscola de Dança Expressar');
  await Promise.all([p.waitForNavigation(), p.click('button[value=previa]')]);
  await f('101-editar-modelo-de-email');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/comunicacoes/`);
  await f('103-emails-automaticos');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/bordero/`);
  await f('107-bordero');
  const maria = await entrar('maria@exemplo.test');
  await maria.goto(base + '/meus-kits/');
  const vazado = (await maria.locator('.cupom-codigo').first().textContent()).trim();
  await p.goto(`${base}/painel/eventos/${mostra}/painel/kits/?cupom=${encodeURIComponent(vazado)}&regerar=1`);
  await p.fill('#motivo', 'Código divulgado em grupo de WhatsApp');
  await p.evaluate(() => { document.activeElement.blur(); window.scrollTo(0, 0); });
  await f('110-regerar-cupom');
  await p.goto(`${base}/painel/incentivo/eventos/${festival}/`);
  await f('135-evento-incentivado-e-plano');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/adiar/`);
  const campoData = p.locator('input[name^=nova-]').first();
  const [d, m, a, h] = (await campoData.inputValue()).split(/[/ ]/);
  const adiada = new Date(Date.UTC(+a, +m - 1, +d + 14));
  const dois = (n) => String(n).padStart(2, '0');
  await campoData.fill(`${dois(adiada.getUTCDate())}/${dois(adiada.getUTCMonth() + 1)}/${adiada.getUTCFullYear()} ${h}`);
  await p.fill('#motivo', 'Reforma no palco do auditório. A apresentação muda para duas semanas depois.');
  await Promise.all([p.waitForNavigation(), p.click('button[name=revisar]')]);
  await f('87-adiar-evento');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/cancelar/`);
  await f('88-cancelar-evento');

  // Financeiro: o menu só com Financeiro e Clientes e pedidos.
  const fin = await entrar('fabiana@expressar.test');
  const g = foto(fin, 'FINANCEIRO');
  await fin.goto(`${base}/painel/financeiro/?evento=${mostra}&aba=kits`);
  await g('92-caixa-dos-kits');
  await fin.goto(base + '/painel/financeiro/reembolsos/');
  await g('81-reembolsos');
  await Promise.all([fin.waitForNavigation(), fin.click('tr:has-text("Paula Reis") a:has-text("Recusar")')]);
  await g('82-reembolso-em-analise');
  await fin.goto(base + '/painel/financeiro/reembolsos/?f=banco');
  await Promise.all([fin.waitForNavigation(), fin.click('tr:has-text("Igor Matos") a:has-text("Marcar concluído")')]);
  await g('83-reembolso-cartao');
  await fin.goto(base + '/painel/financeiro/reembolsos/novo/?pedido=48231');
  await g('84-reembolso-manual');
  await fin.goto(base + '/painel/financeiro/conciliacao/');
  await g('143-conciliacao');
  await fin.goto(base + '/painel/cadastros/clientes/?q=maria');
  await Promise.all([fin.waitForNavigation(), fin.click('a:has-text("Maria Souza")')]);
  await g('105-ficha-do-cliente');
  await fin.goto(base + '/painel/financeiro/chargebacks/novo/?pedido=48231');
  await g('144-registrar-chargeback');
  await fin.goto(base + '/painel/financeiro/chargebacks/');
  await Promise.all([fin.waitForNavigation(), fin.locator('tr', { hasText: '#48230' }).locator('a:has-text("Abrir")').click()]);
  await g('145-chargeback-aberto');
  await fin.goto(`${base}/painel/eventos/${mostra}/painel/bordero/`);
  await g('107-bordero');

  // Administrador: Usuários (plano de UX A1/A2), com o formulário no padrão de formulários.
  const adm = await entrar('ana@expressar.test');
  const fa = foto(adm, 'ADM');
  await adm.goto(base + '/painel/configuracoes/equipe/novo/');
  await adm.fill('#nome', 'Lia Rocha');
  await adm.fill('#email', 'lia.rocha@exemplo.test');
  await adm.fill('#telefone', '31988887777');
  // Perfis somados (combobox múltiplo) e permissões por espetáculo (Adicionar + colunas).
  for (const perfil of ['Financeiro', 'Bilheteria']) {
    await adm.click('#perfis-busca');
    await adm.click(`#perfis-lista [role=option]:has-text("${perfil}")`);
  }
  await adm.click('h1');
  await adm.click('#novo_evento-busca');
  await adm.locator('#novo_evento-lista [role=option]:visible').first().click();
  await adm.click('[data-adicionar-espetaculo]');
  await adm.locator('tr[data-linha] input[name=bilheteria]').first().check();
  await adm.keyboard.press('Escape');
  await fa('74-novo-usuario');
  await adm.goto(base + '/painel/configuracoes/equipe/?q=caio');
  await adm.click('tr:has-text("Caio") [data-menu-acoes] summary');
  await adm.click('tr:has-text("Caio") a:has-text("Editar usuário")');
  await fa('75-membro-equipe');
  await adm.setViewportSize({ width: 360, height: 800 });
  await adm.goto(base + '/painel/configuracoes/equipe/');
  await fa('76-equipe-celular');

  await navegador.close();
})();
