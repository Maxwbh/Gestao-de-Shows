# Fluxo de Telas — Criação de Evento, Cupom, Compra e Kits

Wireframes de baixa fidelidade para orientar UX e desenvolvimento. Cobrem as HUs **HU-140 a HU-147** (criação de evento), **HU-130 a HU-137** (cupons), a jornada de compra do comprador (HU-040 a HU-060) e os kits (EP14).
No MVP cada sessão tem **1 ingresso do espetáculo** (Inteira ou Meia), sem setor e sem lugar marcado: o público senta em qualquer lugar. Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.
Protótipo navegável: https://claude.ai/artifact/D22ZqddA3Fducb6osScVBQ (privado; compartilhar pelo menu Share).
Legenda dos wireframes: `[Botão]`, `( ) opção`, `[x] marcado`, `[____]` campo, `▾` lista suspensa, `⓵` etapa.

---

## 1. Criação de evento

### 1.1 Fluxo

```mermaid
flowchart TD
    E0["T01 · Lista de eventos"] -->|"Criar evento"| E1["T02 · ⓵ Básico"]
    E1 -->|Próximo| E2["T03 · ⓶ Data e local"]
    E2 -->|"Novo local"| E2a["T03a · Novo local (modal)"]
    E2a -->|Salvar| E2
    E2 -->|Próximo| E3["T04 · ⓷ Ingresso"]
    E3 -->|"Gerar lotes"| E3a["T04a · Gerador de lotes (modal)"]
    E3a -->|Confirmar| E3
    E3 -->|Próximo| E4["T05 · ⓸ Revisar e publicar"]
    E4 -->|"Pré-visualizar"| E5["T06 · Pré-visualização"]
    E5 -->|Fechar| E4
    E4 -->|"Criar cupom (opcional)"| C2["C02 · Cupom rápido (painel lateral)"]
    C2 -->|"Salvar ou fechar"| E4
    E4 -->|"Item pendente no checklist"| FIX{"Ir para a etapa<br/>com pendência"}
    FIX --> E1 & E2 & E3
    E4 -->|"Publicar agora"| E6["T07 · Evento publicado"]
    E4 -->|"Agendar publicação"| E6b["T07 · Publicação agendada"]
    E6 -->|"Criar cupom"| C2
    E6 -->|"Ver evento"| E7["Painel do evento"]

    E1 -.->|"salvamento automático (HU-141)"| D[("Rascunho")]
    E2 -.-> D
    E3 -.-> D
    E0 -->|"Abrir rascunho"| RES{"Continua da última<br/>etapa preenchida"}
    RES --> E1 & E2 & E3 & E4
```

Regras gerais do assistente:
- Barra de etapas sempre visível; clicar em uma etapa já visitada leva até ela.
- "Salvo às HH:MM" no topo após cada salvamento automático.
- `[Pré-visualizar]` disponível em todas as etapas (HU-142).
- "Mais opções" recolhido por padrão em todas as etapas.
- No celular (≥ 360 px), as etapas viram uma coluna e os botões ficam fixos no rodapé (HU-146).

### T01 · Lista de eventos

```
┌──────────────────────────────────────────────────────────────────┐
│ Gestão de Shows                                  Produtora X     │
├──────────────────────────────────────────────────────────────────┤
│ Meus eventos                                     [+ Criar evento]│
│ [Buscar evento______]  Estágio: Todos ▾                          │
│                                                                  │
│ ┌ Rascunho ────────┐ ┌ Publicado ───────┐ ┌ Realizado ───────┐   │
│ │ Show Banda Y     │ │ Festival Z       │ │ Show W           │   │
│ │ Etapa 2 de 4     │ │ 12/03 · 340/800  │ │ 10/01 · Esgotado │   │
│ │ [Continuar]      │ │ [Painel]         │ │ [Relatório]      │   │
│ └──────────────────┘ └──────────────────┘ └──────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```
- Sem eventos: estado vazio com ilustração e `[Criar meu primeiro evento]`.

### T02 · ⓵ Básico

