# Roadmap Sugerido

Proposta inicial de releases, para validação com o time e os stakeholders.

## Release 1 — MVP: vender e validar ingressos

**Tecnologia:** Django + PostgreSQL + API REST. Stack aprovada em 03/12/2026. Ver [arquitetura](arquitetura.md).

**Ordem de construção — 1º o administrador:** (1) criar o evento com o ingresso do espetáculo, (2) criar os cupons, (3) venda de kits. Só depois a jornada do comprador (vitrine, checkout, compra com cupom de kit) e o check-in. Detalhes em "Prioridade 1 — Jornada do administrador" nas HUs.

Objetivo: um produtor consegue publicar um show, vender ingressos online e fazer o check-in.

**Cliente foco: Escola de Dança Expressar (decisão de 03/12/2026).** O MVP precisa rodar o festival de fim de ano da escola ([visão do produto](visao-do-produto.md#21-cliente-foco-escola-de-dança-expressar)):

- A venda de kits e a venda de ingressos abrem e fecham separadamente, manualmente ou por data ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md), [HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md)). A de kits vem antes.
- Padrão comum (editável): kits abrem cerca de 90 dias antes, por uns 30 dias; o dinheiro paga a produção ([HU-182](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md)). Ingressos abrem 30 a 40 dias antes; os titulares de kit compram com os cupons, junto com o público.
- Publicar o evento não exige ingresso cadastrado ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)).
- Porte: 2 eventos, cada um com 2 sessões, com cerca de 400 ingressos vendidos por sessão ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
- Comprar kit ou ingresso exige conta de comprador ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)); não há compra como convidado.
- O carrossel de imagens ([HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)) entrou no MVP em 04/12/2026.
- Na jornada do comprador, a compra do kit vem primeiro, porque é a primeira coisa que a escola vende; depois, a compra de ingressos, com ou sem cupom de kit.

| Épico | HUs |
|---|---|
| EP01 Contas e Permissões | [HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md), [HU-003](historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md), [HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md), [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) |
| EP02 Eventos | [HU-010](historias/EP02-gestao-de-eventos/HU-010-criar-evento.md), [HU-011](historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md), [HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), [HU-018, HU-019](historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md), [HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md), [HU-141](historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md), [HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md), [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md), [HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md), [HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md), [HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md) |
| EP03 Local do evento | [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md) |
| EP04 Ingressos | [HU-030](historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-035](historias/EP04-ingressos/HU-035-cortesias.md) |
| EP05 Vitrine | [HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md), [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md) |
| EP06 Checkout | [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), [HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md), [HU-052](historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md), [HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md), [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md) |
| EP07 Participante | [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md), [HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md), [HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md) |
| EP08 Check-in | [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md), [HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md), [HU-075](historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md) (contagem básica por sessão) |
| EP09 Financeiro | [HU-080](historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), [HU-081](historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md), [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) |
| EP10 Marketing | [HU-091](historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md), [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), [HU-131](historias/EP10-marketing-e-comunicacao/HU-131-tipos-de-desconto.md), [HU-132](historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md), [HU-134](historias/EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md), [HU-135](historias/EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md) |
| EP11 Relatórios | [HU-100](historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md), [HU-101](historias/EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md) |
| EP12 Admin/LGPD | [HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md), [HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md), [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) |
| EP13 Confirmação, emissão e entrega | [HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md), [HU-121](historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md), [HU-122](historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md) |
| EP14 Kits de ingressos | [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md), [HU-167](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md), [HU-197](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md), [HU-182](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md), [HU-183](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md) |
| EP15 Cadastros da administração | [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md), [HU-172](historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md), [HU-173](historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md), [HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md), [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md), [HU-177](historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md), [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) |

**Primeira entrega de ponta a ponta:** criar um show pelo assistente ([HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md)), configurar o ingresso (Inteira e, se o evento tiver, Meia) ([HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)), criar um cupom na revisão ([HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)), publicar e abrir a venda de ingressos ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). Pelo link do evento, aplicar o cupom no checkout ([HU-052](historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md)), confirmar pedido gratuito ou pagamento Pix, emitir o QR Code e validar a entrada. Testar disputa pela última unidade, confirmação repetida e reprocessamento de entrega antes do piloto.

