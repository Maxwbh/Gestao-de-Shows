# Revisão: HUs × protótipo × fluxos

Situação em 04/12/2026 das HUs do MVP (Release 1) contra o [protótipo](../../prototipo/README.md) e o [fluxo de telas](fluxo-de-telas.md). O mapa menu × telas × HUs está nas [histórias de usuário](historias/README.md#mapa-da-administração-menu--telas--hus).

## 1. Resumo

- **Administrador e portaria:** todas as HUs do MVP têm tela no protótipo (assistente T01–T07, painel E01–E06, kits K01–K03, cupons C01–C04, cadastros A01, A02 e A04, configurações S01–S08, financeiro F01–F03, relatórios R01, portaria P01–P03).
- **Comprador:** eventos (B01), kits e compra com cupom (K04–K07), Meus ingressos (B08) e Ingresso para entrada (B09) têm protótipo. Login, página do evento completa e checkout pago estão só em wireframe (fluxo de telas).
- **Inconsistências da revisão anterior (C1 a C15):** todas fechadas, resolvidas, decididas ou retiradas.

## 2. Matriz HU × tela (MVP)

Códigos de tela do [protótipo](../../prototipo/README.md); **W** = só wireframe no fluxo de telas.

| Épico | HU | Tela |
|---|---|---|
| EP01 | [HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md) Cadastro de comprador | W · fluxo de telas (login antes do pagamento) |
|  | [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md) Login e recuperação de senha | W |
|  | [HU-003](historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md) Dados da produtora | S01 |
|  | [HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md) Equipe: convite e usuários | S06 |
|  | [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md) Perfis de acesso | S07 |
|  | [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) Conta de recebimento e meios de pagamento | S02 |
| EP02 | [HU-010](historias/EP02-gestao-de-eventos/HU-010-criar-evento.md) Criar evento | T02 · T03 · T04 · T05 |
|  | [HU-011](historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md) Estágios do evento (kanban) | T01 |
|  | [HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md) Publicar evento | T05 · T07 |
|  | [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) Múltiplas sessões | T03 |
|  | [HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) Perguntas de inscrição (Release 2) | E04 |
|  | [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md) Adiar evento | E05 |
|  | [HU-018](historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md) Cancelar evento | E05 (cancelar) |
|  | [HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) Assistente de criação em etapas | T02 · T03 · T04 · T05 |
|  | [HU-141](historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md) Salvamento automático de rascunho | T02 |
|  | [HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md) Pré-visualização da página do evento | T06 |
|  | [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md) Checklist de publicação | T05 |
|  | [HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md) Criação rápida de ingressos | T04 |
|  | [HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md) Imagens do evento (carrossel) e capa | T02 |
|  | [HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md) Agendar publicação e abertura de vendas | T05 · E01 (datas agendadas) |
| EP03 | [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md) Cadastro de locais | A01 · T03 |
| EP04 | [HU-030](historias/EP04-ingressos/HU-030-tipos-de-ingresso.md) Tipos de ingresso | T04-lista |
|  | [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md) Meia-entrada | A02 |
|  | [HU-035](historias/EP04-ingressos/HU-035-cortesias.md) Cortesias | E03 |
| EP05 | [HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md) Página inicial / vitrine | B01 |
|  | [HU-041](historias/EP05-vitrine-e-descoberta/HU-041-busca-e-filtros.md) Busca e filtros | W · B01 |
|  | [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md) Página do evento | W · B02 · prévia T06 |
| EP06 | [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) Reserva temporária no carrinho | S03 |
|  | [HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md) Dados dos participantes | W · B05 |
|  | [HU-052](historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md) Aplicar cupom | K06 (cupom de kit) · W · B06 |
|  | [HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md) Pagamento via PIX | S02 |
|  | [HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md) Pagamento com cartão de crédito | S02 · K07 |
|  | [HU-055](historias/EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md) Taxa de conveniência (fora do produto, 11/12/2026) | — |
|  | [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md) Confirmação do pedido e envio do ingresso | B09 · K06-confirmado |
|  | [HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md) Pagamento via boleto (Release 2) | S02 |
| EP07 | [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md) Meus ingressos | B08 |
|  | [HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md) Solicitar cancelamento/reembolso | W |
|  | [HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md) Exportar/excluir meus dados | S08 (pedido do titular) |
| EP08 | [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md) Check-in por QR Code | P01 |
|  | [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md) Check-in manual | P03 |
|  | [HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md) Alerta de meia-entrada | P02 |
| EP09 | [HU-080](historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md) Painel financeiro do evento | F01 |
|  | [HU-081](historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md) Recebimentos na conta da produtora | F01 |
|  | [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) Gestão de reembolsos | F02 |
| EP10 | HU-090 Cupons de desconto (removida em 09/12/2026; ver [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a 135) | C01 · C02 |
|  | [HU-091](historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md) Comunicações automáticas agendadas | S05 (modelos) |
|  | [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) Criação rápida de cupom | C02 · C04 |
|  | [HU-131](historias/EP10-marketing-e-comunicacao/HU-131-tipos-de-desconto.md) Tipos de desconto | C02 |
|  | [HU-132](historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md) Regras de uso do cupom | C03 |
|  | [HU-134](historias/EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md) Link com cupom aplicado | C04 |
|  | [HU-135](historias/EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md) Gerenciar cupons (pausar, duplicar, editar) | C01 |
| EP11 | [HU-100](historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md) Painel do evento (vendas em tempo real) | E01 |
|  | [HU-101](historias/EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md) Lista de participantes | E02 · R01 |
| EP12 | [HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md) Regras de venda | S03 |
|  | [HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md) Trilha de auditoria | S08 |
|  | [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) Gestão de consentimentos (LGPD) | S08 |
| EP13 | [HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md) Confirmar pedido gratuito | K06-gratuito |
|  | [HU-121](historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md) Confirmar pagamentos de forma consistente | W · B07 |
|  | [HU-122](historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md) Recuperar falhas de emissão e entrega | B08 (e-mail com falha, Emitindo ingresso) |
| EP14 | [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) Cadastrar kit | K02 |
|  | [HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md) Regras de desconto e validade por item do kit | K02 |
|  | [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md) Desconto a definir | K03 |
|  | [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md) Vender ou emitir o kit | K04 |
|  | [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) Cupons do kit | K05 |
|  | [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) Comprar ingresso com cupom de kit | K06 |
|  | [HU-167](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md) Painel de kits | K01 · E01 |
|  | [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md) Venda de kits (/VendaKit) | K04 |
|  | [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md) Abrir e fechar a venda de kits e de ingressos | E01 |
|  | [HU-182](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md) Caixa antecipado dos kits | F01 · E01 |
| EP15 | [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md) Tipos de entrada e regras de meia-entrada | A02 |
|  | [HU-172](historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md) Políticas e textos legais | S04 |
|  | [HU-173](historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md) Modelos de e-mail | S05 |
|  | [HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md) Clientes e pedidos | A04 |
|  | [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) Equipe da portaria por evento | E06 |
|  | [HU-177](historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md) Regras gerais dos cadastros | A01, A02 e A04 (regras comuns) |
|  | [HU-179](historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) Manter categorias de evento (Release 2) | A07 (só em administracao.html) |
|  | [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) Acompanhar solicitações de privacidade | S08 |

## 3. Telas que faltam no protótipo

Lado do comprador, nesta ordem:
1. Cadastro de comprador e login ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)).
2. Página do evento completa: descrição, local, sessões e kits juntos ([HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md), [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md)).
3. Checkout pago sem cupom: Pix e cartão para ingresso avulso ([HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) a [HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)).
4. Cancelamento e reembolso pelo comprador ([HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)).