```
┌──────────────────────────────────────────────────────────────────┐
│ ← Sair     Novo evento                        Salvo às 14:32     │
│ ⓵ Básico ── ⓶ Data e local ── ⓷ Ingresso ─── ⓸ Revisar           │
├──────────────────────────────────────────────────────────────────┤
│ Nome do evento *                                                 │
│ [Show Banda Y — Turnê 2027_____________________________]         │
│                                                                  │
│ Categoria *              Classificação etária                    │
│ [Show / Música ▾]        [Livre ▾]                               │
│                                                                  │
│ Imagem de capa                                                   │
│ ┌──────────────────────────────────────────┐                     │
│ │  Arraste a imagem aqui ou [Selecionar]   │  JPG/PNG/WebP 5 MB  │
│ └──────────────────────────────────────────┘                     │
│                                                                  │
│ Descrição                                                        │
│ [B I • Link] ___________________________________________         │
│                                                                  │
│ ▸ Mais opções (visibilidade, política, perguntas de inscrição)   │
├──────────────────────────────────────────────────────────────────┤
│                            [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- Ao enviar a capa, abre o recorte com prévia em vitrine, página e redes sociais (HU-145).
- Só o **nome** é obrigatório para criar o rascunho; categoria é cobrada no checklist.

### T03 · ⓶ Data e local

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ Básico ✓ ── ⓶ Data e local ── ⓷ Ingresso ─── ⓸ Revisar         │
├──────────────────────────────────────────────────────────────────┤
│ Início *                       Término *                         │
│ [15/03/2027] [21:00]           [16/03/2027] [02:00]              │
│ Fuso: [America/Sao_Paulo ▾]                                      │
│                                                                  │
│ Local *                                                          │
│ [Buscar local cadastrado______________ ▾]   ou  [+ Novo local]   │
│ ┌──────────────────────────────────────────┐                     │
│ │ Arena Centro · Rua A, 100 — BH/MG        │  [foto]             │
│ │ Capacidade: 2.000                        │                     │
│ └──────────────────────────────────────────┘                     │
│                                                                  │
│ Capacidade por sessão *                                          │
│ [2.000]  (até a capacidade do local)                             │
│ Sem setor nem lugar marcado: o público senta em qualquer lugar.  │
│ ▸ Mais opções (várias sessões)                                   │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- **T03a · Novo local (modal):** nome, CEP (preenche o endereço), número, capacidade → `[Salvar]` retorna com o local selecionado.
- O local tem só nome, endereço e capacidade. A capacidade de cada sessão não passa da capacidade do local.
- Erro no campo: "O término deve ser depois do início".

### T04 · ⓷ Ingresso

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ ✓ ── ⓶ ✓ ── ⓷ Ingresso ─── ⓸ Revisar                           │
├──────────────────────────────────────────────────────────────────┤
│ Comece por um modelo:                                            │
│ [Gratuito] [Inteira + Meia] [Lotes progressivos]                 │
│                                                                  │
│ ┌ Ingressos ──────────────────────────────────────────────────┐  │
│ │ ⋮⋮ Inteira       1º lote     R$  80,00  1.200 un   [✎][⧉][🗑]│  │
│ │ ⋮⋮ Meia-entrada  1º lote     R$  40,00    800 un   [✎][⧉][🗑]│  │
│ └─────────────────────────────────────────────────────────────┘  │
│ [+ Adicionar ingresso]   [Gerar lotes]                           │
│                                                                  │
│ Taxa de conveniência: (•) Não cobrar (padrão)  ( ) Cobrar        │
│ ⚠ Meia-entrada: 40% dos ingressos (mínimo legal: 40%) ✓          │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```

**Adicionar ingresso (formulário em linha):**
```
│ Nome [Inteira__________]  Preço [R$ 80,00]                       │
│ Quantidade [1.200] [x] Criar também a Meia-entrada (R$ 40,00)    │
│ ▸ Mais opções (mín./máx. por pedido, período de venda, oculto)   │
│                                         [Cancelar] [Salvar]      │
```
- Não há campo de setor: Inteira e Meia consomem a mesma capacidade da sessão, e o público senta em qualquer lugar.
- PCD e cadeirantes ficam fora do sistema no MVP: a equipe acomoda quem precisa na entrada.

**T04a · Gerador de lotes (modal, HU-144):**
```
┌ Gerar lotes ─────────────────────────────────────────────┐
│ Ingresso base [Inteira ▾]                                │
│ Nº de lotes [3]  Qtd. por lote [100]                     │
│ Preço inicial [R$ 80,00]  Aumento [20] (•) %  ( ) R$     │
│ Virada: [x] ao esgotar  [ ] em data: [__/__]             │
│ Prévia:                                                  │
│   1º lote  R$  80,00  100 un                             │
│   2º lote  R$  96,00  100 un                             │
│   3º lote  R$ 115,20  100 un                             │
│                              [Cancelar] [Criar 3 lotes]  │
└──────────────────────────────────────────────────────────┘
```