**Ingresso no MVP (decisão de 03/12/2026):** cada sessão tem **1 ingresso do espetáculo**, sem setor e sem lugar marcado; o público senta **em qualquer lugar**. Preços Inteira e Meia-entrada; a meia é configurável por evento: tipos, regra de preço e máximo por sessão, que começa vazio ([HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)). Capacidade por sessão (ex.: 600 no UNIFEMM). PCD e cadeirantes ficam fora do sistema: a equipe acomoda quem precisa na entrada.

## Release 2 — Operação profissional

**Custos, resultado e preço** (usuário, 31/12/2026): [HU-198](historias/EP09-financeiro-e-recebimentos/HU-198-custos-do-evento.md) custos do evento por fonte (kit, ingressos, patrocínio), [HU-199](historias/EP09-financeiro-e-recebimentos/HU-199-resultado-do-evento.md) resultado do evento por fonte e [HU-200](historias/EP09-financeiro-e-recebimentos/HU-200-simulador-de-preco.md) simulador de preço do ingresso e do kit. Só administração; nada vai para telas públicas.

[HU-133](historias/EP10-marketing-e-comunicacao/HU-133-geracao-de-cupons-em-massa.md), [HU-137](historias/EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md), [HU-013](historias/EP02-gestao-de-eventos/HU-013-modelos-de-evento.md), [HU-014](historias/EP02-gestao-de-eventos/HU-014-duplicar-evento.md), [HU-034](historias/EP04-ingressos/HU-034-ingresso-oculto-com-codigo.md), [HU-061](historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md), [HU-075](historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md) (portões e painel completo), [HU-077](historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md), [HU-083](historias/EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md), [HU-084](historias/EP09-financeiro-e-recebimentos/HU-084-chargeback.md), [HU-085](historias/EP09-financeiro-e-recebimentos/HU-085-vendas-presenciais.md), [HU-103](historias/EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md)

## Release 3 — Mapa e diferenciais

**Release 3: mapa do espaço, setores e lugares numerados** — material na branch `release-3-mapa-setores` (HUs, protótipo e wireframes).

[HU-045](historias/EP05-vitrine-e-descoberta/HU-045-adicionar-ao-calendario.md), [HU-064](historias/EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md), [HU-116](historias/EP12-administracao-do-sistema-e-lgpd/HU-116-fale-com-o-produtor.md), [HU-148](historias/EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md)

## Versão futura (sem previsão de lançamento)

Decisão do usuário (21/12/2026): o que não é essencial para o funcionamento do sistema fica para uma versão futura, sem previsão de lançamento.

- **Desejáveis (C):** [HU-038](historias/EP04-ingressos/HU-038-lista-de-espera.md), [HU-039](historias/EP04-ingressos/HU-039-pacotes-multi-sessao.md), [HU-058](historias/EP06-carrinho-checkout-e-pagamento/HU-058-fila-virtual-em-alta-demanda.md), [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md), [HU-076](historias/EP08-check-in-e-credenciamento/HU-076-impressao-de-cracha-pulseira.md), [HU-086](historias/EP09-financeiro-e-recebimentos/HU-086-emissao-de-documentos-fiscais.md), [HU-095](historias/EP10-marketing-e-comunicacao/HU-095-notificacoes-por-whatsapp-sms.md), [HU-096](historias/EP10-marketing-e-comunicacao/HU-096-pesquisa-e-avaliacao-pos-evento.md), [HU-104](historias/EP11-relatorios-e-paineis/HU-104-relatorio-consolidado-da-produtora.md).
- **Importantes (S) que não interferem no funcionamento:** [HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md), [HU-041](historias/EP05-vitrine-e-descoberta/HU-041-busca-e-filtros.md), [HU-043](historias/EP05-vitrine-e-descoberta/HU-043-compartilhar-evento.md), [HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md), [HU-092](historias/EP10-marketing-e-comunicacao/HU-092-mensagem-em-massa-aos-participantes.md), [HU-093](historias/EP10-marketing-e-comunicacao/HU-093-promoters-links-e-cupons.md), [HU-094](historias/EP10-marketing-e-comunicacao/HU-094-pixel-e-utm.md), [HU-102](historias/EP11-relatorios-e-paineis/HU-102-relatorio-de-origem-das-vendas.md), [HU-146](historias/EP02-gestao-de-eventos/HU-146-criacao-de-evento-pelo-celular.md), [HU-179](historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md), [HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md), [HU-006](historias/EP01-contas-e-permissoes/HU-006-autenticacao-em-dois-fatores.md).
- **Essenciais que ficam na versão atual** (usuário, 21/12/2026): [HU-085](historias/EP09-financeiro-e-recebimentos/HU-085-vendas-presenciais.md), [HU-083](historias/EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md) e [HU-084](historias/EP09-financeiro-e-recebimentos/HU-084-chargeback.md).
- **LGPD** (usuário, 21/12/2026): [HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md), [HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md), [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) e [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) também ficam para o futuro; não montar agora.

