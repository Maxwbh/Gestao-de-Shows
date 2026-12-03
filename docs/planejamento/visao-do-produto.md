# Visão do Produto — Gestão de Shows

## 1. Problema

Produtores de shows de pequeno e médio porte dependem de plataformas de terceiros para vender ingressos, pagando taxas por ingresso e com pouco controle sobre dados de clientes, fluxo financeiro e operação do dia do evento (portaria, credenciamento, cortesias).

## 2. Objetivo

Construir o sistema próprio de **uma única produtora**, que cubra o ciclo completo de um show:

1. **Planejar** o evento (datas, local, setores, capacidade, equipe).
2. **Vender** ingressos online (lotes, meia-entrada, cupons, combos) com checkout simples.
3. **Operar** o dia do evento (check-in por QR Code, credenciamento, controle de lotação).
4. **Fechar** o evento (financeiro, conciliação, relatórios, pós-evento).

> **Decisão (02/12/2026):** o sistema atende **uma única produtora**, com cerca de 2 eventos por ano e 400 pessoas por evento. O dinheiro das vendas cai **direto na conta bancária da produtora**, pela [Cobranca-API](https://github.com/Maxwbh/cobranca-api). Não há cadastro de várias produtoras, aprovação de organizações nem repasse.

## 2.1 Cliente foco: Escola de Dança Expressar

> **Decisão (03/12/2026):** a M&S do Brasil desenvolve o sistema **focado na Expressar Sete Lagoas**, escola de dança com 40 anos de tradição em Sete Lagoas/MG. A Expressar é a "produtora única" do sistema.

O evento principal é o **festival de fim de ano** da escola. Em 2026 ele se chamou "Festival Expressar — Além da Terra do Nunca", com duas sessões, em 19 e 20/12/2026 às 16h30, no UNIFEMM (Sete Lagoas/MG). A venda atual é feita pela [Sympla](https://www.sympla.com.br/evento/festival-expressar---alEm-da-terra-do-nunca/3645358).

**Como a Expressar vende hoje**

```mermaid
timeline
    title Calendário típico do festival (D = dia do espetáculo; datas não fixas)
    D-120 a D-90 : Abre a venda dos kits (alunos e famílias)
                 : O dinheiro dos kits paga local, iluminação e demais contratações
    D-60         : Abre a venda de ingressos
                 : Titulares de kit compram os ingressos com os cupons, junto com o público
    D            : Espetáculo em uma ou mais sessões
```

| Ponto | Decisão do cliente | Onde está |
|---|---|---|
| O que vem no kit | **Kit Expressar** (definição de 03/12/2026): **5 ingressos gratuitos** (cupons de 100%) **+ 10 cupons de X%**, em qualquer setor e qualquer sessão. X é definido no cadastro ou informado depois pelo administrador. O cadastro aceita outros kits, com cupons de qualquer valor (R$) ou percentual. Não há troca de cupom por ingresso: o ingresso é comprado na tela de compra com o cupom | HU-160, HU-161, HU-162, HU-165 |
| Quem compra o kit | Qualquer pessoa com o link; sem validação de matrícula | HU-163, HU-168 |
| Pagamento do kit | À vista: Pix ou cartão em até 12x, como o ingresso | HU-053, HU-054, HU-163 |
| Escolha do lugar | O titular do kit compra com o cupom **junto com o público**, quando a venda de ingressos abre. Reserva de lugares para kits só em setor de lugares numerados; no festival (área livre) não há reserva | HU-165, HU-166, HU-181 |
| Calendário | **Não é fixo.** O administrador abre e fecha a venda de kits e a venda de ingressos separadamente, manualmente ou por data. O normal é kits 90 a 120 dias antes e ingressos cerca de 60 dias antes | HU-181, HU-147 |
| Caixa | O dinheiro dos kits financia a produção antes da venda de ingressos | HU-182 |
| Sessões | O festival pode ter mais de uma sessão | HU-015 |

**Respostas da Expressar (03/12/2026)**

| Ponto | Resposta | Onde está |
|---|---|---|
| Local | Auditório principal do UNIFEMM, segundo o PDI 2023–2027 do UNIFEMM: **600 lugares**, plateia em rampa e mezanino, palco, camarins, som e projeção, tratamento acústico e acessibilidade completa, com **12 lugares PCD**. O prédio tem cerca de 1.700 m² | HU-020, HU-025, HU-029 |
| Sessão do cupom do kit | O kit é **do evento**: o cupom vale para qualquer sessão, escolhida na tela de compra | HU-015, HU-165 |
| Preços, meia-entrada e cancelamento | Os valores usados no planejamento e no protótipo são **fictícios**. No sistema, tudo é configurado pelo administrador | HU-030, HU-032, HU-172 |
| Antecipação dos recebíveis do cartão | Assunto interno da escola com o banco; **não faz parte do produto** | — |

**Mapa do festival (03/12/2026):** **sem lugares numerados**: todos os setores são área livre. O UNIFEMM tem **12 lugares PCD** (mobilidade reduzida) e **20 espaços para cadeirantes**, o que cobre a cota da HU-029 para 600 lugares (12 + 12 exigidos). O protótipo usa Plateia, Mezanino, PCD e Cadeirantes; a divisão entre Plateia e Mezanino é fictícia.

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
| **Família do aluno (titular do kit)** | Aluno da escola ou responsável que compra o kit meses antes e depois compra os ingressos da família com os cupons | Garantir os ingressos cedo e escolher bons lugares quando a venda abrir |
| **Produtor (Organizador)** | Dono do evento | Vender mais, controlar receita e operação |
| **Colaborador do Produtor** | Equipe (financeiro, marketing, portaria) | Executar sua função com permissão restrita |
| **Operador de Portaria** | Faz check-in no dia | Validar ingressos de forma rápida e segura, inclusive offline |
| **Promoter / Afiliado** | Divulga e vende com link próprio | Acompanhar vendas e comissões |
| **Administrador do sistema** | Pessoa da produtora que configura o sistema | Configurar conta de recebimento, usuários e regras; garantir conformidade |

## 5. Escopo

**Dentro do escopo (MVP + evoluções):** eventos presenciais (shows), ingressos pagos e gratuitos, lotes, meia-entrada, cupons, checkout com PIX e cartão, ingresso digital com QR Code, check-in, painel do produtor, financeiro básico, comunicação por e-mail.

**Fora do escopo inicial:** várias produtoras na mesma instalação (marketplace) e repasse financeiro, eventos online com transmissão, revenda/mercado secundário, ingressos tokenizados, app nativo do comprador (web responsivo no MVP).

## 6. Requisitos legais e não funcionais relevantes

- **Meia-entrada** — Lei 12.933/2013 e Decreto 8.537/2015 (cota mínima de 40% dos ingressos disponíveis para meia-entrada; comprovação na entrada).
- **Direito de arrependimento** — CDC, art. 49 (7 dias para compras fora do estabelecimento; regras de prazo em relação à data do evento a definir com o jurídico).
- **LGPD** — consentimento, finalidade, direito de acesso/exclusão de dados do participante.
- **Segurança de pagamento** — não armazenar dados de cartão (uso de gateway com tokenização / PCI DSS).
- **Desempenho** — suportar picos de abertura de vendas (fila virtual / reserva temporária de ingressos).
- **Acessibilidade** — WCAG 2.1 AA na vitrine e checkout.
- **Lugares reservados PCD / mobilidade reduzida** — Lei 13.146/2015, art. 44, e Decreto 5.296/2004, arts. 23, 23-A e 23-B (redação do Decreto 9.404/2018): cota de espaços para cadeira de rodas e assentos reservados por lotação, 50% para pessoa obesa, acompanhante ao lado, reserva até 24 h (ou 72 h) antes do evento e identificação no mapa de venda. Detalhes na HU-029.

## 7. Glossário

| Termo | Significado |
|---|---|
| Evento | Show com uma ou mais sessões (datas/horários) |
| Sessão | Ocorrência específica do evento em data/hora/local |
| Setor | Área desenhada no mapa do espaço (ex.: VIP, Central, Lateral, plateia), com capacidade própria e uma categoria de ingresso |
| Tipo de ingresso | Categoria vendável (Inteira, Meia, VIP, Combo) vinculada a um setor |
| Lote | Faixa de preço/quantidade/período de um tipo de ingresso |
| Pedido | Compra feita por um comprador, contendo um ou mais ingressos |
| Participante | Titular de um ingresso |
| Check-in | Validação do ingresso na entrada |
| Recebimento | Valor pago pelo comprador, creditado direto na conta bancária da produtora |