### T05 · ⓸ Revisar e publicar

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ ✓ ── ⓶ ✓ ── ⓷ ✓ ── ⓸ Revisar e publicar                         │
├──────────────────────────────────────────────────────────────────┤
│ Resumo                                    Checklist (HU-143)     │
│ ┌──────────────────────────────┐          Obrigatórios           │
│ │ [capa] Show Banda Y          │          ✓ Nome e categoria     │
│ │ 15/03/2027 21:00 · Arena     │          ✓ Data e local         │
│ │ 1 sessão · 2.000 lugares     │          ✓ Capacidade da sessão │
│ │ 2 ingressos · 500 un         │          ✓ Ao menos 1 ingresso  │
│ │ R$ 50,00 a R$ 100,00         │          ✗ Conta de recebimento │
│ │ [Editar básico] [Editar data]│            → [Cadastrar agora]  │
│ │ [Editar ingressos]           │          Recomendados           │
│ └──────────────────────────────┘          ! Descrição curta      │
│                                             → [Ir para Básico]   │
│ Promoção (opcional)                                              │
│ [+ Criar cupom de lançamento]                                    │
│                                                                  │
│ Publicação: (•) Agora  ( ) Agendar [__/__/____ __:__]            │
│ Vendas:     (•) Abrir ao publicar ( ) Agendar [__/__ __:__]      │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]           [Pré-visualizar]   [Publicar] (desabilitado)│
│ "Resolva 1 item obrigatório para publicar."                      │
└──────────────────────────────────────────────────────────────────┘
```
- Itens pendentes levam diretamente à etapa ou ao cadastro correspondente; ao concluir, o usuário volta à revisão.
- `[+ Criar cupom de lançamento]` abre o painel **C02** com o evento já selecionado; ao salvar ou fechar, retorna à revisão e mostra o cupom no resumo.

### T06 · Pré-visualização (HU-142)

```
┌──────────────────────────────────────────────────────────────────┐
│ ▓▓ PRÉ-VISUALIZAÇÃO — NÃO PUBLICADO ▓▓  [🖥 Desktop|📱 Celular]  │
│                              [Copiar link para equipe] [Fechar]  │
├──────────────────────────────────────────────────────────────────┤
│  (página pública do evento, com o botão "Comprar" desativado)    │
└──────────────────────────────────────────────────────────────────┘
```

### T07 · Evento publicado

```
┌──────────────────────────────────────────────────────────────────┐
│                   ✓ Seu evento está no ar!                       │
│  gestaodeshows.com.br/e/show-banda-y-turne-2027  [Copiar link]   │
│  [WhatsApp] [Instagram] [QR Code]                                │
│                                                                  │
│  Próximos passos                                                 │
│  [Criar cupom]   [Convidar equipe]   [Ir para o painel do evento]│
└──────────────────────────────────────────────────────────────────┘
```
- Se a publicação foi agendada: "Seu evento será publicado em DD/MM às HH:MM", com `[Cancelar agendamento]`.

---

## 2. Criação de cupom

### 2.1 Fluxo

```mermaid
flowchart TD
    A1["T05 · Revisar e publicar"] -->|"Criar cupom de lançamento"| C2
    A2["T07 · Evento publicado"] -->|"Criar cupom"| C2
    A3["Painel do evento · aba Cupons"] -->|"Criar cupom"| C2
    A4["C01 · Lista geral de cupons"] -->|"Criar cupom"| C2sel["C02 · Cupom rápido<br/>(escolher evento)"]
    C2sel --> C2
    C2["C02 · Cupom rápido<br/>(evento pré-selecionado)"] -->|"Mais opções"| C3["C03 · Regras do cupom"]
    C3 --> C2
    C2 -->|Salvar| V{"Código já existe?"}
    V -->|Sim| ERR["Erro no campo + dados mantidos<br/>[Gerar outro código]"]
    ERR --> C2
    V -->|Não| C4["C04 · Cupom criado"]
    C4 -->|"Evento publicado"| L["Copiar código · Copiar link · QR Code"]
    C4 -->|"Evento em rascunho"| L2["Copiar código<br/>(link fica disponível após publicar)"]
    C4 -->|"Veio do assistente"| A1
    A4 -->|"Gerar em massa (R2)"| C5["C05 · Geração em massa"]
    C5 --> CSV["Exportar CSV"]