**Com isso, o desenvolvimento da versão atual está concluído** (21/12/2026). O que falta para ir à produção não é desenvolvimento do produto: as decisões em aberto abaixo são configuração (banco, convênio, hospedagem, e-mail, monitor) e a homologação é técnica, sem código novo ([roteiro de homologação](homologacao.md)).

## Futuro (sem release definida)

- ~~**Incentivo à cultura**~~ Feito em 21/12/2026 ([HU-190](historias/EP16-incentivo-a-cultura/HU-190-regras-de-incentivo.md) a [HU-196](historias/EP16-incentivo-a-cultura/HU-196-acoes-formativas-e-lista-de-presenca.md); [pesquisa](incentivo-a-cultura.md)): regras de cada lei como configuração, já com a Lei Rouanet, evento incentivado, plano por cotas, cortesias para entidades, borderô por sessão, relatório de democratização e ações formativas.
- **Anonimização dos dados pessoais** (usuário, 09/12/2026; faz parte da LGPD, na versão futura): "Excluir minha conta" e a anonimização de nome, e-mail, celular e CPF ([HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md)). No MVP, o comprador baixa os dados; pedidos de exclusão são registrados na [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) e tratados fora do sistema.

## Carrosséis: avaliação e recomendação (30/12/2026)

Pedido do usuário: identificar o que fica melhor para os dois carrosséis do sistema. Só avaliação, sem mudança no código. Referências consideradas: biblioteca própria (o que já existe), CSS nativo com JavaScript leve, bibliotecas de carrossel em JavaScript puro e os sites avaliados na mesma data (transitions.dev tem um padrão `carousel`, sem licença declarada para as peças gratuitas; React Bits exige React, que o sistema não usa).

### 1. Imagens do evento na página pública ([HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md))

Como está: trilho com `scroll-snap` em CSS, uma imagem por vez em 2:1, setas e pontos feitos com links `#foto-N`, sem JavaScript.

| Ponto | Situação hoje |
|---|---|
| Funciona sem JavaScript e desliza no celular | Sim |
| Setas e pontos | Links `#foto-N`: o navegador rola a página até a imagem e cada clique entra no histórico (o Voltar passa pelas fotos) |
| Ponto da imagem atual | Não marcado: todos os pontos têm a mesma cor |
| Teclado (← →) | Só pelo Tab nas setas |
| Carregamento | Todas as imagens carregam de uma vez, mesmo as que não aparecem |
| Troca automática (opcional na [HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)) | Não existe |

| Opção | Avaliação |
|---|---|
| A. Manter como está | Simples, mas com os problemas acima |
| **B. Manter o `scroll-snap` e somar JavaScript leve (recomendada)** | Setas e pontos viram botões que deslizam o trilho, sem mexer na URL nem no histórico; o ponto atual fica marcado (`aria-current`); ← → no carrossel; `loading="lazy"` a partir da 2ª imagem; sem JavaScript, continua como hoje. Segue o padrão das microinterações (CSS e JS próprios, "reduzir movimento") |
| C. Biblioteca de carrossel em JavaScript puro | Resolve tudo, mas soma uma dependência para no máximo 10 imagens; não compensa |
| D. React Bits ou peças do transitions.dev | Fora: exigem React ou não têm licença declarada; servem só de referência visual |

Troca automática: **não recomendada**. Atrapalha quem lê, exige botão de pausa (acessibilidade) e, na página de compra, tira a atenção do botão de ingressos. Se for pedida, só com pausa visível e desligada para "reduzir movimento".

### 2. Participantes por evento ([HU-059](historias/EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md))

Como está: com 2 ou mais eventos no pedido, mostra um evento por vez (setas, pontos, teclado, deslizar no cartão do evento), "Evento 1 de 2" e "3/5 preenchidos"; sem JavaScript, os eventos ficam um abaixo do outro.