## 4. Não alterar (decisões do usuário)

| Tema | Decisão |
|---|---|
| Compra | Kit e ingresso exigem conta de comprador; não há convidado; o CPF vem da conta ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)) |
| Reserva | 5 min, configurável ([HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)) |
| Cartão | Link do banco pela Cobranca-API; parcelas e "sem juros até" configuráveis ([HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md), [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)) |
| Meios de pagamento | Configurados separadamente para kits e para ingressos ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)) |
| Taxa de conveniência | Fora do produto: o produto não cobra taxa (usuário, 11/12/2026; [HU-055](historias/EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md)) |
| Check-in offline | Versão futura ([HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md)) |
| Local | Exemplo UNIFEMM, 600 lugares por sessão, sem setores; cadastro de local completo ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) |
| Porte | 2 eventos de 2 sessões, cerca de 400 ingressos vendidos por sessão |
| Cupom de kit | Só na Inteira; com outro cupom ou na Meia: "Cupom não disponível para esta compra" ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)) |
| Cortesia | Via cupom de 100% (aparece também em Cupons) ou via kit sem cobrança para a conta do comprador, contado como kit vendido; situação "Enviado" até a compra; todos listados em Cupons; sem limite separado ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md)) |
| Limite por CPF | Não há ([HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)) |
| Combo | Não há ([HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md) trata só da meia-entrada) |
| Patrocinador e parceiros | Não há |