```

### C01 · Lista de cupons

```
┌──────────────────────────────────────────────────────────────────┐
│ Cupons                         [Gerar em massa]  [+ Criar cupom] │
│ [Buscar código____]  Evento: Todos ▾  Status: Ativos ▾           │
├──────────────────────────────────────────────────────────────────┤
│ Código        Evento          Desconto  Usos     Status          │
│ SHOW10-K7P2   Show Banda Y    10%       12/50    ● Ativo    [⋮]  │
│ VIP20         Festival Z      R$ 20     3/∞      ● Ativo    [⋮]  │
│ BLACK         (3 eventos)     25%       100/100  ○ Esgotado [⋮]  │
│                                                                  │
│ [⋮] → Copiar link · Pausar/Reativar · Duplicar · Editar · Desempenho│
└──────────────────────────────────────────────────────────────────┘
```

### C02 · Cupom rápido (painel lateral, HU-130)

```
┌ Novo cupom ─────────────────────────────── [✕] ┐
│ Evento: Show Banda Y — 15/03 ✓                 │
│                                                │
│ Código *                                       │
│ [SHOW10-K7P2_____________]  [Gerar código]     │
│                                                │
│ Desconto *                                     │
│ (•) %   ( ) R$ por ingresso                    │
│ ( ) R$ por pedido   ( ) Ingresso gratuito      │
│ [10] %                                         │
│                                                │
│ ▸ Mais opções (validade, limites, ingressos)   │
│                                                │
│ Resumo                                         │
│ "10% de desconto em todos os ingressos do      │
│  Show Banda Y, válido até o fim das vendas."   │
│ ⚠ Sem limite de usos.                          │
├────────────────────────────────────────────────┤
│                        [Cancelar]  [Salvar]    │
└────────────────────────────────────────────────┘
```
- Vindo da lista geral (C01), o campo "Evento" vira `[Selecione o evento ▾]` (permite vários eventos em "Mais opções").
- Código duplicado: "Este código já existe." com `[Gerar outro código]`; os demais campos são mantidos.

### C03 · Mais opções (expande dentro do C02, HU-132)

```
│ ▾ Mais opções                                  │
│ Validade   De [__/__/____]  até [__/__/____]   │
│ Limite total de usos      [ 50 ]  [ ] Sem limite│
│ Usos por CPF              [ 1 ]                │
│ Ingressos no pedido  mín. [ 1 ]  máx. [ 4 ]    │
│ Aplicar a:  (•) Todos os ingressos             │
│             ( ) Selecionar: [x] Inteira        │
│                             [ ] Meia-entrada   │
│ Eventos:    [Show Banda Y ×] [+ adicionar]     │
│ Promoter:   [Nenhum ▾]               (R2)      │
```

### C04 · Cupom criado

```
┌ Cupom criado ✓ ───────────────────────────────┐
│ SHOW10-K7P2 · 10% · Show Banda Y               │
│                                                │
│ [Copiar código]                                │
│ [Copiar link com cupom]   [Baixar QR Code]     │
│  gestaodeshows.com.br/e/show-banda-y?cupom=SHOW10-K7P2 │
│                                                │
│ [Criar outro cupom]          [Concluir]        │
└────────────────────────────────────────────────┘
```
- Evento ainda em rascunho: link e QR Code aparecem desativados com a dica "Disponível após publicar o evento".
- Aberto pelo assistente (T05), `[Concluir]` volta para a revisão.

### C05 · Geração em massa (Release 2, HU-133)

```
┌ Gerar cupons em massa ───────────────────────────────────┐
│ Evento(s) [Festival Z ▾]                                 │
│ Prefixo [PARCEIRO-]   Quantidade [500]  (máx. 10.000)    │
│ Desconto (•) % ( ) R$  [15]                              │
│ Cada código: uso único  ✓                                │
│ ▸ Mais opções (validade, ingressos)                      │
│ Exemplo: PARCEIRO-8KD2Q, PARCEIRO-M3ZT7 …                │
│                         [Cancelar]  [Gerar 500 cupons]   │
└──────────────────────────────────────────────────────────┘
```
- Ao concluir: "500 cupons gerados" com `[Baixar CSV]` (código, status, pedido, data de uso).

---

## 3. Visão do comprador

Jornada de compra do participante, do link ou da vitrine até o ingresso com QR Code. Cobre HU-040 a HU-042, HU-050 a HU-056, HU-060 e HU-120 a HU-122. Tudo em web responsivo, pensado primeiro para o celular.

### 3.1 Fluxo

```mermaid
flowchart TD
    V["B01 · Vitrine / busca"] -->|"Abrir evento"| P["B02 · Página do evento"]
    LNK["Link compartilhado<br/>(com ou sem ?cupom=)"] --> P
    P -->|"Sessão e quantidade<br/>Inteira ou Meia"| R["Reserva temporária<br/>5 min, configurável (HU-050)"]
    R --> LOGIN{"Logado?"}
    LOGIN -->|Não| ACC["Entrar / criar conta<br/>ou continuar como convidado"]
    ACC --> D
    LOGIN -->|Sim| D["B05 · Dados dos participantes<br/>+ perguntas do evento"]
    D --> PAY["B06 · Pagamento<br/>cupom · taxa · Pix ou cartão"]
    PAY -->|"Pix confirmado / cartão aprovado<br/>/ pedido gratuito"| OK["B07 · Pedido confirmado<br/>ingressos com QR Code"]
    PAY -->|"Cartão recusado"| PAY
    R -.->|"Tempo esgotado"| EXP["Aviso: ingressos liberados<br/>[Escolher novamente]"]
    EXP --> P
    OK --> MY["Meus ingressos (HU-060)"]
    OK --> MAIL["E-mail para cada participante"]