| Opção | Avaliação |
|---|---|
| A. Manter o carrossel | Já funciona e tem progresso; mas os pontos não dizem o nome do evento nem quantos faltam em cada um, e esconder um formulário atrás de deslizar é pouco evidente |
| **B. Trocar os pontos por abas com o nome do evento e o progresso (recomendada)** | Mesmo comportamento (um evento por vez, setas, deslizar), mas cada aba mostra o nome curto e "2/3" ou ✓; quem preenche vê na hora qual evento falta. Sem JavaScript, igual a hoje |
| C. Um abaixo do outro, com seções recolhíveis | Bom para 2 eventos; com 3 ou mais, a página fica longa no celular |
| D. Etapas (evento 1 → evento 2 → pagamento) | Mais clara para muitos eventos, mas soma telas e envios; não compensa para o porte atual (2 eventos) |

Também para os dois: uma transição curta ao trocar (deslizar 150–250 ms, só `transform` e `opacity`), já coberta pela proteção de "reduzir movimento".

**Situação:** aprovado e implementado em 30/12/2026 (opção B nos dois). No celular, as setas dos participantes saem e as abas dividem a largura.

**Revisão do usuário (30/12/2026):** o carrossel serve para promover o evento, deve mostrar todas as imagens e a página deve ser mais atual. Decisões: destaque grande com miniaturas de todas as imagens; troca automática **com pausa** (substitui o "não recomendada" acima), parada com o mouse em cima, com o foco ou com a aba escondida, e desligada para "reduzir movimento"; tela cheia ao clicar; página do evento inteira com visual novo. Referência escolhida entre os sites avaliados: o Carousel do transitions.dev (deslize com curva suave, arraste, item ativo destacado), reescrito no sistema porque não declara licença; o React Bits ficou de fora por exigir React.

**Kit e evento em páginas separadas (usuário, 30/12/2026):** "KIT é uma venda. Evento é outra. Os dois não existem na mesma página." A venda de kits tem página própria (`/e/<evento>/kits/`) e cartão próprio na vitrine; a página do evento não menciona kits; sem data e local, o evento não tem página e o link leva à venda dos kits.

**Venda de kits em `/VendaKit` (usuário, 30/12/2026):** endereço independente do evento, numa página com todos os kits à venda; cada evento é um bloco com as suas imagens, data e local (a página continua dizendo de qual evento são os cupons). `/e/<evento>/kits/` redireciona para o bloco do evento; evento só por link entra com `?evento=<endereço>`. Depois, "a página de venda de kit está poluída de informações": ficaram à vista só nome, preço, economia, cupons, situação e `Comprar kit`; "Como funciona?" e os "Detalhes" de cada kit (uso dos cupons, reserva de lugar, descrição) ficam recolhidos; galeria mais baixa e contato numa linha. Por fim, "são 2 vitrines independentes: Kits e Eventos (Ingressos)": `/` só com eventos, `/VendaKit/` só com kits, `Eventos` e `Kits` no topo; a HU-168 deixou de existir ("não existe venda de kit no evento") e os critérios ainda válidos foram para a [HU-197](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md).

## Decisões em aberto

São configuração, sem desenvolvimento no produto (usuário, 21/12/2026).

1. Escolher a hospedagem da Cobranca-API. ~~Hospedagem da aplicação.~~ Decidido em 19/12/2026: VPS com Docker, erros no Sentry ([deploy](../../deploy/README.md)). ~~Worker (Celery ou Django-Q).~~ Decidido em 09/12/2026: Celery com Redis ([plano de implementação](plano-de-implementacao.md)).
2. Confirmar o banco único (C6 recomendado, por ser o único com cartão), o convênio, as taxas reais do contrato C6, a tarifa do Pix e o fluxo de estorno do cartão.
3. ~~Cobrar ou não taxa de conveniência do comprador.~~ Decidido: o produto não cobra taxa de conveniência (usuário, 11/12/2026).
4. Política de cancelamento (prazo mínimo antes do evento) — validar com jurídico.
5. ~~Check-in: PWA web ou app nativo.~~ Resolvido na implementação: check-in pela web no celular da portaria, por QR Code ou busca ([HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md)); a consulta offline ([HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md)) ficou para a versão futura.
6. Testar no sandbox do C6 o link com parcelas fixas e `juros_por=loja`.
7. ~~Destino dos cupons de 100% não usados até o fim das vendas.~~ Decidido em 04/12/2026: expiram, sem reembolso nem crédito ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).
8. ~~Alterações depois de vendas: troca de local e redução de capacidade.~~ Decidido em 04/12/2026: o sistema mostra aviso (importante, se a capacidade ficar abaixo dos ingressos comprados) e o administrador trata fora do sistema ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
