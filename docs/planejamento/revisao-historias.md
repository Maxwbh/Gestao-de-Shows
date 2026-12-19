# Revisão das HUs: o que falta e o que não deve entrar

Revisão de 04/12/2026 do [índice das HUs](historias/README.md) e do [roadmap](roadmap.md), com comparação ao Sympla e ao Odoo Eventos (documentação oficial). Contexto: uma produtora, Festival Expressar, 2 sessões de 600 lugares, kits antes dos ingressos, sem lote.

## Decidido (usuário, 09/12/2026)

"Aplicar todas", com: boleto **fora do MVP**, perguntas de inscrição **fora do MVP** e **criança até 2 anos não paga**. Aplicado nas HUs, no roadmap e no protótipo:

- **Fora do MVP:** [HU-041](historias/EP05-vitrine-e-descoberta/HU-041-busca-e-filtros.md) e [HU-179](historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) (Release 2), [HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md) boleto (Release 2), [HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) perguntas (Release 2, com pergunta por pedido e reutilizável), [HU-058](historias/EP06-carrinho-checkout-e-pagamento/HU-058-fila-virtual-em-alta-demanda.md) fila virtual (C, Release 3). [HU-011](historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md) virou "Status do evento" (status simples no MVP; kanban na Release 2).
- **Removidas:** HU-044, HU-090, HU-115, HU-037. **Fundidas:** HU-136 na [HU-093](historias/EP10-marketing-e-comunicacao/HU-093-promoters-links-e-cupons.md) (promoters) e HU-065 na [HU-096](historias/EP10-marketing-e-comunicacao/HU-096-pesquisa-e-avaliacao-pos-evento.md) (pesquisa e avaliação). [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) ficou só com consentimentos.
- **Contradições resolvidas:** [HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md) virou "Consulta offline na portaria" (não confirma entrada); [HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md) entrou no MVP; taxa devolvida no arrependimento (depois tirada do produto, 11/12/2026) ([HU-055](historias/EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md), [HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)); meia de idoso fora do máximo ([HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)); 15 min para pagar depois de gerar o Pix ou o link ([HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), 053, 054, 112); no reembolso parcial, o uso do cupom de kit volta se a venda de ingressos ainda estiver aberta ([HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
- **Incluído:** [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md) transferência no MVP, com critérios; [HU-092](historias/EP10-marketing-e-comunicacao/HU-092-mensagem-em-massa-aos-participantes.md) com filtros; aviso aos titulares de kit na abertura da venda de ingressos ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-173](historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md)); [HU-148](historias/EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md) evento visível só por link (C); criança até 2 anos ([HU-030](historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)); [requisitos não funcionais](requisitos-nao-funcionais.md).

As seções abaixo registram a análise como foi feita.

## 1. O que não deve entrar no MVP (ou sobra)

| HU | Hoje | Proposta | Por quê |
|---|---|---|---|
| [HU-041](historias/EP05-vitrine-e-descoberta/HU-041-busca-e-filtros.md) Busca e filtros | M · R1 | S · R2 | Com 1 ou 2 eventos por ano, a página do evento basta. |
| [HU-179](historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) Categorias de evento | M · R1 | S · R2 | Só alimenta a busca. |
| [HU-011](historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md) Estágios (kanban) | M · R1 | Trocar por status simples no R1; kanban em R2 | Pouco valor com 2 eventos. No Odoo os estágios são livres e editáveis. |
| [HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md) Boleto | M · R1 | Decidir | Segura ingressos por até 4 dias úteis; Pix e cartão cobrem quase todos. |
| [HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) Perguntas de inscrição | M · R1 | Decidir | Só entra se a Expressar precisar perguntar algo (ex.: turma do aluno). |
| [HU-058](historias/EP06-carrinho-checkout-e-pagamento/HU-058-fila-virtual-em-alta-demanda.md) Fila virtual | S · R2 | C · R3 | Excesso para 1.200 lugares por ano. |
| HU-044 Página do produtor | S · R2 | Remover | Com uma produtora, a vitrine já é a página do produtor. |

## 2. Duplicadas ou sobrepostas

