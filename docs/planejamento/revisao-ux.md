# Revisão de UX — Gestão de Shows

A revisão reúne a avaliação inicial de HUs, fluxos e protótipos de 04/12/2026 e duas rodadas de análise das telas da aplicação Django.

## Revisão das telas da aplicação Django

As duas rodadas cobrem 15 capturas da [galeria da aplicação](../aplicacao/README.md). Os itens abaixo são propostas de UX. A interação em desktop e celular ainda precisa ser validada.

### Administração

O painel da produtora deve ter navegação própria, com menu lateral por função e acesso à vitrine pela ação **Ver página do evento**. Dentro do evento, manter nome, status e sessão selecionada visíveis. Usar cabeçalhos compactos, valores alinhados à direita e estados identificados por texto.

| Prioridade | Tela | Achado | Mudança proposta |
|---|---|---|---|
| P1 | Meus eventos · APP-02 | Várias sessões alongam a linha e afastam a ação do nome do evento. | Mostrar próxima sessão, quantidade de sessões, local e status. Acrescentar filtros de situação e período. Preservar busca e filtros ao voltar. |
| P1 | Painel do evento · APP-43 | Filtros, ações, abas e cartões se acumulam no topo. No print, um valor monetário quebra em duas linhas. | Compactar cabeçalho. Destacar vendidos, disponíveis, aguardando pagamento e valor pago. Reunir os controles de venda em **Vendas** e descrever o efeito de abrir ou fechar. |
| P1 | Data e local · APP-04 | Sessões repetem formulários altos. O nome do local é cortado e a captura usa datas e horários em formato americano. | Resumir sessões prontas em linhas editáveis. Priorizar data, início e local. Exibir datas em DD/MM/AAAA e horas em 24h. Ao editar o limite do local, indicar as sessões afetadas. |
| P1 | Cadastro de ingressos · APP-07 | Modelos, ingresso salvo e resumo têm peso semelhante. Editar, duplicar e excluir competem entre si. | Mostrar modelos ao criar, priorizar o ingresso salvo na edição e agrupar ações secundárias. Distinguir capacidade da sessão, limite do ingresso e limite de meia-entrada. |
| P1 | Novo kit e lista de kits · APP-53 e APP-54 | A revisão e o resumo lateral repetem dados. A pendência fica longe da ação e o filtro **Todas · /** aparece incompleto. | Organizar em **Dados do kit → Cupons → Validade**, com um resumo e uma ação principal por etapa. Na lista, destacar estado, preço, vendidos e pendência. Colocar **Resolver pendência** junto à causa e verificar a contagem do filtro. |
| P0 | Revisar e publicar · APP-33 | **Abrir ao publicar** aparece com selo **Fechada** e campos de agendamento. O botão final menciona apenas a publicação. | Mostrar **Agora: fechada** e **Ao publicar: aberta**. Exibir datas quando **Agendar venda** estiver selecionado. Usar **Publicar e abrir venda de ingressos** quando a ação fizer ambos. |
| P1 | Participantes · APP-44 | O CPF do comprador aparece na célula identificada pelo nome do participante. | Distinguir comprador e participantes no detalhe do pedido. Exibir filtros ativos, indicar o alcance do CSV e confirmar o destinatário antes de reenviar. |
| P1 | Portaria · APP-46 | **Abrir a tela de check-in** aparece depois de equipe, indicadores e ocorrências. | Colocar **Abrir check-in** e **Copiar link da portaria** no topo. Exibir sessão, presentes, faltantes e recusas. Reunir concessão e revogação em **Equipe e acessos**. No celular, priorizar **Ler QR Code** e **Buscar participante**. |

### Comprador

| Prioridade | Tela | Achado | Mudança proposta |
|---|---|---|---|
| P1 | Vitrine · APP-20 | Os cartões mostram nome e data, com pouca indicação do local e da situação da venda. | Incluir busca e padronizar capa, título, data, local e situação. Mostrar **Ver evento** e usar uma capa neutra quando faltar imagem. |
| P1 | Página do evento · APP-21 | A capa ocupa boa parte da tela e o botão vem depois da lista de quantidades. | Trazer título, data, local e **Escolher ingressos** para o início. No celular, mostrar quantidade, total e **Continuar** após selecionar. Agrupar as opções de meia-entrada com acesso aos critérios de elegibilidade. |
| P1 | Carrinho · APP-23 | O desconto aparece por ingresso, mas o campo de cupom fica distante do total. | Colocar **Tenho um cupom** junto ao resumo. Informar quantos ingressos receberam desconto e por que algum ficou de fora. Preservar código, sessão e seleção ao voltar ou entrar na conta. |
| P1 | Pix · APP-26 | **Copiar código Pix** fica abaixo do QR e do código longo. **Atualizar** disputa atenção com a ação principal. | No celular, mostrar valor, vencimento e **Copiar código Pix** primeiro. Orientar o uso do Pix Copia e Cola após a cópia. Manter QR para pagamento em outro aparelho, recolher os detalhes do pedido e usar **Verificar pagamento** na consulta manual. |
| P0 | Compra confirmada · APP-27 | A mensagem diz que os ingressos estão sendo emitidos, enquanto os itens já aparecem disponíveis. | Gerar a mensagem a partir dos estados reais de emissão. Informar quantos ingressos podem ser abertos, destacar **Ver meus ingressos** e agrupar os participantes por sessão. |
| P1 | Meus ingressos · APP-28 | O pedido é o título principal e o evento se repete por ingresso. | Agrupar por evento e sessão, com os próximos primeiro. Evidenciar **Abrir QR Code** e manter PDF e número do pedido como informações secundárias. Dar acesso a **Meus kits** pela área da conta. |

### Referências para as propostas

- **Shopify Admin** usa busca, filtros e visualizações reutilizáveis em listas operacionais. [Busca e filtros da Shopify](https://help.shopify.com/pt-BR/manual/products/searching-filtering)
- **Odoo Eventos** mantém data, local e participantes no contexto do evento. O balcão de registro oferece leitura e seleção manual. [Eventos](https://www.odoo.com/documentation/20.0/pt_BR/applications/marketing/events/event_setup/create_events.html) · [Balcão de registro](https://www.odoo.com/documentation/20.0/pt_BR/applications/marketing/events/registration_desk.html)
- **GOV.UK Design System** oferece um padrão de revisão antes da confirmação, com acesso aos dados que precisam de correção. [Check answers](https://design-system.service.gov.uk/patterns/check-answers/)
- **Sympla** coloca a aplicação do cupom no quadro de ingressos. **Sympla e Eventbrite** dão acesso ao ingresso pelo e-mail e pela conta. [Cupom na Sympla](https://ajuda.sympla.com.br/hc/pt-br/articles/204767825-Como-posso-utilizar-c%C3%B3digos-promocionais) · [Ingressos na Sympla](https://ajuda.sympla.com.br/hc/pt-br/articles/115005427246-Como-acessar-meus-ingressos) · [Ingressos na Eventbrite](https://www.eventbrite.com/help/en-us/articles/319355/where-are-my-tickets/)

### Validação das melhorias

1. Antes de publicar, pedir ao produtor que explique onde a página ficará visível e quais vendas abrirão. Conferir os modos manual e agendado.
2. Pedir que o produtor encontre um evento, retome o cadastro, ajuste uma sessão e resolva uma pendência de kit. Ao voltar, conferir os filtros da lista.
3. No celular, encontrar um evento, aplicar um cupom parcialmente elegível, copiar o Pix e retornar à compra. Conferir o estado quando o Pix expira e quando apenas parte dos ingressos foi emitida.
4. Localizar um ingresso e abrir seu QR Code pelo celular. Na portaria, iniciar o check-in e identificar a sessão correta antes da primeira leitura.

## Avaliação inicial dos protótipos — 04/12/2026

| Prioridade | Jornada e HUs | Componente e critério | Situação |
|---|---|---|---|
| P0 | Criar e publicar evento · [HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) a 145, 181 | Indicador de rascunho ("Salvo às …", "Falha ao salvar" com nova tentativa) e checklist acionável: cada pendência abre a etapa com o campo marcado e volta à revisão | **Feito no protótipo** (T01, T02–T05, E01) |
| P0 | Cadastro de kit · [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a 162, 167 | Evento selecionado, composição e resumo lado a lado, períodos de venda e de uso separados, revisão antes de salvar, "Definir desconto" com prévia, filtros na lista | **Feito no protótipo** (K01–K03) |
| P0 | Cadastros e atendimento · [HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md), 177, 180 | Tabela com filtros preservados ao voltar e ficha do registro; mostrar pedido, evento e destinatário mascarado antes de reenviar; diferenciar lista vazia, sem resultado e erro | **Pendente** (A04 tem busca e situação; falta a ficha contextual) |
| P0 | Check-in · [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), 071, 074, 176 | Leitura com campo manual e cartão de resultado (válido, usado, inválido por texto e ícone); alerta de meia pede conferência do documento; foco volta à leitura | **Feito no protótipo** (P01–P03) |
| P0 | Compra e emissão · [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) a 057, 120 a 122 | Resumo do pedido com desconto, taxa quando configurada, total e prazo da reserva; confirmar preço alterado; distinguir pagamento pendente, confirmado e ingresso disponível | **Só wireframe** (fluxo de telas B05–B07); kits e compra com cupom no protótipo (K04–K07) |
| P1 | Cupons · [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), 134 | Prévia do desconto e total previsto; "Copiar código" com retorno; link com cupom | **Feito no protótipo** (C01–C04) |
| P1 | Ações sensíveis · [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), 018, 082, 177 | Diálogo com o que é afetado, motivo quando exigido e verbo específico ("Cancelar evento"); foco volta ao botão de origem | **Feito no protótipo** (E05) |

## Não alterar (decisões do usuário)

- Comprar kit ou ingresso exige conta de comprador; não há compra como convidado ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)).
- Cupom de kit vale só na Inteira; com outro cupom ou na Meia, a mensagem é "Cupom não disponível para esta compra" ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
- Não há troca de cupom por ingresso: o ingresso é sempre comprado, com o cupom na tela de compra.
- Mudança depois de vendas mostra aviso; capacidade menor que os ingressos comprados mostra aviso importante ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
- Kit com desconto a definir bloqueia a venda de ingressos; o comprador nunca vê cupom a definir na compra ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)).
- "Ingresso para entrada" fica salvo no aparelho e abre sem internet ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).
- Cortesia é feita via cupom de 100% ou via kit emitido sem cobrança ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md)); kit sem cobrança conta como vendido; cupom de cortesia aparece como "Enviado" até a compra e todos ficam em Cupons.

## Padrão de formulários — 22/12/2026

Revisão de nove formulários, de 360 a 1280 px: usuários, entidades, produtora, locais, kits, conta de recebimento, regras de venda, eventos e sessões, participantes. O problema central era usar colunas iguais para dados de tamanhos diferentes. O padrão abaixo fica em `app/static/app.css` e vale para todo cadastro novo.

**Grade adaptativa** (`.grade-2`, `.grade-3`, `.grade-4`, `.grade-formulario`)
- Cada grade tem um máximo de colunas e uma largura mínima por campo: 260, 200 e 160 px. Quando não cabe, o campo desce para a linha seguinte. Não há ponto de quebra fixo: antes, um celular de 430 px tinha campos mais estreitos que um de 360 px.
- Os campos da mesma linha dividem as faixas de rótulo, campo e textos (subgrid). Um rótulo de duas linhas ou um erro não desloca os vizinhos.
- `.campo-inteiro` ocupa a linha toda.

**Linha com largura pelo tipo de dado** (`.linha-campos`). Usada em endereço, documentos, valores e períodos. O campo sem tipo ocupa o espaço restante.

| Tipo | Classe | Largura no desktop |
|---|---|---|
| Nome, razão social, e-mail, descrição, arquivo | sem classe ou `.campo-largo` | todo o espaço disponível |
| CPF · CNPJ · Telefone | `.campo-cpf` · `.campo-cnpj` · `.campo-tel` | 200 · 230 · 210 px |
| CEP (com busca) · Número · Complemento · UF | `.campo-cep-busca` · `.campo-numero` · `.campo-complemento` · `.campo-uf` | 340 (campo de 160 + botão) · 112 · 220 · 104 px |
| Data · Hora · Data e hora | `.campo-data` · `.campo-hora` · `.campo-datahora` | 160 · 120 · 240 px |
| Valor (R$) · Percentual · Quantidade | `.campo-dinheiro` · `.campo-pct` · `.campo-qtd` | 180 · 140 · 140 px |

No celular, cada campo ocupa no máximo a largura disponível. Dentro de uma grade, a classe de tipo limita a largura do campo sem mudar a coluna.

**Visual**
- Campo de 44 px com texto de 16 px.
- Rótulo acima, em 14 px semibold, a 6 px do campo.
- Ajuda e erro abaixo do campo, em 14 px. A dica que ficava no rótulo passou para baixo do campo.
- Espaço de 16 px entre colunas, 20 px entre linhas e 28 px entre grupos.
- Valores e percentuais alinhados à direita.
- Ação principal em destaque; Voltar e Cancelar com menor peso, como link.

**Aplicado nos formulários**
- **Usuários** (substituído em 22/12/2026 pelos perfis somados, abaixo): Nome completo e E-mail em linhas inteiras; perfis em cartões compactos, com uma descrição e a abrangência em selo; Espetáculos autorizados só para Portaria e Bilheteria; sem cartão dentro de cartão.
- **Endereço** (produtora e locais): CEP com busca · Endereço / Número · Complemento · Bairro / Cidade · UF.
- **Entidades:** Responsável · E-mail · Telefone.
- **Conta de recebimento:** Agência · Conta · Convênio · Carteira; arquivos e senha do certificado em duas colunas com largura cheia no celular; taxas com largura de percentual.
- **Kits:** nome em linha própria; prefixo, preço e quantidade alinhados; cupons alinhados pelo topo, com "Ilimitado" abaixo do campo; períodos com espaço para data e hora.
- **Sessões e cupons:** campos de hora, data e hora e quantidade com largura do tipo; imagens do evento com o texto alternativo ao lado da miniatura.
- **Topo do comprador:** os links quebram linha em vez de criar rolagem horizontal.

**Medição** (Playwright, 13 telas × 8 larguras: 360, 375, 390, 412, 430, 768, 1024 e 1280 px). O teste visual fica em [`app/tests/visual/formularios.js`](../../app/tests/visual/formularios.js) e roda contra o servidor com os dados de demonstração. Resultado atual: 104 medições sem problema.

| Campo | Antes | Depois |
|---|---|---|
| Nome e e-mail do usuário, a 430 px | 143 e 169 px | 348 px |
| E-mail da entidade, a 430 px | 97 px | 314 px |
| E-mail do participante, a 430 px | 168 px | 348 px |
| Certificado digital, a 430 px | 94 px | 306 px |
| Razão social, a 768 px | 190 px | 392 px |
| Data e hora do período do kit, a 430 px | não medido | 260 px |
| UF da produtora, a 1280 px | 406 px | 104 px |
| Desalinhamento entre campos da mesma linha | até 72 px | 0 px |
| Rolagem horizontal | participantes a 768 px | nenhuma |

**Não aplicado (divergência registrada)**
- Senha e Confirmar senha no cadastro de usuário: pela regra aprovada, a pessoa cria a própria senha pelo link de primeiro acesso. Pôr a senha no cadastro muda a política de acesso e depende de decisão.
- Telefone no cadastro de usuário: resolvido em 22/12/2026. O usuário aprovou como **contato interno**: opcional, só o Administrador vê, fora das telas públicas, dos e-mails e da auditoria (a auditoria registra só que o campo mudou).


## Perfis somados e componentes de escolha — 22/12/2026

**Nova regra de negócio (aprovada pelo usuário, prevalece sobre a de um perfil por pessoa).** Cada pessoa tem um ou mais perfis e as permissões somam. Administrador, Produtor e Financeiro valem para o sistema; Portaria e Bilheteria valem por espetáculo autorizado. Exemplo: Financeiro em tudo e Portaria em 2 espetáculos. Não há troca manual de perfil.
- Cadastro: Dados pessoais (nome, e-mail, telefone com máscara, Situação em switch) · Acesso ao sistema (combobox múltiplo com etiquetas) · Permissões por espetáculo (combobox com pesquisa, `＋ Adicionar` e tabela Espetáculo / Portaria / Bilheteria / lixeira, só quando há perfil operacional) · Cancelar / Salvar.
- Lista: Usuário · Perfis (`Financeiro · Portaria`) · Espetáculos autorizados (`Sistema`, `2 espetáculos`, `Sistema · 1 espetáculo na Portaria`) · Situação · menu ⋮ (Editar usuário, Gerenciar acessos, Liberar espetáculo em janela compacta, Redefinir senha, Desativar usuário, Consultar histórico).
- Django: `MembroEquipe.perfis` (lista) e `AcessoEspetaculo` (usuário + espetáculo + perfil, único). Validação no servidor; migração `contas 0004` preserva os acessos; concessões e revogações na auditoria.

**Padrão de componente de escolha**

| Situação | Componente |
|---|---|
| 2 ou 3 alternativas curtas e exclusivas | Radio |
| 4 ou mais alternativas | Combobox simples |
| Lista longa ou que cresce (espetáculos, locais, entidades, sessões) | Combobox com pesquisa |
| Várias opções ao mesmo tempo | Combobox múltiplo com etiquetas |
| Poucas permissões independentes | Checkbox |
| Ligar ou desligar uma situação | Switch |
| Escolha comercial importante | Cartões selecionáveis (radio visível) |

O combobox (`static/combobox.js`) aprimora um `<select data-combobox>`: sem JavaScript, o select nativo continua funcionando e é ele que vai no formulário. Pesquisa sem acento e por palavras em qualquer ordem, teclado (setas, Enter, Esc, Backspace), `role=combobox`/`listbox` e anúncio do número de resultados.

**Aplicado**
- Combobox múltiplo: perfis do usuário.
- Combobox com pesquisa: espetáculo das permissões e da janela Liberar espetáculo; filtro de evento em Cupons, Desempenho, Recebimentos e Envios de e-mail; local da sessão no assistente; escola ou entidade (lotes e ações de incentivo); sessão no topo do painel do evento, nos lotes e no relatório do incentivo; pessoa da equipe na portaria do evento; banco da conta de recebimento (com a observação "Pix e cartão" ou "Só Pix").
- Switch: situação do usuário e do modelo de e-mail.
- Mantidos como estão: certificado PEM/PFX, período de validade do cupom, forma de pagamento no checkout (Pix e cartão visíveis, com ícone), tipo de desconto, ambiente sandbox/produção, quantidade ilimitada (checkbox).
- Combobox simples (select nativo, já em uso): classificação indicativa, UF, fuso, prazos e parcelas.

**Não aplicado (divergência registrada)**
- Cidade em combobox com pesquisa: o sistema não tem lista de cidades; a cidade vem do CEP (ViaCEP) e fica editável. Uma lista de municípios (IBGE) seria um dado novo a manter.
- Tipo de ingresso e tipo de kit em combobox: hoje não são escolhas de uma lista; cada ingresso e cada kit é cadastrado com nome próprio no assistente e no formulário do kit.
- Produtora em combobox: há uma produtora só (a conta da escola); não há escolha a fazer.

| Componente | Uso inicial |
|---|---|
| Campo com mensagem e resumo de erros | Assistente, cadastros, cupom e checkout. Manter dados, associar a mensagem ao campo e levar ao primeiro erro |
| Tabela com filtros e estados da lista | Eventos, cadastros, pedidos, cupons e kits. Filtros na URL e paginação quando o volume pedir |
| Diálogo e painel lateral | Formulários curtos e confirmações. Teclado, foco visível, Escape quando seguro e foco restaurado |
| Indicador de situação | Rascunho, vendas (Agendada, Aberta, Fechada), pagamento, emissão e check-in. Sempre texto + cor |
| Barra de ações e resumo | Publicação e checkout. Uma ação principal; total, prazo e próximo passo visíveis no celular |

Primeiras versões com templates Django, HTML semântico, tokens da M&S e HTMX onde houver atualização parcial. JavaScript específico só para leitura de QR e interação local.

## Revisão de UX e UI — 28/12/2026

Revisão externa da versão de 27/12/2026, com 21 itens (UX-001 a UX-021) e 13 propostas em wireframe, testada num ambiente isolado com os dados de demonstração. O usuário pediu para aplicar **tudo menos os experimentos**. Ficaram de fora UX-014 e UX-017, que pedem teste com pessoas antes de decidir, e UX-021, marcado como evolução futura.

**Decisão do usuário:** Liberar espetáculo permite **as duas funções** (Portaria e Bilheteria) no mesmo espetáculo de uma vez.

| Item | O que mudou |
|---|---|
| UX-001 | Menu ⋮ de Usuários vira folha no pé da tela até 820 px, com itens de 44 px e `Fechar`; o foco volta ao botão do menu. |
| UX-002 | Liberar espetáculo usa caixas de marcar (“Função neste espetáculo”). Após um erro, a escolha continua marcada; libera o que falta e só dá erro se nada for novo. |
| UX-003 | Menu da conta (nome no topo) em todas as áreas: **Minhas funções**, com os perfis e os espetáculos, e Sair. |
| UX-004 | `Desativar usuário` abre uma confirmação com o nome e o acesso de hoje; o acesso só é cortado no POST. Continua protegido o último Administrador. |
| UX-005 | Menu lateral em grupos recolhíveis: Eventos, Operação, Financeiro, Atendimento, Cadastros e Administração, que começa por Usuários. O grupo da tela atual abre sozinho; os demais lembram o estado. `Recolher menu` deixa só os ícones. Sem JavaScript, tudo fica aberto. |
| UX-006 | No celular, as abas do evento viram `Seções do evento: <atual>`, que abre a lista. |
| UX-007 | O assistente troca “Sair para Meus eventos” por `‹ Voltar a eventos`; Sair fica no menu da conta. |
| UX-008 | O título da página de Usuários deixa de carregar a janela e o script. |
| UX-009 | Kit: `Revisar e salvar` vira `Revisar kit`, com o aviso de que nada é gravado antes da revisão; no celular, uma barra no pé repete o preço e o botão. |
| UX-010 | Campo com erro aponta para a própria mensagem (`aria-describedby`), no assistente de data e local e, por um ajuste geral, em todos os formulários. |
| UX-011 | Em Recebimentos, os atalhos para Reembolsos, Participantes e Borderô dizem que abrem o evento inteiro, sem o período escolhido. |
| UX-012 | A aba Portaria do evento vira **Equipe e entradas**, com `Operar portaria` no alto. |
| UX-013 | `Copiar link` só diz “copiado” quando a cópia funcionou; senão, seleciona o campo e pede para copiar. |
| UX-015 | `Mais ações` agrupado: Configurar, Divulgar e reutilizar e Alterar programação; Cancelar evento fica separado, em vermelho. |
| UX-016 | Cadastro de usuário: “Associar acessos à conta”, para quem já tem conta de comprador. |
| UX-018 | Topo do comprador com Eventos, Meus ingressos, Carrinho e o menu da conta (Meus kits e Sair): 93 px a 360 px. |
| UX-019 | **Trocar área** no menu da conta leva ao painel, à Portaria ou à Bilheteria, só nas áreas que a pessoa pode abrir. |
| UX-020 | Borda de campo própria (`--ms-borda-campo`, #7D8BA5: 3,4:1 no branco), separada da linha dos divisores. |

Conferido a 360 px e 1280 px, sem rolagem lateral nem erro de JavaScript. Testes em `app/tests/test_revisao_ux_28.py`.

| Não aplicado | Por quê |
|---|---|
| UX-014 | Experimento feito (28/12/2026, a pedido do usuário): a Portaria separa os modos `Câmera` e `Leitor ou digitar`, lembrados no aparelho. No modo Câmera o campo não ganha foco, e o teclado não cobre a câmera; no Leitor o foco fica no campo para o leitor físico. Câmera negada volta a digitar sem perder a sessão. Falta confirmar em iOS e Android reais (PO3 da [validação com pessoas](validacao-com-pessoas.md)). |
| UX-017 | Experimento feito (28/12/2026): `Escolher os ingressos` junto de `Aplicar` no carrinho e no Pagamento, com o botão dizendo em quantos o cupom entra; o resultado mostra o alcance e o total ("Agora 4 de 5 ingressos com desconto · total R$ 144,00"); cada cupom aplicado mostra "em N de M ingressos". Falta confirmar com pessoas (CO6). |
| UX-021 | Evolução futura. |

## Padrão de interface M&S (MS-UX) — 28/12/2026

Revisão externa que propõe um padrão comum aos sistemas da M&S do Brasil. O usuário pediu os itens **P1 do Gestão de Shows**. Os itens do outro sistema e os P2 ficaram para depois.

**Regra da ajuda (MS-UX01).** Nenhum comentário permanente por padrão. A explicação fica num **ⓘ** de 16 px ao lado do rótulo, que abre um texto de até 300 px com clique, toque ou Enter e fecha com Esc, outro toque ou outro ⓘ. O texto continua no HTML: o campo aponta para ele (`aria-describedby`) e o leitor de tela o lê ao entrar no campo. Ficam visíveis: erros, consequências financeiras e operacionais e, quando indispensável, uma frase curta (`.dica`). Uso: `{% load ajuda %}` e `{% ajuda "id" "Rótulo" %}texto{% endajuda %}` dentro de `<div class="rotulo-campo">`.

| Item | O que mudou |
|---|---|
| MS-UX01 | Componente `ajuda` (tag de modelo, `ajuda.js` e estilos). Popover nativo do navegador, posicionado junto do ⓘ, com área de toque de 44 px. Vale para trechos trazidos pelo htmx. |
| MS-UX02 | Comentários dos formulários revistos viram ⓘ. Telas do Financeiro e da conta trocam "Cobranca-API" por "banco"; "Release 2" sai da tela (o boleto aparece como "em breve"). |
| MS-UX03 | Conta de recebimento em seções recolhíveis: Dados bancários, Credenciais, Meios de pagamento, Cartão de crédito e Configurações avançadas (Carteira). No cadastro vêm abertas; com a conta **Conectada**, fechadas com uma linha de resumo, e `Testar conexão` sobe para logo depois do resumo. Com erro, tudo abre. Os campos do certificado seguem o tipo escolhido, o alerta de Produção aparece só em Produção e as parcelas do Pix Automático só com ele marcado. O exemplo de parcelas fica em "Ver exemplo". |
| MS-UX05 | Regras de venda com a unidade no rótulo (min, dias, horas), uma única informação geral ("Estas configurações valem para os pedidos novos.") e a explicação de cada regra no ⓘ. Os limites continuam validados no servidor. |
| MS-UX08 | Ingresso mostra o resultado: selo **Gratuito** com preço zero, preço da meia calculado, "Máximo: N" como dica. Datas de venda só com **Datas próprias**; código de acesso só no ingresso oculto. A legenda do resumo por sessão vai para "Como ler o resumo". |
| MS-UX09 | Usuários: "E-mail de acesso" com exemplo no campo, explicações no ⓘ e o aviso visível "Este usuário terá acesso a todos os espetáculos da produtora." quando há perfil de sistema. A tabela de permissões por espetáculo continua igual. |
| MS-UX10 | Campos de número com rótulo longo têm a largura de um número (`campo-qtd-largo`); rótulo com ⓘ tem a mesma altura do rótulo simples, e os campos da mesma linha ficam alinhados. |
| MS-UX15 | axe-core (WCAG 2.1 AA) sem violações nas seis telas revistas a 360 e 1280 px, com as seções abertas; sem rolagem lateral; ⓘ testado por teclado e por toque (iPhone emulado), sem perder o preenchimento. |

Altura do conteúdo a 360 × 800 px, com os dados de demonstração (conta já conectada) e blocos de apoio visíveis:

| Formulário | Antes | Depois |
|---|---|---|
| Conta de recebimento (conectada) | 7.369 px · 14 blocos | 1.646 px · 3 |
| Produtora | 3.352 px · 8 | 2.650 px · 0 |
| Local | 2.354 px · 4 | 2.172 px · 0 |
| Regras de venda | 2.017 px · 9 | 1.410 px · 0 |
| Novo usuário | 1.312 px · 5 | 1.017 px · 1 |

Testes em `app/tests/test_padrao_ms.py`.

| Não aplicado | Por quê |
|---|---|
| MS-UX04, 06, 07 | São do outro sistema. |
| MS-UX11 a 14 | P2: feitos no lote seguinte, abaixo. |
| Switch "Disponível para venda" no ingresso | Nenhuma tela liga ou desliga um ingresso hoje: a venda segue a abertura do evento ou as datas próprias, e Oculto tira o ingresso da página. Pausar a venda de um ingresso seria regra nova; fica para decisão. |
| Modelos de ingresso em combobox | Os modelos continuam como botões: cada um preenche o formulário na hora, e a escolha fica visível. |

### Itens P2 (MS-UX11 a 14) — 28/12/2026

Feitos a pedido do usuário ("Fazer os P2 do Shows").

| Item | O que mudou |
|---|---|
| MS-UX11 | **Kit:** a descrição tem o selo **Público**; o campo do desconto mostra a unidade (% ou R$) e some no "a definir"; as datas de venda só aparecem com **Datas próprias** (o servidor descarta datas escondidas) e as de uso só com **Definir início e/ou fim**; as explicações dos cupons e da validade vão para o ⓘ. Kit com vendas mostra só o nome para editar, e o resto fica como consulta no resumo, sem campos desabilitados. **Cupom:** o rótulo do desconto segue o tipo (por exemplo "Desconto (R$ por pedido)") e o campo some no Ingresso gratuito; em Mais opções, **Validade** e **Limites** viram grupos com ⓘ, e as **Faixas de desconto** ficam numa seção recolhida. |
| MS-UX12 | Nas telas de um evento, o alto do menu lateral mostra o **Evento atual**, com link para o painel dele. O grupo do menu passa a se chamar **Administração da produtora**, e o grupo de Mais ações do evento, **Configurar este evento**. |
| MS-UX13 | Menu da conta igual nas quatro áreas (painel, site, Portaria e Bilheteria), agora com **Perfil e segurança**: nome, e-mail para consulta, funções e troca de senha com a senha atual. Trocar a senha encerra as outras sessões e fica na auditoria, sem dados pessoais. |
| MS-UX14 | Catálogo de componentes em `Painel › /painel/configuracoes/componentes/` (só Administrador), feito com as classes reais: cores, campos e larguras, ajuda ⓘ, escolhas, exibição condicional, seções, avisos, selos, botões e resumo de consulta. Regras em [padrão de interface](../aplicacao/padrao-de-interface.md). |

A exibição condicional virou componente (`condicional.js`, atributo `data-mostrar-se`): sem JavaScript, tudo aparece, e um bloco com erro nunca some. O axe não encontrou violações nas 12 telas a 360 e 1.280 px. A tabela de vendas do kit ganhou foco pelo teclado.

| Divergência ou não aplicado | Por quê |
|---|---|
| Perfil e segurança | Não havia página nem história para isso. Feita no mínimo (nome e senha). O e-mail não muda aqui, porque é o login e o vínculo com pedidos; quem muda é o Administrador. A autenticação em dois fatores ([HU-006](historias/EP01-contas-e-permissoes/HU-006-autenticacao-em-dois-fatores.md)) segue na versão futura. |
| Evento do cupom em combobox com pesquisa e seleção múltipla | Mantidas as caixas de marcar: a produtora tem poucos eventos e todos ficam à vista. Rever se passar de uns dez eventos ativos. |
| Código do cupom com geração automática | Já existia (`Gerar código`). |
| Favoritos, busca no menu e atalhos de teclado | Não existem no sistema; criar seria funcionalidade nova. Ficam para quando houver a mesma regra no outro sistema. |
| Botões Salvar, Cancelar e Voltar | Regra escrita no catálogo (voltar ou cancelar à esquerda, ação principal à direita, uma só por tela). As telas que fogem dela serão ajustadas quando forem revistas. |
| Altura de 40–44 px no computador, rótulo de 14 px | Campos e botões seguem com 44 px (área de toque mínima); rótulos com 14 px. |

## 4ª revisão de UX — 29/12/2026

Os arquivos anexos à revisão (relatório e propostas em HTML) não puderam ser abertos aqui; o trabalho seguiu a tabela de problemas e as recomendações de menu do texto. Cada problema foi reproduzido no navegador antes da correção e medido de novo depois.

| Problema | Encontrado | O que mudou | Depois |
|---|---|---|---|
| Botão de liberar acesso fora da tela no celular deitado | Com uma função, a janela cabia; com Portaria e Bilheteria juntas (ou em 640×260), passava da tela e não rolava | Janelas rolam por dentro (`max-height` da tela) e os botões ficam presos embaixo | Botão à vista em 740×360 e 640×260, com a lista de espetáculos funcionando dentro da janela |
| Resumo do kit com preço antigo após falha | Sem tratamento de erro no recálculo ao digitar | Tempo-limite de 8 s; na falha, o resumo esmaece com aviso ("confira em Revisar kit"), o preço da barra vira "—" e as prévias dos cupons somem; a próxima resposta boa volta ao normal | Testado com a rede cortada e restabelecida |
| Toque na borda de cima do campo abre a ajuda | 23 campos (a revisão citou 10): a área de toque do ⓘ descia 13 px sobre o campo | A área de toque para 1 px acima do campo | 0 campos |
| Ajudas cortadas em telas menores | Não reproduzido: 46 ajudas abertas em 740×360, 320×568 e 360×640, nenhuma cortada | Por garantia, a ajuda tem altura máxima com rolagem e, sem espaço acima nem abaixo, fica dentro da tela | 0 cortadas |
| Menus com foco e fechamento pelo teclado | Menu da conta e ⋮ dos usuários não fechavam ao sair com Tab; Mais ações do evento não tinha Escape nem clique fora | `menus.js` comum a todos os menus suspensos (conta, ⋮, Configurar evento, Mais ações de evento, ingressos, cupons e kits): Escape fecha e devolve o foco, clique fora e Tab para fora fecham, abrir um fecha os outros | Escape, Tab e clique fora conferidos nos três tipos |
| Rolagem horizontal no cadastro de usuários no tablet | Lista de usuários passava da tela em 768 e 820 px | A lista vira cartões até 960 px | Sem rolagem em 768, 820 e 1.024 px |
| Conta de recebimento longa | 1.869 px no celular | Resumo em linhas de rótulo e valor; linha Situação retirada (o selo já diz); Testar conexão ao lado do resumo, sem seção própria | 1.643 px (−12%) no celular e 1.141 px no computador |

| Recomendação de menu | O que mudou |
|---|---|
| Clientes e pedidos como acesso direto | O grupo Atendimento tinha um item só; virou link direto, separado por um divisor |
| Recolher menu sempre à vista | Foi para o alto do menu |
| Destacar Configurar evento | Botão próprio e principal no topo do evento (editar, checklist e datas, política, e-mails, status); Mais ações fica com divulgar, programação e cancelar. No celular, os botões quebram de linha |
| Simplificar Administração da produtora | Dividida em **Produtora e equipe** (Usuários, Produtora, Políticas e textos) e **Vendas e recebimento** (Conta de recebimento, Regras de venda, Regras de incentivo, Carteira digital) |
| Separar configurações pessoais e administrativas | Já estavam separadas: as pessoais (Perfil e segurança, Minhas funções) ficam no menu da conta; as da produtora, no menu lateral, só para o Administrador |
| Evitar terceiro nível | Regra escrita no padrão de interface: grupo e item, nada abaixo |

## 5ª revisão de UX — 29/12/2026

O relatório e as propostas vieram anexados. A revisão manteve a organização dos menus e confirmou como corrigidos o botão da janela, o tablet, o menu ⋮ e a falha do resumo do kit. Os pontos novos foram reproduzidos e medidos depois da correção, no Chromium com toque simulado.

| Item | Encontrado | O que mudou | Depois |
|---|---|---|---|
| UX-044 · Seletor de espetáculo com duas rolagens | A lista abria sempre para baixo, com até 280 px, e passava do fim da janela | A lista calcula o espaço visível entre o campo e os botões da janela (com o teclado do celular aberto, pela `visualViewport`); abre para cima quando há mais espaço acima e, sem espaço para duas linhas, sobe o campo para o alto da janela | Com 1, 15 e 50 opções, em 667×375 e 844×390: a última aparece rolando só a lista, junto do botão de confirmar; seta e Enter escolhem; o 1º Escape fecha a lista e o 2º, a janela |
| UX-026 e UX-027 · Botão do cupom | Começava em "Aplicar a todos os ingressos elegíveis" e, depois de um código errado, a escolha parcial se perdia | O botão diz a quantidade: "Selecione um ingresso" (desativado), "Aplicar a 1 ingresso", "Aplicar a 2 ingressos", "Aplicar aos 5 ingressos". No carrinho e no pagamento, o código errado devolve a escolha marcada e aberta, com "A sua escolha foi mantida. Confira antes de aplicar." e o aviso dos que não aceitam mais cupom | 0, 1, 2 e 5 marcados conferidos; teste automático com 1 de 3 marcado e código inválido. Regras comerciais sem mudança |
| UX-045 · Resumo do kit na espera | O preço antigo ficava na barra até a resposta | "Atualizando…" na barra e no resumo já na digitação; só a resposta dos dados atuais atualiza (a de uma edição anterior é descartada); na falha, "Prévia indisponível" e **Tentar novamente**, sem redigitar | Espera, duas edições rápidas com resposta fora de hora, falha 503 e recuperação conferidas. Achado nas capturas: um "Atualizando…" numa linha nova empurrava o botão Revisar kit entre o apertar e o soltar, e o clique se perdia; o aviso foi para o canto do resumo, e o botão da barra do celular não quebra mais de linha |
| UX-028 · Menu do celular com grupo recolhido | O foco ia para um link escondido e o Escape só valia dentro do menu | Ao abrir, o foco vai à página atual ou, com o grupo recolhido, ao título do grupo; Escape fecha de qualquer ponto e devolve o foco ao botão Menu; com o menu da conta aberto junto, o 1º Escape fecha só o menu da conta | Conferido em 360×800 depois de recarregar com o grupo recolhido |
| UX-041 · Toque perto da borda abre a ajuda | 35 de 52 toques entre 1 e 4 px abaixo da borda de cima abriram o ⓘ, com 7 px entre o botão e o campo: o navegador do celular puxa o toque para o alvo pequeno vizinho. A pseudo-área de toque não influía | O ⓘ sobe 4 px (11 px de folga), sem alongar a página nem encolher a área de toque | 0 de 96 toques em 7 telas, de 1 a 8 px. Falta conferir em aparelho Android e iOS |
| UX-042 · Ajuda do título de Regras de venda | Dois links dentro da dica (papel tooltip) e texto longo | A dica fica com uma frase; os links vão para "Configurações relacionadas", abaixo do título | Nenhuma das 46 ajudas cortada nem sobre o próprio ⓘ em 844×320, 360×320, 740×360 e 360×800 |
| Conta de recebimento longa | — | Com erro, abrem só as seções com erro; conta salva e não conectada abre recolhida (o próximo passo é testar), com Credenciais aberta se o último teste falhou; a seção Cartão de crédito só aparece com o cartão ligado | A 360 px: 1.417 px conectada; 1.897 com erro na chave Pix; tudo aberto cai de 5.249 para 3.272 com o cartão desligado |

| Recomendação | Situação |
|---|---|
| Manter Produtora e equipe, Vendas e recebimento, Clientes e pedidos direto e Configurar evento separado | Mantido, sem novo nível |
| Observar se o produtor procura a política de venda em Vendas e recebimento | Incluído na validação com pessoas |
| Testar em aparelho físico, leitor de tela e homologação | Pendente: não há aparelho nem leitor de tela neste ambiente |

## Próximos testes com usuários

O roteiro completo, com as tarefas de perfis somados, cupom por ingresso e bilheteria, está em [validação com pessoas](validacao-com-pessoas.md).

1. Produtor cria evento, corrige uma pendência pelo checklist e retoma o rascunho.
2. Administrador cadastra um kit com desconto a definir, vê a venda de ingressos bloqueada e define o desconto para liberá-la.
3. Comprador compra o kit e, depois, um ingresso com o cupom.
4. Portaria testa ingresso válido, meia-entrada e QR já usado.

Em cada percurso, observar conclusão sem ajuda, retornos indevidos, erros e se a pessoa entende o próximo passo. Repetir no celular e pelo teclado.