```

### B01 · Vitrine e busca (HU-040, HU-041)

```
┌──────────────────────────────────────────────┐
│ Gestão de Shows            [Entrar] [☰]      │
│ [🔍 Buscar show, artista ou local________]   │
│ [Cidade: BH ▾] [Data ▾] [Categoria ▾] [Preço]│
│                                              │
│ Em destaque                                  │
│ ┌────────────┐ ┌────────────┐ ┌────────────┐ │
│ │ [capa]     │ │ [capa]     │ │ [capa]     │ │
│ │ Show       │ │ Festival Z │ │ Teatro W   │ │
│ │ Banda Y    │ │ 12/03 · BH │ │ 20/03 · BH │ │
│ │ 15/03 · BH │ │ A partir de│ │ Esgotado   │ │
│ │ a partir de│ │ R$ 80      │ │            │ │
│ │ R$ 100     │ │            │ │            │ │
│ └────────────┘ └────────────┘ └────────────┘ │
│ Próximos shows · Por categoria               │
└──────────────────────────────────────────────┘
```
- Só eventos publicados, públicos e com data futura. Busca ignora acentos e maiúsculas.
- Preço exibido "a partir de", já informando se há taxa de conveniência.

### B02 · Página do evento (HU-042)

```
┌──────────────────────────────────────────────┐
│ [capa]  Show Banda Y — Turnê 2027            │
│ Sáb, 15/03/2027 · 21:00 · Arena Centro, BH   │
│ [📅 Adicionar à agenda] [↗ Compartilhar]     │
├──────────────────────────────────────────────┤
│ Sessão: [Sáb 15/03 · 21:00 ▾]                │
│ Ingresso do espetáculo · lugar livre         │
│ Inteira        1º lote   R$ 80,00  [− 0 +]   │
│ Meia-entrada   1º lote   R$ 40,00  [− 0 +]   │
│   + taxa de conveniência de 10%              │
│ Cupom aplicado: VIP20 (−20%)      [Remover]  │
├──────────────────────────────────────────────┤
│ Sobre · Local · Política · Produtor          │
├──────────────────────────────────────────────┤
│ 2 ingressos · R$ 132,00          [Continuar] │
└──────────────────────────────────────────────┘
```
- Situação do ingresso por texto (Disponível, Últimos ingressos, Esgotado), não só por cor.
- `[Continuar]` vai direto à reserva: não há escolha de lugar.
- Com link `?cupom=`, os preços já aparecem com desconto e a etiqueta do cupom.

### B03 · Quantidade

- É a própria lista de ingressos da **B02** com os seletores `[− n +]`.
- Respeita mín./máx. por pedido e limite por CPF; ao esgotar a capacidade da sessão, o ingresso mostra "Esgotado" e oferece a lista de espera (Release 3).

### B05 · Dados dos participantes (HU-051, HU-016)

```
┌──────────────────────────────────────────────┐
│ ⏱ Seus ingressos estão reservados por 14:32  │
│ ① Participantes ── ② Pagamento               │
├──────────────────────────────────────────────┤
│ Ingresso 1 · Inteira · 15/03 21:00           │
│ [x] Usar meus dados                          │
│ Nome [Maria Souza____]  CPF [___.___.___-__] │
│ E-mail [maria@...____]                       │
│ Tamanho da camiseta * [M ▾]   (pergunta do evento)│
│                                              │
│ Ingresso 2 · Meia-entrada · 15/03 21:00      │
│ Nome [__________]  CPF [__________]          │
│ E-mail [__________]                          │
│ ⚠ Meia-entrada: leve o documento que comprove│
│   o direito no dia do evento.                │
├──────────────────────────────────────────────┤
│                               [Continuar →]  │
└──────────────────────────────────────────────┘
```
- Sem login: e-mail e senha, login social ou "continuar como convidado" (conta criada pelo e-mail, Release 3).
- CPF e e-mail validados por participante; cada participante recebe o próprio ingresso.

### B06 · Pagamento (HU-052 a HU-055)

```
┌──────────────────────────────────────────────┐
│ ⏱ 12:05   ① Participantes ✓ ── ② Pagamento   │
├──────────────────────────────────────────────┤
│ Resumo                                       │
│ Inteira                       R$  80,00      │
│ Meia-entrada                  R$  40,00      │
│ Taxa de conveniência          R$  12,00      │
│ Cupom VIP20                  −R$  24,00      │
│ Total                         R$ 108,00      │
│ [Tenho um cupom]                             │
├──────────────────────────────────────────────┤
│ (•) Pix — confirmação na hora                │
│ ( ) Cartão de crédito — até 12x              │
│     Parcelas: [ 7x de R$ 17,55 ▾]            │
│     7x de R$ 17,55 · total R$ 122,87         │
│     (acréscimo de 13,77%)                    │
│     1x–6x sem juros (ex.: 3x de R$ 36,00)    │
│     7x–12x com acréscimo (12x: R$ 132,57)    │
│     [Pagar no site do banco (C6)]            │
│                                              │
│ [Gerar Pix]                                  │
│  ▢▢▢ QR Code   [Copiar código Pix]           │
│  Aguardando pagamento… expira com a reserva  │
└──────────────────────────────────────────────┘
```
- Cupom inválido, expirado ou esgotado: mensagem com o motivo e a compra segue sem desconto.
- Cartão: dados tokenizados pelo gateway, 3DS e antifraude; recusa volta para esta tela com o motivo.
- Parcelas do cartão: cada opção mostra parcela, acréscimo e total antes de pagar (CDC). Até o "sem juros até", o valor do pedido; acima, total = (pedido + tarifa) ÷ (1 − (taxa base + adicional × N)), com as taxas do contrato C6 em S02 (HU-007). Para um ingresso Inteira de R$ 80,00 com os padrões: "7x de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)". O link do C6 sai sempre com `juros_por=loja` e parcelas fixas.
- Pedido gratuito pula o pagamento e vai para a confirmação (HU-120).

### B07 · Pedido confirmado (HU-056, HU-120 a HU-122)

```
┌──────────────────────────────────────────────┐
│ ✓ Compra confirmada! Pedido #48213           │
│ Enviamos os ingressos para cada participante.│
│                                              │
│ ┌ Maria Souza · Inteira ───────────────────┐ │
│ │ ▢▢▢ QR Code     Show Banda Y · 15/03 21h │ │
│ │ [Baixar PDF] [Adicionar à carteira]      │ │
│ └──────────────────────────────────────────┘ │
│ ┌ João Lima · Meia-entrada ────────────────┐ │
│ │ ▢▢▢ QR Code   ⚠ Levar comprovante de meia │ │
│ └──────────────────────────────────────────┘ │
│ [Ver em Meus ingressos]  [📅 Adicionar à agenda]│
└──────────────────────────────────────────────┘
```
- Um QR Code assinado por ingresso; Pix confirmado pelo retorno do gateway.
- Se a emissão ou o e-mail falhar, o pedido fica "Confirmado — emissão pendente" e o sistema reprocessa (HU-122); o comprador vê os ingressos assim que emitidos.

### 3.2 Cupom na compra (HU-052 / HU-134)

```mermaid
flowchart LR
    L["Link com ?cupom=CÓDIGO"] --> P["Página do evento<br/>preços com desconto +<br/>etiqueta 'Cupom aplicado'"]
    P --> K["Checkout<br/>cupom já preenchido<br/>[Remover]"]
    P2["Página do evento<br/>(sem link)"] --> K2["Checkout<br/>[Tenho um cupom]"]
    K2 -->|válido| K
    K2 -->|"inválido / expirado / esgotado"| M["Mensagem com o motivo<br/>e compra segue sem desconto"]
