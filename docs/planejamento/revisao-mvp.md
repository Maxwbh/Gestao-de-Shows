# Gestão de Shows
**Um projeto M&S do Brasil**

## Parecer sobre as histórias de usuário

> **Atualizado em 03/12/2026:**
> - Mapa, setores e lugares numerados saíram do MVP; ver branch `release-3-mapa-setores`. O MVP vende 1 ingresso do espetáculo por sessão (Inteira e Meia, em qualquer lugar). As menções a mapa, setores, assentos e cota PCD abaixo são históricas.
> - Não existe resgate de cupom de kit. O cupom de kit é um cupom de desconto (R$ ou %, inclusive 100%, ou a definir) incluído na tela de compra; o ingresso é sempre comprado. Sem lugar numerado, não há reserva de lugares para kits. As menções a "direito de resgate", "ingresso já pago" e "resgate" abaixo são históricas (HU-160 a HU-165, HU-181).

> **Atualizado em 04/12/2026:**
> - As HUs 021 a 029, 059, 073, 166, 170 e 178 não existem mais nesta branch; a HU-165 passou a ser "Comprar ingresso com cupom de kit".
> - A venda de kits vem antes da venda de ingressos, e publicar o evento não exige ingresso cadastrado (HU-012, HU-143, HU-181).
> - Linha P1 de HU-001: comprar kit ou ingresso exige conta de comprador; não há checkout como convidado.
> - Linha P0 de HU-017 a 166: cupons de kit não usados até o fim das vendas expiram, sem reembolso nem crédito; o kit só é reembolsado inteiro e se nenhum cupom foi usado, inclusive no cancelamento do evento.
> - Linha P0 de HU-032, 052 e 029: o cupom de kit vale só na Inteira; o máximo de Meias começa vazio e os 40% são só alerta.
> - O caixa mostra o valor pago (pagos − reembolsos); taxas do banco ficam no extrato, fora do produto.

A branch reúne 121 histórias de usuário. A sequência de construção começa pelo produtor. Mapa, assentos e kits seguem no escopo do MVP, com entregas verificáveis para cada conjunto.

| Prioridade | HUs | Melhoria e critério de aceite proposto |
|---|---|---|
| P0 | HU-010, 012, 140 a 144, 025 e 026 | No assistente, escolher local e configurar setores antes de vincular os ingressos. O cupom simples pode ser salvo na revisão. Se o checklist identificar pendência, abrir diretamente a etapa correspondente e manter os dados. |
| P0 | HU-021 a 023, 029, 030, 031, 050, 166 | Usar um saldo de capacidade por sessão e setor, com unicidade por assento numerado. Venda avulsa, cortesia, kit e resgate consultam o mesmo saldo. Dois pedidos simultâneos pelo último lugar resultam em uma reserva válida. O sistema registra cotas e bloqueios separadamente. |
| P0 | HU-052, 090, 130 a 135 | Tratar cupom promocional como regra de preço. O link preenche o código e a tela mostra estimativa. No checkout, validar elegibilidade, vigência, saldo e total no servidor. Se o desconto mudar, exibir o novo total e pedir confirmação antes de cobrar. |
| P0 | HU-160 a 166 | Tratar cupom de kit como direito individual de resgate, vinculado ao item e à versão do kit vendido. Reservar capacidade de ingresso garantido no pedido do kit e consolidá-la no pagamento. No resgate, converter esse direito em ingresso sem descontar a capacidade duas vezes. Dois resgates simultâneos do mesmo código resultam em uma única emissão. |
| P0 | HU-053, 056, 120 a 122 | Modelar separadamente pedido, pagamento, emissão e entrega. Pix pendente exibe tempo e consulta de status. Pagamento confirmado após liberação da capacidade vai para tratamento financeiro. E-mail com falha mantém o ingresso baixável quando a emissão já foi concluída. |
| P0 | HU-017, 018, 063, 082 e 163 a 166 | Definir cancelamento, adiamento, reembolso e reflexos sobre cupons usados, ingressos emitidos e reserva de vagas. Fechar o destino dos direitos pré-pagos sem resgate e a regra de desconto pendente antes da venda de kits. Registrar versões e valores por item para suportar atendimento e conciliação. |
| P0 | HU-032, 052 e 029 | Validar juridicamente o cálculo e a oferta de meia-entrada, a relação com promoções e as regras de lugares reservados e liberação. O exemplo B06 aplica cupom à meia, enquanto a política ainda está em aberto. Cobrir essas regras com exemplos aprovados antes de automatizar. |
| P1 | HU-001, 051, 059, 066, 114 | Alinhar telas e roadmap sobre login: checkout como convidado está na Release 3. Documentar finalidade de CPF por fluxo e permissões de acesso. Nos wireframes do MVP, exibir ações de releases futuras somente quando anotadas como evolução. |
| P1 | HU-005, 070 a 074, 113 | Separar administrador do sistema, produtor, financeiro e portaria. No check-in, recusar QR de outra sessão, cancelado ou já utilizado e registrar operador e horário. Duas leituras concorrentes devem gerar uma única entrada. |

## Processo operacional proposto