| HUs | Proposta |
|---|---|
| HU-090 × [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a [HU-135](historias/EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md) (cupons) | HU-090 vira só o conceito do épico ou é removida; os critérios já estão nas [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a 135. Ainda cita "produtor/marketing", perfil fora do MVP. |
| [HU-093](historias/EP10-marketing-e-comunicacao/HU-093-promoters-links-e-cupons.md) × HU-136 (promoter) | Juntar em uma HU (R2). |
| HU-065 × [HU-096](historias/EP10-marketing-e-comunicacao/HU-096-pesquisa-e-avaliacao-pos-evento.md) (avaliação depois do evento) | Juntar em uma HU (R3). |
| [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) × [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) (solicitações LGPD) | [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) fica com consentimentos; o atendimento ao titular fica só na [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md). |
| HU-115 (suporte) | Já coberta pela [HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md); remover. |
| HU-037 (nominal obrigatório) | Já coberta pela [HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md) (nome e e-mail por ingresso); remover. |

## 3. Contradições com decisões já tomadas

1. **[HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md) Check-in offline:** aceita entrada sem conexão e só sinaliza conflito depois. A decisão "ingresso + leitor impede 2 entradas" ([HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md)) só vale online. Proposta: reescrever como contingência (lista baixada só para consulta, sem confirmar entrada) ou remover.
2. **[HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md) Política do evento (R2) × [HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md) Reembolso (R1):** o comprador precisa ver a política antes de comprar. Proposta: [HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md) para R1, junto com a decisão em aberto nº 4 (prazo de cancelamento).
3. **Taxa de conveniência no arrependimento ([HU-055](historias/EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md), [HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)):** a taxa só volta no cancelamento do evento. O Procon-MG multou o Sympla por reter a taxa no arrependimento de 7 dias (notícia de 10/02/2026). Proposta: devolver a taxa em qualquer reembolso do art. 49 do CDC. A Expressar não cobra taxa, mas o sistema permite. **Superado em 11/12/2026:** o produto não cobra taxa de conveniência.
4. **Meia-entrada de idoso ([HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md)):** o máximo de Meias vale para todos os tipos. O limite de 40% da Lei 12.933/2013 não alcança idosos (Estatuto da Pessoa Idosa); o Sympla orienta o mesmo. Proposta: o máximo não bloqueia a meia de idoso.
5. **Prazo para pagar ([HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), [HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)):** a reserva de 5 minutos também expira o Pix e o link do cartão (página do banco). O Pix do Sympla dura 15 minutos. Proposta: separar a reserva do carrinho do prazo de pagamento (ex.: 15 minutos depois de gerar o Pix ou o link).
6. **Reembolso parcial ([HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)):** permite reembolsar um ingresso do pedido; não diz o que acontece com o uso de cupom de kit desse ingresso. O Sympla reembolsa sempre o pedido inteiro. Proposta: o uso volta ao cupom se ele ainda estiver dentro do prazo de vendas; ou só reembolso do pedido inteiro.

## 4. O que falta

| Proposta | Prioridade | Referência |
|---|---|---|
| **Transferência de ingresso ([HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md)) com critérios:** self-service até X horas antes, QR antigo invalidado, quem recebe precisa ter conta; o administrador também transfere. Hoje está em R2 e sem critérios. | M · R1 | Sympla: troca de titularidade ligada por padrão, até 24 h antes |
| **Mensagem em massa ([HU-092](historias/EP10-marketing-e-comunicacao/HU-092-mensagem-em-massa-aos-participantes.md))** com filtro por tipo de ingresso e por quem entrou ou não. | S | Sympla |
| **Pergunta "uma vez por pedido" e pergunta reutilizável** (se a [HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) ficar). | S | Odoo |
| **Evento visível só por link** (ensaio geral, turmas). | C | Odoo |
| **Requisitos não funcionais:** carga na abertura da venda de ingressos (pico dos titulares de kit), disponibilidade no dia do evento, backup e restauração, prazo de guarda dos dados (LGPD), acessibilidade (WCAG 2.1 AA), monitoramento e alertas. Nenhuma HU ou documento cobre. | M · R1 | — |
| **Aviso aos titulares de kit quando a venda de ingressos abre** (e-mail com os códigos e o link). A [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) tem o lembrete de 7 e 1 dia antes do fim; falta o da abertura. | M · R1 | — |
| **Ingresso de criança de colo / menor:** regra de idade e se paga. Comum em festival de escola de dança. | Decidir | — |

## 5. Diferenciais que ficam

- Kits com cupons de N usos, desconto a definir, caixa antecipado e regerar cupom (EP14): nenhuma das duas tem.
- Dinheiro direto na conta da produtora, sem repasse (o Sympla repassa até 3 dias úteis depois do evento).
- Alerta de meia-entrada no check-in ([HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)).

## Fontes

- Sympla: [meia-entrada](https://ajuda.produtor.sympla.com.br/hc/pt-br/articles/15445372359437-Como-crio-um-ingresso-de-meia-entrada), [cancelamento](https://ajuda.sympla.com.br/hc/pt-br/articles/6484108930580-Como-cancelar-sua-compra-na-Sympla), [troca de titularidade](https://ajuda.produtor.sympla.com.br/hc/pt-br/articles/15445953004941-Troca-de-Titularidade-na-Sympla-Como-Fazer), [mensagens aos participantes](https://ajuda.produtor.sympla.com.br/hc/pt-br/articles/15445880245133-Como-Enviar-Mensagens-aos-Participantes), [formas de pagamento](https://ajuda.produtor.sympla.com.br/hc/pt-br/articles/15445280666509-Quais-as-formas-de-pagamento-s%C3%A3o-disponibilizadas-ao-comprador), [repasse](https://ajuda.sympla.com.br/hc/pt-br/articles/204767395-Como-e-quando-receberei-o-repasse-referente-%C3%A0s-vendas-do-meu-evento), [multa do Procon-MG (notícia)](https://tribunademinas.com.br/noticias/economia/10-02-2026/procon-multa-sympla-em-r-210-mil-por-reter-taxa-de-conveniencia-apos-cancelamento.html). As páginas da central de ajuda do Sympla recusaram leitura automática; o conteúdo foi conferido pelos trechos dos resultados de busca.
- Odoo 19: [criar eventos](https://www.odoo.com/documentation/19.0/applications/marketing/events/event_setup/create_events.html), [vários horários](https://www.odoo.com/documentation/19.0/applications/marketing/events/attendee_experience/multi_slots.html), [registration desk](https://www.odoo.com/documentation/19.0/applications/marketing/events/registration_desk.html), [vender ingressos](https://www.odoo.com/documentation/19.0/applications/marketing/events/promote_monetize/sell_tickets.html).
