// Prints das telas reais da aplicação para a documentação (docs/aplicacao/README.md).
// Pré-requisito: servidor com os dados de `python manage.py dados_demo` (banco vazio).
// Uso: node docs/aplicacao/capturar.js http://localhost:8000 <pasta de saída>
// Depois: python3 prototipo/capturas/otimizar.py <pasta de saída> docs/imagens/aplicacao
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

(async () => {
  const navegador = await chromium.launch({ args: ['--lang=pt-BR'] });
  const contexto = await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' });
  const p = await contexto.newPage();
  // Na página inteira, a barra de ações fixa (rodapé) ficaria no meio da imagem: solta antes do print.
  const foto = async (nome) => {
    await p.addStyleTag({ content: '.acoes-fixas { position: static !important; }' });
    await p.screenshot({ path: `${saida}/${nome}.png`, fullPage: true });
  };
  const evento = async (nome) => {
    await p.goto(base + '/painel/eventos/');
    const linha = p.locator('tr', { hasText: nome });
    return (await linha.locator('a').getAttribute('href')).match(/eventos\/(\d+)\//)[1];
  };

  await p.goto(base + '/entrar/?next=/painel/eventos/');
  await foto('APP-01-entrar');
  // Esqueci minha senha (HU-002): o link de 1 hora e uso único vai por e-mail.
  await p.goto(base + '/senha/');
  await foto('APP-62-esqueci-minha-senha');
  await p.goto(base + '/entrar/?next=/painel/eventos/');
  await p.fill('#id_username', 'ana@expressar.test');
  await p.fill('#id_password', 'senha-demo-123');
  await p.click('button[type=submit]');
  await foto('APP-02-meus-eventos');
  // Filtros de situação e período; a busca fica guardada e é limpa antes de seguir.
  await p.goto(base + '/painel/eventos/?q=&situacao=publicado&periodo=proximos');
  await foto('APP-02-meus-eventos-filtros');
  await p.goto(base + '/painel/eventos/?limpar=1');

  const festival = await evento('Festival Expressar 2026');
  await p.goto(`${base}/painel/eventos/${festival}/assistente/1/`);
  await foto('APP-03-basico');

  await p.goto(`${base}/painel/eventos/${festival}/assistente/2/`);
  await foto('APP-04-data-e-local');

  // Erros: sessão repetida e capacidade acima do local.
  await p.click('button[value=adicionar]');
  await p.fill('#s2-data', '19/12/2026');
  await p.fill('#s2-inicio', '16:30');
  await escolher(p, '#s2-local', 'Sede da Expressar — Sala de espetáculos · Sete Lagoas/MG · capacidade 120');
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
  // Com ingresso salvo, os modelos ficam recolhidos em "Adicionar outro ingresso a partir de um modelo".
  await p.click('.modelos-dobra > summary');
  await p.click('button[value=modelo-inteira_meia]');
  await foto('APP-08-ingresso-modelo');
  await p.fill('#preco_inteira', '');
  await p.fill('#quantidade_por_sessao', '700');
  await p.click('.botao[value=salvar-ingresso]');
  await foto('APP-09-ingresso-erros');

  // Etapa 4: revisão, cupom, prévia e correção a partir do checklist.
  await p.goto(`${base}/painel/eventos/${festival}/assistente/4/`);
  await foto('APP-12-revisar');
  // Efeito da publicação atualizado pelo HTMX ao escolher "Abrir ao publicar" (sem salvar).
  const efeitoAtualizado = p.waitForResponse((r) => r.url().includes('/efeito/'));
  await p.check('input[name=ingressos_escolha][value=abrir]');
  await efeitoAtualizado;
  await p.locator('.acoes').last().scrollIntoViewIfNeeded();
  await p.screenshot({ path: `${saida}/APP-33-efeito-da-publicacao.png` });
  // Publicação agendada (HU-147) e Só por link (HU-148), sem salvar: o efeito acompanha pelo HTMX.
  const amanha = new Date(Date.now() + 86400000);
  const dia = `${String(amanha.getDate()).padStart(2, '0')}/${String(amanha.getMonth() + 1).padStart(2, '0')}/${amanha.getFullYear()}`;
  await p.check('input[name=publicacao][value=agendar]');
  await p.fill('#publicar_em', `${dia} 09:00`);
  const efeitoAgendado = p.waitForResponse((r) => r.url().includes('/efeito/'));
  await p.check('input[name=visibilidade][value=privado]');
  await efeitoAgendado;
  await p.locator('.cartao[hx-post*="efeito"]').screenshot({ path: `${saida}/APP-63-agendar-e-so-por-link.png` });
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
  await p.goto(`${base}/painel/eventos/${rascunho}/assistente/3/`);
  await foto('APP-32-ingresso-agora-ou-depois');
  // Evento só idealizado na venda dos kits: Definir depois, checklist só com o nome e página publicada.
  await p.goto(`${base}/painel/eventos/${rascunho}/assistente/2/`);
  await foto('APP-34-definir-depois');
  await p.click('button[value=definir-depois]');
  await p.goto(`${base}/painel/eventos/${rascunho}/assistente/4/`);
  await foto('APP-35-revisar-sem-data-e-local');
  await p.click('button[value=publicar]');
  await p.goto(await p.inputValue('#link'));
  await foto('APP-36-pagina-data-e-local-a-definir');

  // Cadastros › Locais (HU-020): lista e local em uso, com a confirmação de inativar.
  await p.goto(base + '/painel/cadastros/locais/');
  await foto('APP-37-locais');
  await p.locator('tr', { hasText: 'UNIFEMM' }).locator('text=Editar').click();
  await p.click('button[value=inativar]');
  await foto('APP-38-local-em-uso');
  // Novo local: o CEP preenche endereço, bairro, cidade/UF e fuso (BrasilAPI; precisa de rede).
  await p.goto(base + '/painel/cadastros/locais/novo/');
  await p.fill('#nome', 'Teatro Municipal de Sete Lagoas');
  // CEP inexistente: erro junto ao campo, com o preenchimento à mão no próprio formulário.
  await p.fill('#cep', '00000-000');
  await p.click('#buscar-cep');
  await foto('APP-39-local-cep-nao-encontrado');
  await p.fill('#cep', '35701-242');
  await p.click('#buscar-cep');
  await foto('APP-39-local-pelo-cep');
  // Configurações › Produtora (HU-003), com os dados fictícios da demonstração.
  await p.goto(base + '/painel/configuracoes/produtora/');
  await foto('APP-40-produtora');
  // Configurações › Conta de recebimento (HU-007): conectada, com a grade do cartão.
  await p.goto(base + '/painel/configuracoes/conta-de-recebimento/');
  await foto('APP-41-conta-de-recebimento');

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

  // Salvamento automático (HU-141): rascunho salvo sozinho e, sem conexão, a falha com Tentar novamente.
  await p.setViewportSize({ width: 1280, height: 800 });
  await p.goto(base + '/painel/eventos/novo/');
  await p.fill('#nome', 'Mostra de Inverno');
  await p.waitForSelector('text=/Salvo às \\d\\d:\\d\\d/');
  await p.route('**/assistente/1/', (r) => (r.request().method() === 'POST' ? r.abort() : r.continue()));
  await p.fill('#descricao', 'Turmas de inverno, com apresentação aberta às famílias.');
  await p.waitForSelector('text=Não foi possível salvar');
  // Salvar e continuar grava antes de avançar: com a falha, a pessoa fica na etapa.
  await p.click('.acoes button[value=proximo]');
  await p.waitForSelector('text=Você continua nesta etapa');
  await p.screenshot({ path: `${saida}/APP-42-rascunho-falha-ao-salvar.png` });
  await p.unroute('**/assistente/1/');

  // Comprador (marco 1): vitrine, carrinho, conta, participantes e Pix (banco simulado).
  const visitante = await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' });
  const c = await visitante.newPage();
  const tela = (nome) => c.screenshot({ path: `${saida}/${nome}.png`, fullPage: true });
  await c.goto(base + '/');
  await tela('APP-20-vitrine');
  await c.click('text=Mostra de Dança Contemporânea Expressar');
  const quantidades = c.locator('.linha-qtd input');
  await quantidades.nth(0).fill('2');
  await quantidades.nth(0).press('Tab');
  await quantidades.nth(1).fill('1');
  await quantidades.nth(1).press('Tab');
  await c.waitForFunction(() => /3 ingressos/.test(document.querySelector('.quadro-compra button.botao-largo').textContent));
  await tela('APP-21-pagina-com-compra');
  await Promise.all([c.waitForNavigation(), c.click('.quadro-compra button.botao-largo')]);
  await c.click('.cupom-resumo > summary');
  await c.fill('#codigo', 'MOSTRA20');
  await c.click('button[value=cupom]');
  await tela('APP-22-entrar-para-usar-cupom');
  await c.fill('#id_username', 'maria@exemplo.test');
  await c.fill('#id_password', 'senha-demo-123');
  await Promise.all([c.waitForNavigation(), c.click('button[type=submit]')]);
  // Ao voltar da tela de acesso, o cupom guardado já é validado e aplicado.
  await tela('APP-23-carrinho-com-cupom');
  await Promise.all([c.waitForNavigation(), c.click('button[value=continuar]')]);
  const nomes = c.locator('input[name^=nome-]');
  const emails = c.locator('input[name^=email-]');
  // Erro: resumo no alto aponta o ingresso e o campo; o que foi digitado continua na tela.
  // Com algum ingresso vazio o botão leva até ele; com todos preenchidos, envia e o servidor confere o e-mail.
  await nomes.nth(1).fill('João Lima');
  await emails.nth(1).fill('joao@');
  await nomes.nth(2).fill('Ana Clara Souza');
  await emails.nth(2).fill('anaclara@exemplo.test');
  await Promise.all([c.waitForNavigation(), c.click('button[value=pagar] >> visible=true')]);
  await tela('APP-24-participantes-erro');
  await nomes.nth(1).fill('João Lima');
  await emails.nth(1).fill('joao@exemplo.test');
  await nomes.nth(2).fill('Ana Clara Souza');
  await emails.nth(2).fill('anaclara@exemplo.test');
  await c.check('input[name^=politica-]');
  await tela('APP-24-participantes');
  await c.click('button[value=pagar] >> visible=true');
  await tela('APP-25-pagamento');
  // Cartão pelo link do C6 (HU-054): parcelas com o total e o acréscimo antes de pagar.
  await c.check('input[name=meio][value=cartao]');
  await c.selectOption('select[name=parcelas]', '7');
  await tela('APP-66-pagamento-cartao');
  await c.check('input[name=meio][value=pix]');
  await c.click('button[value=pagar] >> visible=true');
  await tela('APP-26-pix');
  await c.click('button[value=simular]');
  await tela('APP-27-compra-confirmada');
  await c.goto(base + '/meus-ingressos/');
  await tela('APP-28-meus-ingressos');

  // Celular: Pix de um segundo pedido.
  // Lote 4 (comprador no celular): busca na vitrine, Escolher ingressos no topo e cupom no resumo.
  await c.setViewportSize({ width: 360, height: 800 });
  await c.goto(base + '/');
  await c.fill('#busca', 'sete lagoas');
  await Promise.all([c.waitForNavigation(), c.click('.busca-vitrine button')]);
  await tela('APP-20-celular-vitrine-busca');
  await c.click('text=Mostra de Dança Contemporânea Expressar');
  await c.screenshot({ path: `${saida}/APP-21-celular-pagina-topo.png` });
  await c.click('.atalho-ingressos a');
  await c.locator('.linha-qtd input').nth(0).fill('1');
  await c.click('.quadro-compra button.botao-largo');
  await c.click('.cupom-resumo > summary');
  await c.fill('#codigo', 'NAOEXISTE');
  await Promise.all([c.waitForNavigation(), c.click('button[value=cupom]')]);
  await tela('APP-23-celular-carrinho-cupom');
  await c.click('button[value=continuar]');
  await c.check('input[name^=politica-]');
  await c.click('button[value=pagar] >> visible=true');
  await c.check('input[name=meio][value=cartao]');
  await c.selectOption('select[name=parcelas]', '3');
  await tela('APP-66-celular-pagamento-cartao');
  await c.check('input[name=meio][value=pix]');
  await c.click('button[value=pagar] >> visible=true');
  await tela('APP-29-celular-pix');
  await c.goto(base + '/meus-ingressos/');
  await tela('APP-28-celular-meus-ingressos');

  // Cartão (HU-054): 1 Inteira em 8x; o banco simulado devolve à página de retorno, que espera o aviso.
  await c.setViewportSize({ width: 1280, height: 800 });
  await c.goto(base + '/');
  await c.click('text=Mostra de Dança Contemporânea Expressar');
  await c.locator('.linha-qtd input').nth(0).fill('1');
  await c.click('.quadro-compra button.botao-largo');
  await Promise.all([c.waitForNavigation(), c.click('button[value=continuar]')]);
  await c.check('input[name^=politica-]');
  await Promise.all([c.waitForNavigation(), c.click('button[value=pagar] >> visible=true')]);
  await c.check('input[name=meio][value=cartao]');
  await c.selectOption('select[name=parcelas]', '8');
  await Promise.all([c.waitForNavigation(), c.click('button[value=pagar] >> visible=true')]);
  await tela('APP-67-cartao-retorno');
  await c.click('button[value=simular]');
  await c.setViewportSize({ width: 360, height: 800 });

  // Celular: ingresso para entrada (do primeiro pedido, já emitido).
  await c.goto(base + '/meus-ingressos/');
  await c.locator('text=Abrir ingresso').first().click();
  await tela('APP-31-celular-ingresso');

  // Criar conta (visitante).
  const novo = await (await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' })).newPage();
  await novo.goto(base + '/');
  await novo.click('text=Mostra de Dança Contemporânea Expressar');
  await novo.locator('.linha-qtd input').nth(0).fill('2');
  await novo.locator('.linha-qtd input').nth(0).press('Tab');
  await novo.waitForFunction(() => /2 ingressos/.test(document.querySelector('.quadro-compra button.botao-largo').textContent));
  await Promise.all([novo.waitForNavigation(), novo.click('.quadro-compra button.botao-largo')]);
  await Promise.all([novo.waitForNavigation(), novo.click('button[value=continuar]')]);
  await Promise.all([novo.waitForNavigation(), novo.click('text=Criar conta')]);
  await novo.screenshot({ path: `${saida}/APP-30-criar-conta.png`, fullPage: true });

  // Painel do evento (E01): a Mostra com as compras acima (1 pedido pago, 1 Pix aguardando).
  await p.setViewportSize({ width: 1280, height: 800 });
  const mostra = await evento('Mostra de Dança Contemporânea Expressar');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/`);
  await foto('APP-43-painel-do-evento');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/vendas/`);
  await foto('APP-66-sessoes-e-ingressos');
  await p.click('.abas a:has-text("Participantes")');
  await foto('APP-44-participantes');
  // Cortesias (E03): duas emitidas, uma pausada.
  await p.click('.abas a:has-text("Kits e cupons")');
  await p.click('.sub-abas a:has-text("Cortesias")');
  for (const [nome, email] of [['João Pires', 'joao.pires@exemplo.test'], ['Rita Gomes', 'rita@exemplo.test']]) {
    await p.fill('#nome', nome);
    await p.fill('#email', email);
    await p.click('button[value=emitir]');
  }
  await p.locator('button[value^=pausar-]').first().click();
  await foto('APP-45-cortesias');
  // Portaria (E06): Eva entra na equipe do evento.
  await p.click('.abas a:has-text("Equipe e entradas")');
  await escolher(p, '#usuario', 'Eva Martins · eva@expressar.test');
  await p.click('button[value=adicionar]');
  await foto('APP-46-portaria');
  const urlPortaria = p.url().split('#')[0];

  // Tela de check-in (P01–P04) no celular da Eva. Códigos dos ingressos da Maria (1º pedido, emitido).
  await c.goto(base + '/meus-ingressos/');
  const ingressos = await c.locator('.lista-ingressos li', { has: c.locator('text=Abrir ingresso') }).evaluateAll((lis) =>
    lis.map((li) => ({ meia: /Meia/.test(li.textContent), codigo: li.querySelector('a.botao').getAttribute('href').split('/').filter(Boolean).pop() })));
  const inteira = ingressos.find((i) => !i.meia).codigo;
  const meia = ingressos.find((i) => i.meia).codigo;
  const celular = await (await navegador.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, locale: 'pt-BR' })).newPage();
  const cel = (nome) => celular.screenshot({ path: `${saida}/${nome}.png`, fullPage: true });
  await celular.goto(base + '/entrar/');
  await celular.fill('#id_username', 'eva@expressar.test');
  await celular.fill('#id_password', 'senha-demo-123');
  await Promise.all([celular.waitForNavigation(), celular.click('button[type=submit]')]);
  // Eva tem Portaria em dois espetáculos (Usuários): escolhe a Mostra na lista.
  if (!(await celular.locator('text=Confirme a sessão').count())) {
    await Promise.all([celular.waitForNavigation(), celular.click('a:has-text("Mostra de Dança Contemporânea")')]);
  }
  await celular.waitForSelector('text=Confirme a sessão');
  await cel('APP-47-checkin-sessao');
  await celular.click('text=Confirmar e começar');
  await celular.fill('#codigo', inteira);
  await celular.click('text=Validar');
  await celular.waitForSelector('text=Entrada liberada');
  await cel('APP-48-checkin-liberado');
  await celular.fill('#codigo', inteira);
  await celular.click('text=Validar');
  await celular.waitForSelector('.leitura-recusado');
  await cel('APP-49-checkin-ja-utilizado');
  await celular.fill('#codigo', meia);
  await celular.click('text=Validar');
  await celular.waitForSelector('text=confira o documento');
  await cel('APP-50-checkin-meia');
  await celular.click('.portaria-abas a:has-text("Buscar")');
  await celular.fill('#q', 'Souza');
  await celular.click('text=Buscar nesta sessão');
  await cel('APP-51-checkin-busca');
  await celular.click('.portaria-abas a:has-text("Testar leitor")');
  await celular.click('a:has-text("Outra sessão")');
  await cel('APP-52-checkin-teste');

  // Relatório de check-in (HU-103) e desfazer entrada (HU-077) depois das leituras da Eva.
  await p.goto(urlPortaria);
  await p.click('a:has-text("Relatório de check-in")');
  await foto('APP-127-relatorio-de-checkin');
  await p.goto(urlPortaria);
  await p.locator('a:has-text("Desfazer entrada")').first().click();
  await p.fill('#motivo', 'Leitura do ingresso errado da família');
  await foto('APP-126-desfazer-entrada');
  await p.click('button:has-text("Desfazer entrada")');

  // Kits (K01, K02, K03): a Mostra com a venda de ingressos fechada, Kit Expressar com X a definir.
  const recital = await evento('Mostra de Dança Contemporânea Expressar');
  // Abrir e fechar vendas ficam na aba Sessões e ingressos e pedem confirmação com o efeito.
  await p.goto(`${base}/painel/eventos/${recital}/painel/vendas/`);
  if (await p.locator('button[value=fechar-ingressos]').count()) {
    await p.click('button[value=fechar-ingressos]');
    await foto('APP-67-confirmar-fechar-venda');
    await p.click('.confirmacao button[value=fechar-ingressos]');
  }
  await p.goto(`${base}/painel/eventos/${recital}/painel/kits/novo/`);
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
  await foto('APP-53-kit-formulario');
  await p.click('button[value=revisar]');
  await p.waitForSelector('text=Revisão antes de salvar');
  await foto('APP-53-kit-novo');
  await p.click('button[value=salvar]');
  await p.click('.kit-mais summary');
  await p.click('a:has-text("Emitir sem cobrança")');
  await p.fill('#email', 'maria@exemplo.test');
  await p.click('button:has-text("Continuar")');
  await foto('APP-56-kit-emitir');
  await p.click('button:has-text("Confirmar emissão")');
  await foto('APP-54-kits-do-evento');
  await p.click('a:has-text("Resolver pendência")');
  await p.click('button.pilula[value="20"]');
  await foto('APP-55-kit-definir-desconto');

  // Venda do kit na página (K04) e Meus kits: a Maria compra 2 kits e paga pelo Pix simulado.
  await p.goto(`${base}/painel/eventos/${recital}/painel/vendas/`);
  if (await p.locator('button[value=abrir-kits]').count()) {
    await p.click('button[value=abrir-kits]');
    await p.click('.confirmacao button[value=abrir-kits]');
  }
  await c.setViewportSize({ width: 1280, height: 800 });
  await c.goto(base + '/');
  await c.click('text=Mostra de Dança Contemporânea Expressar');
  await c.locator('#kits').scrollIntoViewIfNeeded();
  await tela('APP-57-kits-na-pagina');
  await c.click('#kits a:has-text("Comprar kit")');
  await c.click('button[value=mais]');
  await c.check('input[name=aceite]');
  await tela('APP-58-comprar-kit');
  await c.click('button[value=continuar]');
  await c.check('input[name=meio][value=pix]');
  await c.click('button[value=pagar] >> visible=true');
  await tela('APP-59-kit-pix');
  await c.click('button[value=simular]');
  await tela('APP-60-kit-pago');
  await c.goto(base + '/meus-kits/');
  await tela('APP-61-meus-kits');

  // Pix Automático do kit (HU-184): 1ª parcela no QR que autoriza as próximas; parcela em atraso suspende os cupons.
  await c.goto(base + '/');
  await c.click('text=Mostra de Dança Contemporânea Expressar');
  await c.click('#kits a:has-text("Comprar kit")');
  await c.check('input[name=aceite]');
  await c.click('button[value=continuar]');
  await c.check('input[name=meio][value=pix_auto]');
  await c.selectOption('select[name=parcelas_pa]', '3');
  await tela('APP-121-kit-pix-automatico');
  await c.click('button[value=pagar] >> visible=true');
  await tela('APP-122-kit-pix-automatico-qr');
  await c.click('button[value=simular]');
  await tela('APP-123-kit-pix-automatico-pago');
  if (process.env.MANAGE_PY) {
    // Sem banco de verdade: a parcela 2 passa a "em atraso" como se o banco tivesse desistido das tentativas.
    require('child_process').execSync(`${process.env.MANAGE_PY} shell -c "from pagamentos.models import ParcelaPix as P; `
      + `from pagamentos import pix_automatico as pa; pa.em_atraso(P.objects.filter(numero=2).order_by('-pk').first(), 'demo')"`);
    await c.goto(base + '/meus-kits/');
    await tela('APP-124-meus-kits-parcela-em-atraso');
    await c.click('a:has-text("Pagar parcela com Pix")');
    await c.click('button[value=gerar]');
    await tela('APP-125-pagar-parcela-com-pix');
    await c.click('button[value=simular]');
  }

  // Pedido gratuito (HU-120): total R$ 0,00 e `Confirmar ingresso`, sem meio de pagamento.
  await c.goto(base + '/');
  await c.click('text=Recital Infantil Expressar 2026');
  await c.locator('.linha-qtd input').nth(0).fill('1');
  await c.click('.quadro-compra button.botao-largo');
  await Promise.all([c.waitForNavigation(), c.click('button[value=continuar]')]);
  await c.check('input[name^=politica-]');
  await Promise.all([c.waitForNavigation(), c.click('button[value=pagar] >> visible=true')]);
  await tela('APP-64-confirmar-ingresso-gratuito');


  // Cupons no painel (HU-130 a 132, 135): lista com filtros, novo cupom com Mais opções e o cupom salvo.
  await p.setViewportSize({ width: 1280, height: 800 });
  await p.goto(base + '/painel/cupons/');
  await foto('APP-68-cupons');
  await p.click('a.botao:has-text("Criar cupom")');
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
  await foto('APP-69-cupom-novo');
  await Promise.all([p.waitForNavigation(), p.click('button[value=salvar]')]);
  await foto('APP-70-cupom-salvo');
  await p.goto(base + '/painel/cupons/');
  await p.click('a:has-text("Gerar em massa")');
  await p.check('input[name=eventos] >> nth=0');
  await p.fill('#prefixo', 'ALUNOS');
  await p.fill('#quantidade', '300');
  await p.fill('#valor', '20');
  await Promise.all([p.waitForNavigation(), p.click('.resumo-cupom button[value=atualizar]')]);
  await foto('APP-71-lote-novo');
  await Promise.all([p.waitForNavigation(), p.click('button[value=gerar]')]);
  await foto('APP-72-lote');

  // Usuários (HU-004, regra de perfis somados): cadastro direto; Portaria e Bilheteria têm permissões por espetáculo.
  await p.goto(base + '/painel/configuracoes/equipe/');
  await foto('APP-73-equipe');
  await p.click('a:has-text("Novo usuário")');
  await p.fill('#nome', 'Lia Rocha');
  await p.fill('#email', 'lia.rocha@exemplo.test');
  await p.fill('#telefone', '31988887777');
  // Perfis somados (combobox múltiplo) e permissões por espetáculo (Adicionar + colunas).
  for (const perfil of ['Financeiro', 'Bilheteria']) {
    await p.click('#perfis-busca');
    await p.click(`#perfis-lista [role=option]:has-text("${perfil}")`);
  }
  await p.click('h1');
  await p.click('#novo_evento-busca');
  await p.locator('#novo_evento-lista [role=option]:visible').first().click();
  await p.click('[data-adicionar-espetaculo]');
  await p.locator('tr[data-linha] input[name=bilheteria]').first().check();
  await p.keyboard.press('Escape');
  await foto('APP-74-novo-usuario');
  await Promise.all([p.waitForNavigation(), p.click('button:has-text("Salvar usuário")')]);
  await p.goto(base + '/painel/configuracoes/equipe/?q=caio');
  await p.click('tr:has-text("Caio") [data-menu-acoes] summary');
  await p.click('tr:has-text("Caio") a:has-text("Editar usuário")');
  await foto('APP-75-membro-equipe');
  // Liberar espetáculo (janela compacta do menu ⋮), na Marina: Financeiro no sistema e Portaria por espetáculo.
  await p.goto(base + '/painel/configuracoes/equipe/');
  await p.click('tr:has-text("Marina") [data-menu-acoes] summary');
  await p.click('tr:has-text("Marina") a:has-text("Liberar espetáculo")');
  await p.waitForSelector('dialog[open] #evento-busca, dialog[open] [id$=-busca]');
  // Janela modal: só a área visível (a página inteira deixaria o fundo escurecido pela metade).
  await p.screenshot({ path: `${saida}/APP-76-liberar-espetaculo.png` });
  await p.keyboard.press('Escape');
  await p.setViewportSize({ width: 360, height: 800 });
  await p.goto(base + '/painel/configuracoes/equipe/');
  await foto('APP-77-celular-equipe');
  await p.setViewportSize({ width: 1280, height: 800 });

  // Cancelar e reembolsar (HU-063, HU-082): o comprador cancela 1 ingresso no prazo e a equipe vê a fila.
  await c.setViewportSize({ width: 1280, height: 800 });
  await c.goto(base + '/meus-ingressos/');
  await Promise.all([c.waitForNavigation(), c.locator('.cancelar-link a').first().click()]);
  await tela('APP-78-cancelar-ingressos');
  const numeroMaria = (await c.locator('.cancelar-pedido p.apoio').nth(1).textContent()).match(/#(\d+)/)[1];
  await Promise.all([c.waitForNavigation(), c.click('button[value=revisar]')]);
  await tela('APP-79-cancelar-revisao');
  await Promise.all([c.waitForNavigation(), c.click('button[value=confirmar]')]);
  await tela('APP-80-ingresso-cancelado');
  await p.goto(base + '/painel/financeiro/reembolsos/');
  await foto('APP-81-reembolsos');
  await Promise.all([p.waitForNavigation(), p.click('tr:has-text("Paula Reis") a:has-text("Recusar")')]);
  await foto('APP-82-reembolso-em-analise');
  await p.goto(base + '/painel/financeiro/reembolsos/?f=banco');
  await Promise.all([p.waitForNavigation(), p.click('tr:has-text("Igor Matos") a:has-text("Marcar concluído")')]);
  await foto('APP-83-reembolso-cartao');
  await p.goto(`${base}/painel/financeiro/reembolsos/novo/?pedido=${numeroMaria}`);
  await foto('APP-84-reembolso-manual');
  await p.setViewportSize({ width: 360, height: 800 });
  await p.goto(base + '/painel/financeiro/reembolsos/?f=todos');
  await foto('APP-85-celular-reembolsos');
  await p.setViewportSize({ width: 1280, height: 800 });

  // Financeiro › Recebimentos (HU-080, HU-081, HU-182): resultado, pedidos com CPF e caixa dos kits.
  await p.goto(`${base}/painel/financeiro/?evento=${mostra}`);
  await foto('APP-91-recebimentos');
  await p.goto(`${base}/painel/financeiro/?evento=${mostra}&aba=kits`);
  await foto('APP-92-caixa-dos-kits');
  await p.setViewportSize({ width: 360, height: 800 });
  await p.goto(`${base}/painel/financeiro/?evento=${mostra}`);
  await foto('APP-93-celular-recebimentos');
  await p.setViewportSize({ width: 1280, height: 800 });

  // Configurações de venda (HU-112, HU-172, HU-019): regras, textos com versões e política do evento.
  await p.goto(base + '/painel/configuracoes/regras-de-venda/');
  await foto('APP-94-regras-de-venda');
  await p.goto(base + '/painel/configuracoes/textos/');
  await foto('APP-95-politicas-e-textos');
  await p.goto(base + '/painel/configuracoes/textos/politica/');
  await Promise.all([p.waitForNavigation(), p.click('button[value=criar-rascunho]')]);
  await p.fill('#texto', (await p.inputValue('#texto')) + '\nTransferência: o ingresso não pode ser transferido.');
  await Promise.all([p.waitForNavigation(), p.click('button[value=previa]')]);
  await foto('APP-96-politica-previa');
  await Promise.all([p.waitForNavigation(), p.click('#editor form:not(.confirmacao) button[value=publicar]')]);
  await foto('APP-97-publicar-politica');
  await Promise.all([p.waitForNavigation(), p.click('button:has-text("Sim, substituir a versão vigente")')]);
  await p.goto(`${base}/painel/eventos/${festival}/painel/politica/`);
  await Promise.all([p.waitForNavigation(), p.click('button[value=criar-rascunho]')]);
  await p.evaluate(() => window.scrollTo(0, 0));
  await foto('APP-98-politica-do-evento');
  await c.goto(base + '/termos/');
  await tela('APP-99-termos-de-uso');

  // E-mails (HU-173, HU-091): modelos, editor com prévia, log de envios e e-mails automáticos do evento.
  await p.goto(base + '/painel/cadastros/emails/');
  await foto('APP-100-modelos-de-email');
  await p.click('a:has-text("Confirmação do pedido com ingresso")');
  await p.fill('#corpo', 'Olá, {nome}.\n\nSeu ingresso para {evento} ({sessao}) está pronto: {link_ingresso}\n\nLocal: {local}. Portões às {abertura}.\n{aviso_meia}\nNos vemos lá!\nEscola de Dança Expressar');
  await Promise.all([p.waitForNavigation(), p.click('button[value=previa]')]);
  await foto('APP-101-editar-modelo-de-email');
  await p.goto(base + '/painel/cadastros/emails/envios/');
  await foto('APP-102-log-de-envios');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/comunicacoes/`);
  await foto('APP-103-emails-automaticos');

  // Clientes e pedidos (HU-175): busca, ficha mascarada e corrigir nome do participante.
  await p.goto(base + '/painel/cadastros/clientes/');
  await foto('APP-104-clientes');
  await p.goto(base + '/painel/cadastros/clientes/?q=maria');
  await Promise.all([p.waitForNavigation(), p.click('a:has-text("Maria Souza")')]);
  await foto('APP-105-ficha-do-cliente');
  await Promise.all([p.waitForNavigation(), p.locator('a:has-text("Corrigir nome")').first().click()]);
  await p.evaluate(() => window.scrollTo(0, 0));
  await foto('APP-106-corrigir-nome');

  // Borderô por sessão (HU-194): vendas, reembolsos e check-ins da Mostra.
  await p.goto(`${base}/painel/eventos/${mostra}/painel/bordero/`);
  await foto('APP-107-bordero');
  // PDF para assinar: salvo ao lado dos prints; vira APP-108-bordero-pdf.png com pdftoppm.
  const pdf = await p.request.get(`${base}/painel/eventos/${mostra}/painel/bordero/?formato=pdf`);
  require('fs').writeFileSync(`${saida}/APP-108-bordero-pdf.pdf`, await pdf.body());

  // Regerar cupom de kit vazado (HU-183): busca o 1º cupom da Maria, regera com motivo e mostra Meus kits.
  await c.goto(base + '/meus-kits/');
  const vazado = (await c.locator('.cupom-codigo').first().textContent()).trim();
  await p.goto(`${base}/painel/eventos/${mostra}/painel/kits/?cupom=${encodeURIComponent(vazado)}`);
  await foto('APP-109-buscar-cupom-de-kit');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/kits/?cupom=${encodeURIComponent(vazado)}&regerar=1`);
  await p.fill('#motivo', 'Código divulgado em grupo de WhatsApp');
  await p.evaluate(() => { document.activeElement.blur(); window.scrollTo(0, 0); });
  await foto('APP-110-regerar-cupom');
  await Promise.all([p.waitForNavigation(), p.click('button[value^=regerar-]')]);
  await p.evaluate(() => window.scrollTo(0, 0));
  await foto('APP-111-cupom-regerado');
  await c.goto(base + '/meus-kits/');
  await tela('APP-112-meus-kits-regerado');

  // Ingressos em meu nome (HU-067): a Ana Clara ganhou da Maria um ingresso da Mostra e entra com o e-mail confirmado.
  const anaClara = await (await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' })).newPage();
  await anaClara.goto(base + '/entrar/?next=/meus-ingressos/');
  await anaClara.fill('#id_username', 'anaclara@exemplo.test');
  await anaClara.fill('#id_password', 'senha-demo-123');
  await Promise.all([anaClara.waitForNavigation(), anaClara.click('button[type=submit]')]);
  await anaClara.screenshot({ path: `${saida}/APP-113-ingressos-em-meu-nome.png`, fullPage: true });
  await Promise.all([anaClara.waitForNavigation(), anaClara.locator('a.botao:has-text("Abrir ingresso")').first().click()]);
  await anaClara.screenshot({ path: `${saida}/APP-114-ingresso-da-participante.png`, fullPage: true });
  // Pedido por pessoa (HU-059): a Maria vê para onde foi cada ingresso, se chegou e quem já abriu.
  await c.goto(base + '/meus-ingressos/');
  await Promise.all([c.waitForNavigation(), c.locator('li:has-text("Ana Clara Souza") a:has-text("Pedido #")').first().click()]);
  await tela('APP-115-pedido-por-pessoa');
  // Corrigir dados do participante (HU-061): erro de digitação no nome da Ana Clara.
  await Promise.all([c.waitForNavigation(), c.locator('li:has-text("Ana Clara Souza") a.link-corrigir').first().click()]);
  await c.fill('#nome', 'Ana Clara Souza Lima');
  await tela('APP-117-corrigir-participante');
  await Promise.all([c.waitForNavigation(), c.click('.corrigir-participante button.botao')]);
  await c.locator('li:has-text("Ana Clara Souza Lima")').scrollIntoViewIfNeeded();
  await tela('APP-118-participante-corrigido');
  // Carteira digital (HU-064) e agenda (HU-045): a Administradora cola o JSON da conta de serviço do Google
  // (chave gerada só para o print); o ingresso mostra a Carteira e a agenda; depois as credenciais saem.
  const { privateKey } = require('crypto').generateKeyPairSync('rsa', { modulusLength: 2048 });
  const contaServico = JSON.stringify({ client_email: 'carteira@expressar-demo.iam.gserviceaccount.com',
    private_key: privateKey.export({ type: 'pkcs8', format: 'pem' }) });
  await p.goto(base + '/painel/configuracoes/carteira-digital/');
  await p.fill('#google_emissor_id', '3388000000022222222');
  await p.fill('#google_json', contaServico);
  await Promise.all([p.waitForNavigation(), p.click('button[value=google]')]);
  await foto('APP-119-carteira-digital');
  await c.goto(base + '/meus-ingressos/');
  await Promise.all([c.waitForNavigation(), c.locator('li:has-text("Ana Clara Souza Lima") a.botao:has-text("Abrir ingresso")').first().click()]);
  await tela('APP-120-ingresso-agenda-e-carteira');
  await p.goto(base + '/painel/configuracoes/carteira-digital/');
  await Promise.all([p.waitForNavigation(), p.click('button[value=remover-google]')]);
  // Mesmo nome e e-mail em dois ingressos: a tela pede confirmação; depois, a reserva é desfeita.
  await c.goto(base + '/');
  await c.click('text=Recital Infantil Expressar 2026');
  await c.locator('.linha-qtd input').nth(0).fill('2');
  await c.locator('.linha-qtd input').nth(0).press('Tab');
  await c.waitForFunction(() => /2 ingressos/.test(document.querySelector('.quadro-compra button.botao-largo').textContent));
  await Promise.all([c.waitForNavigation(), c.click('.quadro-compra button.botao-largo')]);
  await Promise.all([c.waitForNavigation(), c.click('button[value=continuar]')]);
  await c.locator('input[name^=nome-]').nth(1).fill('Maria Souza');
  await c.locator('input[name^=email-]').nth(1).fill('Maria@Exemplo.test');
  await c.check('input[name^=politica-]');
  await Promise.all([c.waitForNavigation(), c.click('button[value=pagar] >> visible=true')]);
  await tela('APP-116-mesma-pessoa-duas-vezes');
  await Promise.all([c.waitForNavigation(), c.click('button[value=voltar]')]);

  // Status, adiar e cancelar evento (HU-011, HU-017, HU-018).
  await p.goto(`${base}/painel/eventos/${festival}/painel/situacao/`);
  await foto('APP-86-status-do-evento');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/adiar/`);
  const campoData = p.locator('input[name^=nova-]').first();
  const [d, m, a, h] = (await campoData.inputValue()).split(/[/ ]/);
  const adiada = new Date(Date.UTC(+a, +m - 1, +d + 14));
  const dois = (n) => String(n).padStart(2, '0');
  await campoData.fill(`${dois(adiada.getUTCDate())}/${dois(adiada.getUTCMonth() + 1)}/${adiada.getUTCFullYear()} ${h}`);
  await p.fill('#motivo', 'Reforma no palco do auditório. A apresentação muda para duas semanas depois.');
  await Promise.all([p.waitForNavigation(), p.click('button[name=revisar]')]);
  await foto('APP-87-adiar-evento');
  await p.goto(`${base}/painel/eventos/${mostra}/painel/cancelar/`);
  await foto('APP-88-cancelar-evento');
  await p.fill('#motivo', 'O teatro ficou indisponível na data.');
  await p.fill('#nome', 'Mostra de Dança Contemporânea Expressar');
  await Promise.all([p.waitForNavigation(), p.click('button:has-text("Cancelar evento e reembolsar")')]);
  await foto('APP-89-evento-cancelado');
  const paginaMostra = await p.locator('a:has-text("Ver página")').getAttribute('href');
  await p.goto(base + paginaMostra.replace(/^https?:\/\/[^/]+/, ''));
  await foto('APP-90-pagina-evento-cancelado');

  // Lote do produtor: duplicar (HU-014), modelo (HU-013), desempenho do cupom (HU-137) e ingresso oculto (HU-034).
  await p.goto(`${base}/painel/eventos/${festival}/duplicar/`);
  await foto('APP-129-duplicar-evento');
  await p.goto(`${base}/painel/eventos/${festival}/salvar-modelo/`);
  await p.fill('#nome', 'Festival de fim de ano');
  await Promise.all([p.waitForNavigation(), p.click('button:has-text("Salvar modelo")')]);
  await foto('APP-130-modelos-de-evento');
  await p.goto(base + '/painel/cupons/desempenho/');
  await foto('APP-131-desempenho-dos-cupons');
  await p.goto(`${base}/painel/eventos/${festival}/painel/`);
  const paginaFestival = (await p.locator('a:has-text("Ver página")').getAttribute('href')).replace(/^https?:\/\/[^/]+/, '');
  await c.goto(base + paginaFestival + '?acesso=alunos2026');
  await tela('APP-132-ingresso-com-codigo-de-acesso');
  // Incentivo à cultura (HU-190, HU-191, HU-192): regras, a regra da Lei Rouanet, a aba do evento e as marcas na página.
  await c.locator('section[aria-labelledby="incentivo-titulo"]').screenshot({ path: `${saida}/APP-136-apoio-cultural-na-pagina.png` });
  await p.goto(`${base}/painel/incentivo/regras/`);
  await foto('APP-133-regras-de-incentivo');
  await p.click('a:has-text("Editar")');
  await foto('APP-134-regra-lei-rouanet');
  await p.goto(`${base}/painel/incentivo/eventos/${festival}/`);
  await foto('APP-135-evento-incentivado-e-plano');
  // Incentivo, lote B (HU-193, HU-195, HU-196): lotes das entidades, página da entidade, ação formativa e relatório.
  await p.goto(`${base}/painel/incentivo/eventos/${festival}/entidades/`);
  await foto('APP-137-cortesias-para-entidades');
  await p.click('td a:has-text("Abrir")');
  await foto('APP-138-lote-da-entidade');
  await c.goto(base + (await p.inputValue('#link-entidade')).replace(/^https?:\/\/[^/]+/, ''));
  await tela('APP-139-ingressos-da-entidade');
  await p.goto(`${base}/painel/incentivo/eventos/${festival}/acoes/`);
  await p.click('td a:has-text("Abrir")');
  await foto('APP-140-acao-formativa-e-presenca');
  await c.goto(base + (await p.inputValue('#link-inscricao')).replace(/^https?:\/\/[^/]+/, ''));
  await tela('APP-141-inscricao-na-acao');
  await p.goto(`${base}/painel/incentivo/eventos/${festival}/relatorio/`);
  await foto('APP-142-relatorio-de-democratizacao');

  // Financeiro (HU-083, HU-084): conciliação pedido × banco e chargeback registrado à mão.
  await p.goto(base + '/painel/financeiro/conciliacao/');
  await foto('APP-143-conciliacao');
  await p.goto(base + '/painel/financeiro/chargebacks/novo/?pedido=48231');
  await foto('APP-144-registrar-chargeback');
  await p.goto(base + '/painel/financeiro/chargebacks/');
  await p.locator("tr", { hasText: "#48230" }).locator("a:has-text(\"Abrir\")").click();
  await foto('APP-145-chargeback-aberto');

  // Bilheteria (HU-085): o papel Bilheteria vende na porta e a entrada já fica feita.
  const caixa = await (await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' })).newPage();
  await caixa.goto(base + '/entrar/');
  await caixa.fill('#id_username', 'caio@expressar.test');
  await caixa.fill('#id_password', 'senha-demo-123');
  await Promise.all([caixa.waitForNavigation(), caixa.click('button[type=submit]')]);
  await caixa.screenshot({ path: `${saida}/APP-146-bilheteria-sessoes.png`, fullPage: true });
  await Promise.all([caixa.waitForNavigation(), caixa.locator('a.bilheteria-sessao').first().click()]);
  await caixa.locator('.bilheteria-itens input').first().fill('1');
  await caixa.check('input[name=meio][value=cartao_pos]');
  await Promise.all([caixa.waitForNavigation(), caixa.click('button:has-text("Registrar venda")')]);
  await caixa.screenshot({ path: `${saida}/APP-147-bilheteria-venda.png`, fullPage: true });

  // Padrão de interface M&S (MS-UX13/14): Perfil e segurança e o catálogo de componentes.
  await p.setViewportSize({ width: 1280, height: 800 });
  await p.goto(base + '/conta/perfil/');
  await foto('APP-148-perfil-e-seguranca');
  await p.goto(base + '/painel/configuracoes/componentes/');
  await foto('APP-149-catalogo-de-componentes');

  // Perfil sem acesso ao painel (HU-005): a Portaria só faz o check-in.
  const portaria = await (await navegador.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, locale: 'pt-BR' })).newPage();
  await portaria.goto(base + '/entrar/?next=/painel/eventos/');
  await portaria.fill('#id_username', 'eva@expressar.test');
  await portaria.fill('#id_password', 'senha-demo-123');
  await Promise.all([portaria.waitForNavigation(), portaria.click('button[type=submit]')]);
  await portaria.screenshot({ path: `${saida}/APP-65-acesso-negado.png`, fullPage: true });

  await navegador.close();
})();