```

---

## 4. Kits de ingressos (EP14)

Protótipo: quadros "K01–K03 · Kits (administrador)" e "K04–K06 · Kits (comprador)", na faixa "Venda de kits".

Exemplo principal: **Kit Expressar** (definição do usuário, 03/12/2026): 5 ingressos gratuitos (cupons de 100%) + 10 cupons de X%, cada um para 1 ingresso do espetáculo; X definido no cadastro ou informado depois pelo administrador (K03, HU-162). Sem reserva de lugares: o público senta em qualquer lugar.

### 4.1 Fluxo do processo de ponta a ponta

```mermaid
flowchart TD
  subgraph ADM["Administrador"]
    A1["Evento criado com o ingresso do espetáculo"] --> A2["K01 · Criar kit: itens, desconto, validade"]
    A2 --> A5["Kit publicado na página do evento"]
    A6["K03 · Definir desconto pendente"]
  end
  subgraph CMP["Comprador do kit"]
    A5 --> B1["K04 · Kits e pacotes na página do evento"]
    B1 --> B2["Checkout do kit · Pix ou cartão · sem taxa"]
    B2 --> B3{"Pagamento confirmado?"}
    B3 -->|"não / expirou"| B9["Kit não vendido"]
    B3 -->|"sim"| B4["Cupons individuais gerados · 1 por ingresso"]
    B4 --> B5["K05 · Meus kits: copiar link, enviar por e-mail ou WhatsApp"]
  end
  subgraph PART["Quem recebe o cupom"]
    B5 --> C1["K06 · Tela de compra: sessão, Inteira ou Meia e quantidade<br/>e inclui o cupom (o link já preenche)"]
    C1 --> C2{"Cupom válido?"}
    C2 -->|"usado, expirado, fora do período ou outro evento"| C3["Mensagem clara · compra bloqueada"]
    C2 -->|"sim"| C4{"Tipo de desconto"}
    C4 -->|"100% (5 gratuitos do Kit Expressar)"| C5["Compra por R$ 0,00"]
    C4 -->|"percentual ou valor (R$)"| C6["Compra com desconto"]
    C4 -->|"a definir (X% do Kit Expressar)"| C7{"Desconto já definido?"}
    C7 -->|"sim"| C6
    C7 -->|"não"| C8["Aviso: compra sem desconto"]
    C8 -->|"espera"| C1
    C8 -->|"compra assim mesmo"| C9["Compra sem desconto"]
    C5 --> C10["Dados do participante"]
    C6 --> C10
    C9 --> C10
    C10 --> C11["Ingresso emitido · cupom Usado · QR Code"]
  end
  A6 -.->|"cupons passam a Disponível com o valor"| C7
  C11 --> D1["Check-in normal"]
