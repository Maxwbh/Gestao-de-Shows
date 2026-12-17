# Visão do Produto — Gestão de Shows

## 1. Problema

Produtores de shows de pequeno e médio porte dependem de plataformas de terceiros para vender ingressos, pagando taxas por ingresso e com pouco controle sobre dados de clientes, fluxo financeiro e operação do dia do evento (portaria, credenciamento, cortesias).

## 2. Objetivo

Construir o sistema próprio de **uma única produtora**, que cubra o ciclo completo de um show:

1. **Planejar** o evento (datas, local, capacidade, equipe).
2. **Vender** ingressos online (meia-entrada, cupons e kits) com checkout simples.
3. **Operar** o dia do evento (check-in por QR Code, credenciamento, controle de lotação).
4. **Fechar** o evento (financeiro, conciliação, relatórios, pós-evento).

> **Decisão (02/12/2026):** o sistema atende **uma única produtora**, com 2 eventos de 2 sessões e cerca de 400 ingressos vendidos por sessão (porte atualizado pelo usuário em 04/12/2026). O dinheiro das vendas cai **direto na conta bancária da produtora**, pela [Cobranca-API](https://github.com/Maxwbh/cobranca-api). Não há cadastro de várias produtoras, aprovação de organizações nem repasse.

## 2.1 Cliente foco: Escola de Dança Expressar

> **Decisão (03/12/2026):** a M&S do Brasil desenvolve o sistema **focado na Expressar Sete Lagoas**, escola de dança com 40 anos de tradição em Sete Lagoas/MG. A Expressar é a "produtora única" do sistema.

O evento principal é o **festival de fim de ano** da escola. Em 2026 ele se chamou "Festival Expressar — Além da Terra do Nunca", com duas sessões, em 19/12/2026 16:30 e 20/12/2026 16:30, no UNIFEMM (Sete Lagoas/MG). A venda atual é feita pela [Sympla](https://www.sympla.com.br/evento/festival-expressar---alEm-da-terra-do-nunca/3645358).

**Como a Expressar vende hoje**

```mermaid
timeline
    title Calendário típico do festival (D = dia do espetáculo; datas não fixas)
    D-90         : Abre a venda dos kits (alunos e famílias), por cerca de 30 dias
                 : O dinheiro dos kits paga local, iluminação e demais contratações
    D-40 a D-30  : Abre a venda de ingressos
                 : Titulares de kit compram os ingressos com os cupons, junto com o público
    D            : Espetáculo em uma ou mais sessões
```

| Ponto | Decisão do cliente | Onde está |
|---|---|---|
| O que vem no kit | **Kit Expressar** (definição de 03/12/2026): **5 ingressos gratuitos + 10 com X%**: cada kit gera 2 cupons, 100% com 5 usos e X% com 10 usos; cada uso vale 1 ingresso Inteira, em qualquer sessão, em uma ou várias compras. X é definido no cadastro ou informado depois pelo administrador. O cadastro aceita outros kits, com cupons de qualquer valor (R$) ou percentual. Não há troca de cupom por ingresso: o ingresso é comprado na tela de compra com o cupom | [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) |
| Quem compra o kit | Qualquer pessoa com o link e conta de comprador; sem validação de matrícula. Kit e ingresso só se compram logado (04/12/2026) | [HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md) |
| Pagamento do kit | À vista, pelos meios que o administrador aceita para kits, separados dos meios aceitos para ingressos (Pix e cartão em até 12x; boleto na Release 2) | [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md) |
| Compra com o cupom | O titular do kit compra com o cupom **junto com o público**, quando a venda de ingressos abre. Não há reserva de lugares: o público senta em qualquer lugar. O cupom de kit vale só na Inteira. Cada ingresso recebe no máximo um cupom, e o pedido pode ter cupons diferentes em ingressos diferentes, inclusive de kit e promocional (usuário, 09/12/2026). Cupom não usado até o fim das vendas expira (04/12/2026) | [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md) |
| Calendário | **Não é fixo.** O administrador abre e fecha a venda de kits e a venda de ingressos separadamente, manualmente ou por data. A venda de kits vem antes. Padrão comum (editável): kits abrem cerca de 90 dias antes e ficam uns 30 dias abertos; ingressos abrem 30 a 40 dias antes. Exemplo 2026: kits de 20/09/2026 10:00 a 20/10/2026 23:59; ingressos a partir de 10/11/2026 10:00 | [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md), [HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md) |
| Caixa | O dinheiro dos kits financia a produção antes da venda de ingressos. O caixa mostra o valor pago; taxas do banco vêm do extrato, fora do produto (04/12/2026) | [HU-182](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md) |
| Reembolso do kit | Só o kit inteiro e só se nenhum uso dos cupons foi feito, inclusive no cancelamento do evento; sem reembolso parcial (04/12/2026) | [HU-018](historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md), [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) |
| Sessões | O festival pode ter mais de uma sessão | [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) |

**Respostas da Expressar (03/12/2026)**

| Ponto | Resposta | Onde está |
|---|---|---|
| Local | Auditório principal do UNIFEMM, segundo o PDI 2023–2027 do UNIFEMM: **600 lugares**, plateia em rampa e mezanino, palco, camarins, som e projeção, tratamento acústico e acessibilidade completa. O prédio tem cerca de 1.700 m². No sistema, o local tem só nome, endereço e capacidade | [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md) |
| Sessão do cupom do kit | O kit é **do evento**: o cupom vale para qualquer sessão, escolhida na tela de compra | [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) |
| Preços, meia-entrada e cancelamento | Os valores usados no planejamento e no protótipo são **fictícios**. No sistema, tudo é configurado pelo administrador | [HU-030](historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-172](historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md) |
| Antecipação dos recebíveis do cartão | Assunto interno da escola com o banco; **não faz parte do produto** | — |

**Ingresso do festival (decisão de 03/12/2026):** cada sessão tem **1 ingresso do espetáculo**, sem setor e sem lugar marcado: o público senta **em qualquer lugar**. Preços **Inteira** e **Meia-entrada** (fictícios: R$ 80,00 e R$ 40,00) e capacidade de 600 por sessão. **PCD e cadeirantes ficam fora do sistema no MVP:** não há cota, categoria nem setor; a equipe acomoda quem precisa na entrada.

Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.

## 3. Inspirações

| Fonte | O que aproveitar |
|---|---|
| Sympla | Vitrine pública e busca; página do evento; lotes com virada automática; cupons de desconto; taxa de serviço repassável ao comprador; app do organizador com check-in por QR Code/manual e níveis de acesso por colaborador; painel de vendas em tempo real; edição de participante até 24h antes; repasse financeiro ao produtor. |
| Odoo 20 — Eventos | Estágios do evento (kanban: novo → reservado → anunciado → encerrado → cancelado); modelos/tipos de evento; tipos de ingresso com preço, limite e período de venda; perguntas de inscrição por participante ou por pedido; agendamento automático de e-mails/SMS (após inscrição, X dias antes, após o evento); impressão de crachás; status do participante (não confirmado, inscrito, presente, cancelado); **combos de ingresso** (ingresso + produto adicional, ex.: kit lanche, com tributação própria). |

O módulo de Eventos do Odoo 20 é uma referência funcional. A stack está em [arquitetura.md](arquitetura.md): Django + PostgreSQL, aprovado em 03/12/2026.

**Fontes consultadas**

- Sympla — [vitrine e descoberta de eventos](https://www.sympla.com.br/), [janelas de venda](https://ajuda.sympla.com.br/hc/pt-br/articles/204767455) e [check-in online](https://ajuda.produtor.sympla.com.br/hc/pt-br/articles/15445755766925).
- Odoo 20 — [configuração de eventos, tipos de ingresso e combos](https://www.odoo.com/documentation/20.0/applications/marketing/events/event_setup/create_events.html), [venda de ingressos](https://www.odoo.com/documentation/20.0/applications/marketing/events/sell_tickets.html) e [mesa de credenciamento](https://www.odoo.com/documentation/20.0/applications/marketing/events/registration_desk.html).

## 4. Personas

| Persona | Descrição | Objetivo principal |
|---|---|---|
| **Comprador / Participante** | Pessoa que compra e usa o ingresso | Encontrar o show, comprar rápido e entrar sem fila |
| **Família do aluno (titular do kit)** | Aluno da escola ou responsável que compra o kit meses antes e depois compra os ingressos da família com os cupons | Garantir os ingressos cedo e comprá-los com os cupons quando a venda abrir |
| **Produtor (Organizador)** | Dono do evento | Vender mais, controlar receita e operação |
| **Colaborador do Produtor** | Equipe (financeiro, portaria) | Executar sua função com permissão restrita |
| **Operador de Portaria** | Faz check-in no dia | Validar ingressos de forma rápida e segura, inclusive offline |
| **Promoter / Afiliado** | Divulga e vende com link próprio | Acompanhar vendas e comissões |
| **Administrador do sistema** | Pessoa da produtora que configura o sistema | Configurar conta de recebimento, usuários e regras; garantir conformidade |

## 5. Escopo

**Dentro do escopo (MVP + evoluções):** eventos presenciais (shows), ingressos pagos e gratuitos, meia-entrada, cupons, kits de cupons, checkout com Pix e cartão (boleto na Release 2), ingresso digital com QR Code, check-in, painel do produtor, financeiro básico, comunicação por e-mail.

**Fora do escopo inicial:** várias produtoras na mesma instalação (marketplace) e repasse financeiro, eventos online com transmissão, revenda/mercado secundário, ingressos tokenizados, app nativo do comprador (web responsivo no MVP).

## 6. Requisitos legais e não funcionais relevantes

- **Meia-entrada** — Lei 12.933/2013 e Decreto 8.537/2015 (cota mínima de 40% dos ingressos disponíveis para meia-entrada; comprovação na entrada). No sistema, a meia é configurável por evento e ingresso (tipos aceitos, regra de preço, máximo por sessão, que começa vazio, sem limite); abaixo de 40% o sistema só alerta ([HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)).
- **Direito de arrependimento** — CDC, art. 49 (7 dias para compras fora do estabelecimento; regras de prazo em relação à data do evento a definir com o jurídico).
- **LGPD** — consentimento, finalidade, direito de acesso/exclusão de dados do participante.
- **Segurança de pagamento** — não armazenar dados de cartão: o cartão é digitado no link de pagamento do banco (C6), fora do Gestão de Shows; as credenciais do banco ficam na Cobranca-API, e o sistema guarda só o token.
- **Desempenho** — suportar picos de abertura de vendas (fila virtual / reserva temporária de ingressos).
- **Acessibilidade** — WCAG 2.1 AA na vitrine e checkout.
- **Lugares reservados PCD / mobilidade reduzida** — Lei 13.146/2015, art. 44, e Decreto 5.296/2004 (redação do Decreto 9.404/2018). No MVP o ingresso não tem lugar marcado e a acomodação é feita pela equipe na entrada, fora do sistema. A cota no mapa de venda vai com o mapa para a Release 3.

## 7. Glossário

| Termo | Significado |
|---|---|
| Evento | Show com uma ou mais sessões (datas/horários) |
| Sessão | Ocorrência específica do evento em data/hora/local |
| Tipo de ingresso | Categoria vendável (Inteira, Meia). No MVP, 1 ingresso do espetáculo por sessão, sem lugar marcado |
| Kit | Pacote de cupons de desconto do evento, vendido antes da venda de ingressos |
| Cupom de kit | Cupom gerado pela venda do kit, um por item, com quantidade de usos ou ilimitado; cada uso dá desconto (R$ ou %, até 100%) em 1 ingresso Inteira, em qualquer sessão; quem tiver o código usa com a própria conta; usos restantes expiram no fim das vendas |
| Pedido | Compra feita por um comprador, contendo um ou mais ingressos |
| Participante | Titular de um ingresso |
| Check-in | Validação do ingresso na entrada |
| Recebimento | Valor pago pelo comprador, creditado direto na conta bancária da produtora |
