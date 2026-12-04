# Revisão: HUs × protótipo × fluxos

> **Atualizado em 03/12/2026:** mapa, setores e lugares numerados saíram do MVP; ver branch `release-3-mapa-setores`. O MVP vende 1 ingresso do espetáculo por sessão (Inteira e Meia, em qualquer lugar); PCD e cadeirantes ficam fora do sistema. As HUs do antigo EP03 (exceto HU-020) e as HUs 073, 166, 170 e 178 foram excluídas desta branch, e as telas T03b, T03c, A05 e A06 saíram do protótipo. As menções a mapa, setores, assentos, cota PCD e reserva para kits abaixo são históricas.

> **Atualização 03/12/2026 — administração.** As HUs da administração foram revisadas, e o novo épico EP15 (Cadastros da administração, HU-170 a HU-177) foi criado junto com a HU-007 (Conta de recebimento). Também foram criadas as telas que faltavam:
> - Configurações S01–S08
> - Cadastros A01–A05
> - Financeiro F01–F03
> - Painel do evento E01–E06
> - Relatórios R01
> - Portaria P01–P03
>
> Status das inconsistências:
> - **Resolvidas:** C7 (menu único e "Criar kit") e C8 (seletor de evento nos kits).
> - **C2:** resolvida no assistente e nos kits; ainda falta nos wireframes B02/B06.
> - **C5:** resolvida no assistente e nos cupons. As categorias agora vêm do cadastro HU-170.
> - **C11:** resolvida no texto da portaria.
> - **Continuam abertas (lado do comprador):** C1, C3, C4, C9, C10, C12, C14 e C15.
>
> **Atualização 03/12/2026 — decisões do Maxwell:**
> - A taxa de conveniência é configurada no cadastro da produtora: R$, % ou não cobrar.
> - Na conta de recebimento ficam os meios de pagamento aceitos (Pix, Cartão, Boleto) e o cartão em até 12x: de 1x a 6x sem juros, de 7x a 12x com juros. A HU-054 foi reescrita para usar o link do C6, o que resolve a C1.
> - A reserva passou a 5 min, configurável (C3 resolvida).
> - A identidade M&S v0.7 foi aprovada.
>
> **Boleto (decidido):** os lugares ficam reservados até o vencimento (1 dia útil) mais a compensação (até 3 dias úteis), e o boleto só é aceito até 7 dias antes do evento (HU-057).
>
> **Revalidação da administração (03/12/2026).** Reli as HUs e as telas lado a lado e corrigi:
> - **Eventos de exemplo coerentes:** Show Banda Y publicado (275/450), Festival de Verão 2027 em rascunho e Festival de Verão 2026 realizado.
> - **Termos antigos:** "Pista/Camarote" e "taxa de serviço" foram trocados nas HUs, nos wireframes do administrador e no glossário.
> - **Lacunas preenchidas:**
>   - modelos de e-mail "Boleto emitido" e "Desconto do kit definido";
>   - complemento e observações no cadastro do local.
>
> **Atualizado em 03/12/2026 — cupons de kit:** não existe resgate nem troca de cupom por ingresso. O ingresso é sempre comprado na tela de compra, com o cupom do kit incluído (qualquer valor em R$ ou %, inclusive 100%, ou a definir). Reserva de lugares para kits só existe em setor de lugares numerados; em área livre (todo o Festival Expressar) não há reserva. As menções a "resgate" e "reservado para kits" abaixo são registro da revisão anterior (HU-160 a HU-166).
>
> O mapa menu × telas × HUs está nas [histórias de usuário](historias-de-usuario.md#mapa-da-administração-menu--telas--hus).

> **Atualizado em 04/12/2026:**
> - **Telas:** os cadastros são A01–A04 (A05 e A06 saíram; A07 Categorias existe só em `administracao.html`). As categorias de evento vêm da HU-179, porque a HU-170 foi excluída. A maior parte dos itens do administrador e da portaria marcados ✗ na seção 2 ganhou tela (S01–S08, E01–E06, F01–F03, R01, P01–P03); os achados 1 a 5 da seção 3 estão resolvidos. O lado do comprador continua só em wireframe, exceto kits e compra com cupom (K04–K07).
> - **Assistente:** 4 etapas (Básico, Data e local, Ingresso, Revisar e publicar), sem etapa de mapa. A ordem de construção vigente é (1) evento, (2) cupons, (3) kits.
> - **Publicação:** não exige ingresso. O checklist tem dois grupos: "Para publicar" (nome e categoria, imagem, sessões e local; bloqueia a publicação) e "Para abrir as vendas" (conta de recebimento, ao menos 1 kit, ao menos 1 ingresso; não bloqueia a publicação) (HU-012, HU-143). A venda de kits vem antes da venda de ingressos (HU-181).
> - **Cartão:** o máximo de parcelas (1–12) e o "sem juros até" (0–12) são configuráveis em S02; o padrão do protótipo é até 12x, sem juros até 6x.
> - **Comprador:** comprar kit ou ingresso exige conta de comprador; a HU-059 (convidado) saiu do produto (HU-001).
> - **Inconsistências da seção 5:** todas fechadas. Resolvidas: C1, C2 (B02 e B06 dizem que a taxa só aparece quando configurada), C3, C5, C7, C8, C10 (B07 marca "Adicionar à carteira" como Release 3), C11, C13 e C15 (o fluxo 3.1 do fluxo de telas tem o caminho do kit). Decididas: C4, C9 e C14 (nota da seção 5). Retiradas: C6 e C12.
> - **Decisões da seção 7:** todas fechadas. A 1: não há checkout como convidado. A 2: reserva de 5 min, configurável. A 3: check-in offline na Release 2. A 4 perdeu o objeto: o exemplo passou a ser o UNIFEMM, 600 lugares por sessão, sem setores.

Revisão de 03/12/2026 das HUs do MVP (Release 1) contra o [protótipo](../../prototipo/README.md) e o [fluxo de telas](fluxo-de-telas.md), com os fluxos do administrador e do comprador revisados.

## 1. Resumo

- **Bem coberto:** criação de evento (assistente, rascunho, prévia, checklist, lotes), mapa do local e assentos com cota PCD, cupons e kits (administrador e comprador).
- **Sem nenhuma tela (nem protótipo, nem wireframe):** configuração da produtora e conta de recebimento, equipe e perfis, painel do evento, participantes e cortesias, financeiro, adiar/cancelar evento e **todo o check-in**.
- **Só em wireframe:** vitrine, página do evento, checkout (dados, pagamento, confirmação). O protótipo do comprador cobre apenas kits e escolha de assento.
- **15 inconsistências** entre HUs, protótipo, fluxos e decisões recentes (seção 5). As mais importantes: cartão por formulário próprio × link do banco, taxa de serviço × decisão "sem taxa", categorias "Pista/Camarote" × mapa "VIP/Central/Lateral", e conta obrigatória para comprar.

## 2. Matriz HU × tela (MVP)

✓ coberto · ◐ parcial · W só wireframe · ✗ sem tela

| Épico | HU | Situação | Onde / o que falta |
|---|---|---|---|
| EP01 | HU-001 Cadastro de comprador | ✗ | Sem tela; ver C4 (conta obrigatória) |
| | HU-002 Login | ✗ | |
| | HU-003 Produtora e conta de recebimento | ✗ | Checklist do assistente aponta "Configurar agora", mas a tela não existe |
| | HU-004 Convite de colaboradores | ◐ | Só o atalho "Convidar equipe" em T07 |
| | HU-005 Perfis de acesso | ✗ | |
| EP02 | HU-010, 140, 141, 142, 143, 144 | ✓ | Assistente (T02–T05), prévia, checklist, gerar lotes |
| | HU-011 Estágios | ✓ | Colunas em "Meus eventos" |
| | HU-012 Publicar | ✓ | Revisão + T07 |
| | HU-016 Perguntas de inscrição | ◐ | Só o link "Mais opções" |
| | HU-017 Adiar · HU-018 Cancelar | ✗ | |
| EP03 | HU-020 Cadastro de locais | ◐ | Botão "+ Novo local" sem formulário |
| EP04 | HU-030 Tipos de ingresso · HU-031 Lotes | ◐ | Ingressos sem a coluna Categoria/Setor |
| | HU-032 Meia-entrada | ◐ | Só o texto dos 40% |
| | HU-035 Cortesias | ✗ | |
| EP05 | HU-040, 041 Vitrine e busca | W | B01 |
| | HU-042 Página do evento | W | B02 + prévia; o protótipo não junta ingressos, mapa e kits numa página |
| EP06 | HU-050, 051, 053, 056 | W | B05–B07 |
| | HU-052 Cupom | W/✓ | Wireframe; compra com cupom de kit no protótipo (antes chamada "resgate") |
| | HU-054 Cartão | W | Wireframe contradiz a arquitetura (C1) |
| | HU-055 Taxa | ◐ | Assistente e wireframes contradizem a decisão (C2) |
| EP07 | HU-060 Meus ingressos · HU-063 Cancelamento · HU-066 Dados | ✗ | Só existe "Meus kits" |
| EP08 | HU-070 QR · HU-071 Manual · HU-074 Alertas | ✗ | Nenhuma tela de portaria |
| EP09 | HU-080, 081, 082 | ✗ | Só o item "Financeiro" no menu |
| EP10 | HU-090, 130, 131, 132, 134, 135 | ✓ | Tela de cupons e cupom no assistente |
| | HU-091 Comunicações automáticas | ✗ | |
| EP11 | HU-100 Dashboard · HU-101 Participantes | ✗ | "Painel do evento" em "Meus eventos" não leva a nada |
| EP12 | HU-112, 113, 114 | ✗ | |
| EP13 | HU-120, 121, 122 | W | B07 |
| EP14 | HU-160, 161, 162, 164, 165, 167, 168 | ✓ | Kits (administrador e comprador) |
| | HU-163 Vender o kit | ◐ | Compra sem os dados do titular (C9) |

## 3. Fluxo do administrador (revisado)

A ordem de **construção** continua 1-evento, 2-cupons, 3-espaços, 4-kits. Na **tela**, porém, o mapa vem antes dos ingressos, porque as categorias do mapa alimentam ingressos, cupons e kits.

```mermaid
flowchart TD
  subgraph CFG["0 · Configuração inicial (uma vez)"]
    C1["Dados da produtora e conta de recebimento<br/>+ Testar conexão (HU-003, HU-112)"]:::falta
    C2["Equipe e perfis (HU-004, HU-005)"]:::falta
  end
  subgraph EVT["1 · Criar o evento (assistente)"]
    E1["Básico (HU-010)"]
    E2["Data e local (HU-020)"]
    E3["3 · Mapa do local: setores, tipo,<br/>categoria, cota PCD (HU-025, 026, 029)"]
    E4["Ingressos por categoria + lotes + meia<br/>(HU-030, 031, 032, 144)"]
    E5["Revisão: 2 · cupom de lançamento (HU-130)<br/>checklist, prévia (HU-142, 143)"]
  end
  subgraph KIT["4 · Kits"]
    K1["Cadastro de kits por evento<br/>(HU-160, 161, 166)"]
  end
  subgraph OPE["Durante as vendas"]
    O1["Painel do evento: vendas por setor,<br/>cupons, kits (HU-100, 167)"]:::falta
    O2["Definir desconto pendente (HU-162)"]
    O3["Participantes e cortesias (HU-101, 035)"]:::falta
    O4["Adiar ou cancelar (HU-017, 018)"]:::falta
  end
  subgraph DIA["Dia do evento"]
    D1["Check-in por QR e manual<br/>(HU-070, 071, 074)"]:::falta
  end
  subgraph POS["Depois do evento"]
    P1["Financeiro, recebimentos e reembolsos<br/>(HU-080, 081, 082)"]:::falta
    P2["Relatórios (HU-101, 103)"]:::falta
  end
  C1 --> E1
  C2 -.-> D1
  E1 --> E2 -->|"separar por área?"| E3 --> E4 --> E5
  E2 -->|"setor único"| E4
  E5 -->|"Publicar"| PUB["T07 · Evento no ar"]
  PUB --> K1
  PUB --> O1
  K1 --> O1
  O1 --> O2
  O1 --> O3
  O1 --> O4
  O1 --> D1 --> P1 --> P2
  classDef falta stroke:#B42318,stroke-width:2px,stroke-dasharray:4 3
```

Caixas com borda tracejada vermelha: **sem tela** no protótipo.

**Achados do fluxo do administrador**
1. Não existe o passo 0. Sem a conta de recebimento configurada, o checklist bloqueia a publicação, mas não há onde resolver.
2. Kits ficam fora do caminho do evento: a tela de kits não tem seletor de evento e "Próximos passos" (T07) não oferece "Criar kit".
3. Depois de publicar, o administrador não tem para onde ir: não há painel do evento, lista de participantes, cortesias, adiar/cancelar nem financeiro.
4. O dia do evento não tem nenhuma tela.
5. A navegação muda entre as telas: "Meus eventos" tem Relatórios e não tem Kits; "Cupons" não tem Kits nem Relatórios; "Kits" não tem Relatórios. Proposta de menu único: **Eventos · Cupons · Kits · Financeiro · Relatórios · Configurações**.

## 4. Fluxo do comprador (revisado)

Três caminhos que se encontram no mesmo checkout: ingresso avulso, compra de kit e compra de ingresso com cupom de kit (atualizado em 03/12/2026: antes "resgate"; o caminho C é a tela de compra normal com o cupom incluído).

```mermaid
flowchart TD
  IN["Link compartilhado (com ou sem ?cupom=)<br/>ou vitrine (HU-040)"] --> PG["Página do evento: ingressos por setor,<br/>mapa e Kits e pacotes (HU-042, 028, 168)"]
  PG -->|"A · ingresso avulso"| SET{"Tipo do setor"}
  SET -->|"área livre"| QTD["Quantidade por tipo<br/>(inteira, meia)"]
  SET -->|"numerado"| LUG["Escolher lugares (HU-023)"]
  PG -->|"B · comprar kit"| KT["Kit escolhido"]
  CUP["C · recebi um cupom de kit"] --> PG
  PG -->|"C · com cupom de kit"| RES["Tela de compra com o cupom incluído:<br/>desconto em R$ ou %, 1 ingresso por cupom (HU-165)"]
  QTD --> RSV["Reserva temporária (HU-050)"]
  LUG --> RSV
  RES --> RSV
  RSV --> ID["Identificação: e-mail e CPF<br/>(convidado ou login) — ver C4"]
  KT --> ID
  ID --> DAD["Dados dos participantes ou do titular do kit<br/>(HU-051, 163)"]
  DAD --> TOT{"Total do pedido"}
  TOT -->|"R$ 0,00 (cupom de 100%)"| OK
  TOT -->|"desconto a definir"| AV["Aviso: compra sem desconto<br/>(HU-162)"]
  AV -->|"compra assim mesmo"| PAY
  AV -->|"esperar"| PG
  TOT -->|"valor a pagar"| PAY["Pagamento: Pix com QR ou<br/>link de cartão do banco (C6)"]
  PAY -->|"aviso de pagamento da Cobranca-API"| OK["Pedido confirmado<br/>(HU-056, 120, 121)"]
  RSV -.->|"tempo esgotado"| EXP["Lugares liberados;<br/>cobrança cancelada"]
  EXP --> PG
  OK -->|"ingressos"| MI["Meus ingressos (HU-060)<br/>cancelar (HU-063)"]:::falta
  OK -->|"kit"| MK["Meus kits: cupons para distribuir (HU-164)"]
  MK --> CUP
  MI --> CHK["Check-in na portaria"]
  classDef falta stroke:#B42318,stroke-width:2px,stroke-dasharray:4 3
```

**Achados do fluxo do comprador**
1. O fluxo 4.1 do documento de telas não tem os caminhos de kit; eles estão só na seção 5. Proposta: usar o fluxo acima como único.
2. Compra de kit vai direto ao pagamento, sem dados do titular, que é quem recebe os cupons por e-mail (C9).
3. Conta obrigatória para comprar (HU-001) com convidado só na Release 3 (HU-059). Para 400 pessoas, 2 vezes por ano, criar conta é atrito sem retorno (C4).
4. Cartão aparece como formulário próprio com 3DS; na arquitetura o cartão é um link do banco (C1). O comprador sai do site, paga no banco e volta para uma página de retorno.
5. "Meus ingressos" e o cancelamento não têm tela; só "Meus kits" existe.
6. Cupom comum e cupom de kit não acumulam (HU-164), mas o checkout não diz o que acontece se a pessoa tentar usar os dois (C14).

> Atualizado em 04/12/2026: achado 2 decidido: o titular do kit compra logado, e os dados vêm da conta (HU-163). Achado 3 decidido: comprar kit ou ingresso exige conta de comprador; a HU-059 (convidado) saiu do produto (HU-001). Achado 6 decidido: a mensagem é "Cupom não disponível para esta compra", também para cupom de kit na Meia (HU-164, HU-165). O fluxo 3.1 do [fluxo de telas](fluxo-de-telas.md) passou a ter login antes do pagamento e o caminho do kit.

## 5. Inconsistências e correções propostas

| # | Onde | Problema | Correção proposta |
|---|---|---|---|
| C1 | HU-054, B06 | Cartão "tokenizado, 3DS, antifraude" na tela | Reescrever HU-054: link de pagamento do banco (C6) pela Cobranca-API, página de retorno, link cancelado quando a reserva expira, parcelas definidas no link |
| C2 | HU-055, assistente (etapa Ingressos), B02, B06 | "Taxa de serviço paga pelo comprador/absorvida" e taxa somada no total | Trocar por "Taxa de conveniência: não cobrar (padrão) / cobrar"; sem taxa, nada de taxa nas telas do comprador |
| C3 | HU-050 e fluxo (15 min) × arquitetura (10 min) | Tempo de reserva diferente | Alinhar em 15 min configurável; Pix expira junto com a reserva |
| C4 | HU-001, HU-059, B05 | Conta obrigatória no MVP; convidado só na R3, mas o fluxo já oferece | Levar HU-059 (convidado) para o MVP; "Meus ingressos" por link enviado ao e-mail |
| C5 | Assistente (modelos "Pista + Camarote"), Cupons ("Pista — Inteira", "Camarote") × mapa (VIP, Central, Lateral, PCD) | Categorias diferentes em cada tela | Ingressos, cupons e kits usam as categorias do mapa do evento |
| C7 | Menus de todas as telas do administrador | Itens diferentes em cada tela | Menu único: Eventos · Cupons · Kits · Financeiro · Relatórios · Configurações; "Criar kit" nos próximos passos do T07 |
| C8 | Tela de kits | Sem evento selecionado | Seletor de evento no topo (o kit pertence a um evento, HU-160) |
| C9 | Compra do kit (comprador) | Sem dados do titular | Nome, CPF e e-mail do titular antes do pagamento |
| C10 | B07 | "Adicionar à carteira" é HU-064 (Release 3) | Tirar do wireframe do MVP |
| C11 | HU-072 (offline, Release 2) × arquitetura (PWA offline como base) | Escopo diferente | MVP com check-in online (HU-070/071) e lista impressa de reserva; offline na Release 2 |
| C13 | Protótipo (local com 2.000 lugares) | Porte real é ~400 pessoas | Ajustar os números de exemplo para ~400 (opcional) |
| C14 | B06 | Cupom comum + cupom de kit | Mensagem: "O cupom de kit não acumula com outros cupons" e manter só o de kit |
| C15 | Fluxo 4.1 | Sem os caminhos de kit | Substituir pelo fluxo da seção 4 |

> Atualizado em 04/12/2026: C4 decidida ao contrário da proposta: conta obrigatória para comprar kit e ingresso; a HU-059 saiu do produto. C9 resolvida: os dados do titular vêm da conta. C14 decidida: "Cupom não disponível para esta compra", e o cupom de kit não é aplicado. C13: o porte real é 2 eventos de 2 sessões, com cerca de 400 ingressos vendidos por sessão; o exemplo do UNIFEMM (600 lugares por sessão) continua. C6 e C12 foram retiradas desta tabela; tratavam só do mapa e da HU-166 (Release 3).

## 6. Telas que faltam no protótipo (ordem sugerida)

**Administrador**
1. Configurações: dados da produtora, conta de recebimento com "Testar conexão", equipe e perfis (HU-003, 004, 005, 112).
2. Painel do evento: vendas por setor e categoria, cupons, kits, reservado para kits, atalhos (HU-100, 167).
3. Participantes e cortesias (HU-101, 035).
4. Adiar ou cancelar evento (HU-017, 018).
5. Financeiro: recebimentos, reembolsos (HU-080, 081, 082).

**Portaria**
6. Leitura de QR (verde/vermelho), busca manual e alertas de meia (HU-070, 071, 074).

**Comprador**
7. Página do evento completa: ingressos por setor + mapa + kits (HU-042, 028, 168).
8. Checkout: identificação, participantes, pagamento Pix e link de cartão, confirmação (HU-050 a 056, 120).
9. Meus ingressos e cancelamento (HU-060, 063).

## 7. Decisões necessárias

1. Checkout como convidado no MVP (C4)?
2. Tempo de reserva: 15 min configurável (C3)?
3. Check-in offline fica para a Release 2 (C11)?
4. Incluir "Setor Norte" no mapa de exemplo e ajustar o porte para ~400 pessoas (C6, C13)?

> Atualizado em 04/12/2026: as quatro decisões estão fechadas (ver nota no início).