```

### 4.2 Estados do cupom de kit

```mermaid
stateDiagram-v2
  [*] --> Disponivel: kit pago
  [*] --> DescontoADefinir: kit pago, item a definir
  DescontoADefinir --> Disponivel: administrador define o valor
  DescontoADefinir --> Usado: compra sem desconto
  Disponivel --> EmUso: pedido aberto
  EmUso --> Disponivel: pedido não pago ou expirado
  EmUso --> Usado: pedido confirmado
  Disponivel --> Expirado: fim da validade
  Disponivel --> Cancelado: kit estornado
  DescontoADefinir --> Cancelado: kit estornado
  Usado --> [*]
  Expirado --> [*]
  Cancelado --> [*]
```

### 4.3 Telas

| Tela | O que faz | HUs |
|---|---|---|
| K01 · Kits do evento | Lista de kits com vendidos, cupons usados, status, indicadores e cupons não usados por sessão (só informação) | HU-167 |
| K02 · Novo kit (painel lateral) | Cadastro livre de itens, com atalho opcional "Preencher com um exemplo" (o primeiro é o Kit Expressar), itens com quantidade, tipo de entrada permitido, tipo de desconto, validade e "desconto extra", resumo em texto | HU-160, HU-161 |
| K03 · Definir desconto pendente | Alerta de desconto pendente (ex.: X% do Kit Expressar) e confirmação do valor, sem desconto retroativo | HU-162 |
| K04 · Kits e pacotes (comprador) | Cartões dos kits na página do evento, compra sem taxa de conveniência | HU-163, HU-168 |
| K05 · Meus kits | Um cupom por ingresso, status, copiar link, usar agora, enviar e baixar lista | HU-164 |
| K06 · Comprar com cupom | Tela de compra normal com o campo de cupom (código ou link que já preenche), desconto em R$ ou %, R$ 0,00 com cupom de 100%, aviso de desconto a definir, erros de cupom | HU-165 |

### 4.4 O que mais seria necessário

Lacunas encontradas ao montar o fluxo. As marcadas **antes do MVP** mudam regra de negócio ou dinheiro e precisam de decisão antes de construir.

**Regras de negócio — antes do MVP**
1. **Cupom de 100% não usado.** Se o titular de um kit com cupom de 100% (os 5 gratuitos do Kit Expressar) não comprar o ingresso com ele até o fim das vendas, o que acontece? Opções: perde o desconto, reembolso proporcional, ou o sistema faz a compra em nome do titular X dias antes do evento. Sugestão: compra automática em nome do titular 48 h antes.
2. **Preço de referência do desconto.** O desconto percentual (ex.: o X% do Kit Expressar) incide sobre o lote vigente **no dia da compra**? Se o lote subir, o cupom vale mais. Sugestão: lote vigente na compra, como um cupom comum.
3. **Meia-entrada.** O cupom de kit pode ser usado num ingresso de meia-entrada? O desconto acumula com a meia? Com cupom de 100%, o ingresso conta para a cota de 40% de meia (Lei 12.933/2013)?
4. **Arrependimento e reembolso (CDC art. 49).** Kit comprado online pode ser cancelado em 7 dias. Se parte dos cupons já foi usada, o reembolso é proporcional? E os ingressos já emitidos?
5. **Evento cancelado ou adiado.** Cupons e ingressos de kit seguem a mesma regra dos ingressos avulsos?
6. **Preço do Kit Expressar.** O protótipo usa R$ 400,00 (fictício). Confirmar o preço real e se algum kit pode ser distribuído de graça (aí vira cortesia, não venda).
7. **Cupom de desconto extra (ex.: 10% do Exemplo 1).** Vale para 1 ingresso ou para o pedido inteiro? No protótipo: 1 ingresso.

**Segurança e controle**
8. **Limite de kits por CPF** e antifraude, para evitar revenda por cambistas.
9. **Cupom vazado.** O titular pode cancelar um cupom não usado e gerar outro? Hoje o cupom é "ao portador".
10. **Papéis.** Quem pode definir um desconto pendente e estornar kits: só o administrador ou também o financeiro? Registrar na auditoria (HU-113).

**Financeiro e fiscal**
11. **Receita do kit no borderô.** Como o valor do kit entra no relatório de vendas, na conciliação e na base de impostos (ISS) e de direitos autorais (ECAD)? Sugestão: ratear o preço do kit entre os ingressos.
12. **Nota fiscal / recibo** do kit para empresas que compram pacotes.
13. **Parcelamento no cartão** para kits caros.

**Comunicação**
14. E-mails novos: compra do kit com os cupons, desconto definido (item a definir), lembrete de cupons não usados (7 dias e 1 dia antes do evento ou do fim da validade).

**HUs sugeridas a partir disto:** destino dos cupons de 100% não usados (item 1), reembolso proporcional de kit (item 4), limite de kits por CPF (item 8), cancelar e reemitir cupom (item 9), lembretes de cupons não usados (item 14).

---

## 5. Pontos em aberto para UX

1. Painel lateral (C02) ou página inteira no celular? Sugestão: tela cheia abaixo de 768 px.
2. Formato do código gerado automaticamente (prefixo pelo nome do evento?).
3. Publicação sem conta de recebimento para eventos **gratuitos**: confirmar que é permitida.
4. Validar os wireframes com 3 a 5 produtores antes do protótipo de alta fidelidade.