| Ordem de construção | Fluxo | Resultado verificável |
|---|---|---|
| 1 · Produtor | Rascunho → data e local → setor de área livre → ingresso e lote → cupom opcional → prévia e checklist → publicar | Produtor cria um show e uma promoção sem sair do assistente. |
| 2 · Comprador e portaria | Página pública → quantidade e reserva → participantes → total e cupom → gratuito ou Pix → emissão → check-in | Primeira venda ponta a ponta com teste de disputa pela última unidade, confirmação duplicada e falha no e-mail. |
| 4 · Kits | Criar itens e regras → publicar → reservar e pagar kit → gerar direitos → resgatar → emitir → check-in | Fluxos de ingresso já pago e de benefício com complemento usam o mesmo estoque. O segundo valida o pagamento antes da emissão. |

> **Atualizado em 04/12/2026:** a entrega 3 (mapa e assentos) saiu desta revisão e foi para a Release 3. A ordem de construção vigente é (1) evento, (2) cupons, (3) kits e depois comprador e check-in ([roadmap](roadmap.md)). No fluxo 1 não há setor: o ingresso vale para qualquer lugar.

O produtor mantém a prioridade de construção. As entregas 3 e 4 conservam o escopo da Release 1 e dependem da validação das regras de acessibilidade e dos kits. Cartão, estorno e relatórios são homologados conforme a programação da release, após a primeira jornada operável.

## Arquitetura aprovada

> **Atualização (03/12/2026):** aprovado Django + PostgreSQL. A tabela abaixo registra as alternativas avaliadas. Ver [arquitetura.md](arquitetura.md).

**Aplicação própria em monólito modular com Django e PostgreSQL**, interface web responsiva e um processo de tarefas assíncronas. Usar páginas renderizadas no servidor para painel, vitrine e checkout e JavaScript localizado para assistente, mapa e leitura de QR. A API interna do mapa e a integração com o provedor podem evoluir sem criar uma segunda aplicação no MVP.

| Opção | Encaixe no projeto |
|---|---|
| Django + PostgreSQL | Melhor ajuste para um produto comercial com checkout, mapa, kits e identidade próprios. A equipe controla as regras de estoque e de resgate na mesma transação. Exige manter a aplicação, o banco e a operação. |
| Oracle APEX + ORDS | Boa opção para prototipagem ou operação interna quando houver Oracle disponível e a equipe dominar APEX e PL/SQL. Para a experiência pública, avaliar separadamente UX do mapa, custo de operação e integração do checkout. |
| Odoo Eventos | Bom ponto de partida se o negócio também adotar Odoo para vendas, PDV e gestão. A decisão depende de uma prova nos cenários de assento concorrente, reserva garantida de kits e resgate com complemento. |

**Divisão do sistema.** Produtora e permissões, eventos e catálogo, capacidade e reservas, preços e cupons, pedidos e pagamentos, direitos de kit, emissão e portaria. PostgreSQL é a fonte de verdade para capacidade, pedidos e resgates. Reservas carregam prazo, ajustes de capacidade usam transações e bloqueios ou atualização condicional, e restrições impedem dupla ocupação e dupla emissão. O sistema atende uma única produtora (decisão de 02/12/2026), então não há isolamento entre produtores.

**Integrações.** Começar com um provedor de pagamento e um serviço de e-mail. Persistir eventos recebidos e chaves de idempotência. Registrar tarefas de emissão e entrega na mesma transação que confirma o pedido e executá-las com tentativas controladas. Medir reservas expiradas, confirmações atrasadas, falhas de emissão e divergências de conciliação. Confirmar no sandbox suporte a vencimento do Pix, estorno, eventos duplicados e acesso a extrato antes de escolher o provedor.

## Identidade M&S do Brasil

Assinatura do produto: **Gestão de Shows · um projeto M&S do Brasil**. Aplicar a assinatura no README, no cabeçalho ou rodapé do painel e no rodapé da vitrine pública. Usar o arquivo oficial do logotipo e os padrões homologados de cores e tipografia quando disponíveis para o protótipo visual. A referência acessível para a assinatura institucional foi o README de Gestão de Contratos. O nome do produto permanece visível no checkout, e o organizador do evento deve aparecer identificado separadamente.

## Referências

- [M&S do Brasil](https://msbrasil.inf.br/) e [Gestão de Contratos, referência de assinatura](https://github.com/Maxwbh/Gestao-Contrato/blob/docs/readme-msbrasil/README.md).
- [Django: transações](https://docs.djangoproject.com/en/5.2/topics/db/transactions/) e [Oracle: arquitetura APEX e ORDS](https://docs.oracle.com/en/database/oracle/apex/22.2/htmig/about-apex-architecture.html).
- [Odoo Eventos 20: venda de ingressos](https://www.odoo.com/documentation/20.0/applications/marketing/events/sell_tickets.html) e [credenciamento](https://www.odoo.com/documentation/20.0/applications/marketing/events/registration_desk.html).
- [Decreto 8.537/2015](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/decreto/d8537.htm) e [Decreto 9.404/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/decreto/d9404.htm), referências para validação jurídica.
