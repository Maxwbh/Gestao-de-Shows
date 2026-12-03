# Fluxo de Telas — Criação de Evento, Mapa do Local, Cupom, Compra e Kits

Wireframes de baixa fidelidade para orientar UX e desenvolvimento. Cobrem as HUs **HU-140 a HU-147** (criação de evento), **HU-020 a HU-029** (mapa do local, setores e assentos) **HU-130 a HU-137** (cupons) e a jornada de compra do comprador (HU-040 a HU-060).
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
    E2 -->|"Desenhar mapa do local"| M1["T03b · Mapa do local"]
    M1 -->|"Salvar e voltar"| E2
    E2 -->|Próximo| E3["T04 · ⓷ Ingressos"]
    E3 -->|"Gerar lotes"| E3a["T04a · Gerador de lotes (modal)"]
    E3a -->|Confirmar| E3
    E3 -->|Próximo| E4["T05 · ⓸ Revisar e publicar"]
    E4 -->|"Pré-visualizar"| E5["T06 · Pré-visualização"]
    E5 -->|Fechar| E4
    E4 -->|"Criar cupom (opcional)"| C2["C02 · Cupom rápido (painel lateral)"]
    C2 -->|"Salvar ou fechar"| E4
    E4 -->|"Item pendente no checklist"| FIX{"Ir para a etapa<br/>com pendência"}
    FIX --> E1 & E2 & E3 & M1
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
│ ⓵ Básico ── ⓶ Data e local ── ⓷ Ingressos ── ⓸ Revisar           │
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
│ ⓵ Básico ✓ ── ⓶ Data e local ── ⓷ Ingressos ── ⓸ Revisar         │
├──────────────────────────────────────────────────────────────────┤
│ Início *                       Término *                         │
│ [15/03/2027] [21:00]           [16/03/2027] [02:00]              │
│ Fuso: [America/Sao_Paulo ▾]                                      │
│                                                                  │
│ Local *                                                          │
│ [Buscar local cadastrado______________ ▾]   ou  [+ Novo local]   │
│ ┌──────────────────────────────────────────┐                     │
│ │ Arena Centro · Rua A, 100 — BH/MG        │  [mapa]             │
│ │ Capacidade: 2.000                        │                     │
│ └──────────────────────────────────────────┘                     │
│                                                                  │
│ ┌ Separar ingressos por área? ─────────────────────────────────┐ │
│ │ Desenhe VIP, Central, Lateral, PCD… e ligue cada setor a uma │ │
│ │ categoria de ingresso.            [Desenhar mapa do local]   │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ▸ Mais opções (várias sessões)                                   │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- **T03a · Novo local (modal):** nome, CEP (preenche o endereço), número, capacidade → `[Salvar]` retorna com o local selecionado.
- Sem mapa desenhado, o sistema cria um setor único "Geral" (área livre) com a capacidade do local.
- Se o local já tem mapa salvo (HU-027, Release 2), ele é copiado para o evento e o botão vira `[Editar mapa do local]`.
- `[Desenhar mapa do local]` abre a tela **T03b** (seção 2).
- Erro no campo: "O término deve ser depois do início".

### T04 · ⓷ Ingressos

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ ✓ ── ⓶ ✓ ── ⓷ Ingressos ── ⓸ Revisar                           │
├──────────────────────────────────────────────────────────────────┤
│ Comece por um modelo:                                            │
│ [Gratuito] [Inteira + Meia] [VIP + Central + Lateral] [Lotes prog.]│
│                                                                  │
│ ┌ Ingressos ──────────────────────────────────────────────────┐  │
│ │ ⋮⋮ Central — Inteira 1º lote  R$ 120,00   102 un   [✎][⧉][🗑]│  │
│ │ ⋮⋮ Central — Meia    1º lote  R$  60,00    68 un   [✎][⧉][🗑]│  │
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
│ Nome [Central – Inteira_]  Setor [Central ▾]  Preço [R$ 150,00]  │
│ Quantidade [300]   [x] Criar também a Meia-entrada (R$ 50,00)    │
│ ▸ Mais opções (mín./máx. por pedido, período de venda, oculto)   │
│                                         [Cancelar] [Salvar]      │
```
- O campo **Setor** lista as categorias do mapa do local (VIP, Central, Lateral, PCD…). Sem mapa, mostra só "Geral".
- Cada ingresso consome a capacidade da categoria escolhida; o ingresso de setor numerado leva o comprador à escolha de lugar (HU-023).
- Se o mapa tem Área PCD, o sistema sugere os tipos de ingresso PCD (ex.: "PCD — cadeirante + acompanhante") com as quantidades da cota.

**T04a · Gerador de lotes (modal, HU-144):**
```
┌ Gerar lotes ─────────────────────────────────────────────┐
│ Ingresso base [Central – Inteira ▾]                      │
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
│ │ 5 setores · 1.730 lugares    │          ✓ Setores com categoria│
│ │                              │          ✓ Cota PCD do evento   │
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

## 2. Mapa do local (setores e assentos)

O local é dividido em **setores**, cada um ligado a uma **categoria de ingresso**. Cada setor é de um de dois tipos, e o mesmo local pode misturar os dois:
- **Área livre:** sem lugar marcado; a venda controla só a quantidade.
- **Assentos numerados:** o setor tem mapa no modelo sala de cinema e o comprador escolhe o lugar.

A **cota PCD é única para o evento todo**, calculada sobre a lotação total e somando os lugares reservados de todos os setores (HU-029).

### 2.1 Fluxo

```mermaid
flowchart TD
    E2["T03 · ⓶ Data e local"] -->|"Desenhar mapa do local"| M1["T03b · Mapa do local"]
    M1 -->|"Ferramenta Setor + clique na área"| NS["Novo setor<br/>(sem categoria)"]
    NS --> SEL
    M1 -->|"Clique em um setor"| SEL["Painel: setor selecionado"]
    SEL -->|"Tipo: Área livre"| CAP["Informar capacidade"]
    SEL -->|"Tipo: Assentos numerados"| M2["T03c · Assentos numerados<br/>(modelo cinema)"]
    M2 -->|"Voltar"| M1
    SEL -->|"Escolher categoria"| CAT["Setor assume cor<br/>da categoria"]
    CAP --> Q{"Cota PCD do evento<br/>e lotação OK?"}
    M2 --> Q
    CAT --> Q
    Q -->|Sim| OK["✓ no painel"]
    Q -->|Não| ERR["✗ no painel +<br/>item obrigatório no checklist (T05)"]
    M1 -->|"Visão do comprador"| BV["Prévia do mapa com<br/>preço e situação por setor"]
    M1 -->|"Salvar e voltar"| E2
```

### T03b · Mapa do local (HU-025, HU-026, HU-029)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ ← Voltar   Mapa do local · Arena Centro        ✓ Salvo  [Salvar e voltar] │
├────────────┬───────────────────────────────────────────┬───────────────────┤
│ FERRAMENTAS│ [Edição|Visão do comprador]   [↶][↷]      │ LOTAÇÃO           │
│ ▸Selecionar│ ┌───────────────────────────────────────┐ │ 1.730 de 2.000 87%│
│  Setor ▭   │ │            ┌── PALCO ──┐              │ │ ▓▓▓▓▓▓▓▓▓░░       │
│  Polígono  │ │ ┌───────┐ ┌───────────┐ ┌───────┐     │ ├───────────────────┤
│  Palco     │ │ │Lateral│ │ VIP  140  │ │Lateral│     │ │ SETOR SELECIONADO │
│  Bar       │ │ │esq.   │ │ numerados │ │dir.   │     │ │ Nome [VIP______]  │
│  Banheiro  │ │ │300    │ ├───────────┤ │300    │     │ │ Tipo [Área livre] │
│  Entrada   │ │ │Lateral│ │ Central   │ │Lateral│     │ │      [▣Numerados] │
│  Texto     │ │ │       │ │ 900       │ │       │     │ │ 140 lugares no mapa│
│ ────────── │ │ └───────┘ └───────────┘ └───────┘     │ │ [Editar assentos] │
│ Modelo ▾   │ │ [BAR] [♿ Área PCD 90] [WC] [ENTRADA↓]│ │ Categoria         │
│ [Planta    │ └───────────────────────────────────────┘ │ [▣VIP][Central]   │
│  de fundo] │ ■VIP ■Central ■Lateral ■PCD ▨Sem categoria│ │ [Lateral][PCD]    │
│ [Lugares   │                                           ├───────────────────┤
│ numerados] │                                           │ ♿ COTA DO EVENTO  │
│            │                                           │ Cadeira rodas 28/28✓│
│            │                                           │ Assentos PCD  28/28✓│
│            │                                           │ … obeso       14/14✓│
│            │                                           │ Acompanhante  28/28✓│
│            │                                           │ Origem: VIP 3♿ 3A │
│            │                                           │ 3 assentos; Área  │
│            │                                           │ PCD 25♿ 25A 25    │
└────────────┴───────────────────────────────────────────┴───────────────────┘
```
- **Ferramentas:** setor retangular (clique numa área vazia cria um setor "sem categoria", hachurado), polígono, palco, bar, banheiro, entrada e texto. Elementos fixos não têm capacidade.
- **Setor selecionado:** nome, **tipo** (Área livre / Assentos numerados) e categoria. Área livre mostra `[−] 300 [+]` para a capacidade; numerado mostra o total do mapa e `[Editar assentos]`, que abre a **T03c**.
- **Lotação:** soma dos setores contra a capacidade do local; acima dela aparece "✗ Os setores passam da capacidade do local".
- **Cota do evento:** exigido × configurado para todo o evento, com a origem de cada lugar reservado. Para 1.730 lugares: 20 + 1% de 730 → 28 espaços para cadeira de rodas e 28 assentos (14 para pessoa obesa).
- **Recomendação (não bloqueia):** o painel mostra em quais setores há lugares reservados, lembrando que a lei fala em distribuição "em todos os setores".
- **Visão do comprador:** cada setor mostra "A partir de R$ X" e a situação (Disponível, Últimos ingressos, Esgotado) por texto, não só por cor.
- Pendências (setor sem categoria, lotação acima do local, cota não atendida) entram no checklist da **T05**.

### T03c · Assentos numerados — modelo sala de cinema (HU-022, HU-023)

```
┌────────────────────────────────────────────────────────────────────────┐
│ ← Mapa de setores    Setor VIP · assentos numerados  [Edição|Compra]   │
├──────────────────────────────────────────────────────┬─────────────────┤
│ Tipo: [♿ Cadeira][A Acomp.][M PCD][O Obeso][× Bloq.][Comum]│ LUGARES RESERV.│
│                   ╭──────── TELA / PALCO ────────╮    │ NESTE SETOR     │
│  A  1 2 3 4   5 6 7 8 9 10   11 12 13 14  A           │ ♿ 3  A 3  M 1  O 2│
│  B  …                                                 │ Entram na cota  │
│  E  1 2 ♿ A   5 6 7 8 9 10   A ♿ 13 14  E            │ do evento (T03b)│
│  F  O 2 3 4   5 6 7 8 9 10   11 12 13 O  F            │                 │
│  J  1 2 3 4   5 6 ♿ A 9 10   11 12 13 14  J           │ Lugares por tipo│
│          ↓ ENTRADA · rota acessível                   │ Comum      129  │
│ □Comum ■♿ □A ■M ■O ■× ■Ocupado ■Sua escolha           │ ♿ 3 · A 3 · …   │
└──────────────────────────────────────────────────────┴─────────────────┘
```
- **Gerador inicial:** nº de fileiras, lugares por fileira, corredores e sentido da numeração; depois ajuste lugar a lugar com o "pincel" de tipo.
- Tipos com cor **e** símbolo (♿, A, M, O, ×); assento para pessoa obesa desenhado mais largo.
- Validação: cada ♿ precisa de um **A** vizinho.
- **Modo Compra:** o comprador escolhe até N lugares; ocupados aparecem com "·" e não são clicáveis; ao escolher lugar reservado aparece o aviso de comprovação e de acompanhante; link "Ver lugares em formato de lista" para leitor de tela.
- Lugares reservados ficam bloqueados ao público geral até 24 h antes do evento (72 h acima de 10 mil pessoas) e só são liberados se o setor estiver esgotado.

---

## 3. Criação de cupom

### 3.1 Fluxo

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
│             ( ) Selecionar: [x] Central        │
│                             [ ] VIP            │
│                             [ ] Lateral        │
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

## 4. Visão do comprador

Jornada de compra do participante, do link ou da vitrine até o ingresso com QR Code. Cobre HU-040 a HU-042, HU-028, HU-023, HU-050 a HU-056, HU-060 e HU-120 a HU-122. Tudo em web responsivo, pensado primeiro para o celular.

### 4.1 Fluxo

```mermaid
flowchart TD
    V["B01 · Vitrine / busca"] -->|"Abrir evento"| P["B02 · Página do evento<br/>+ mapa de setores"]
    LNK["Link compartilhado<br/>(com ou sem ?cupom=)"] --> P
    P -->|"Clique em um setor<br/>ou na lista de ingressos"| T{"Tipo do setor"}
    T -->|"Área livre"| Q["B03 · Escolher quantidade<br/>por tipo de ingresso"]
    T -->|"Assentos numerados"| S["B04 · Escolher lugares<br/>(modelo cinema)"]
    Q --> R["Reserva temporária<br/>5 min, configurável (HU-050)"]
    S --> R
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

### B02 · Página do evento com mapa de setores (HU-042, HU-028)

```
┌──────────────────────────────────────────────┐
│ [capa]  Show Banda Y — Turnê 2027            │
│ Sáb, 15/03/2027 · 21:00 · Arena Centro, BH   │
│ [📅 Adicionar à agenda] [↗ Compartilhar]     │
├──────────────────────────────────────────────┤
│ Escolha seu setor          [Ver em lista ▾]  │
│            ┌── PALCO ──┐                     │
│ ┌───────┐ ┌───────────┐ ┌───────┐            │
│ │Lateral│ │ VIP       │ │Lateral│            │
│ │R$ 100 │ │ R$ 350    │ │R$ 100 │            │
│ │Dispon.│ │ Últimos   │ │Dispon.│            │
│ │       │ ├───────────┤ │       │            │
│ │       │ │ Central   │ │       │            │
│ │       │ │ R$ 150    │ │       │            │
│ └───────┘ └───────────┘ └───────┘            │
│ [♿ Área PCD · R$ 50]                         │
│ ■VIP (lugar marcado) ■Central ■Lateral ■PCD  │
├──────────────────────────────────────────────┤
│ Ingressos — VIP                    [Todos ×] │
│ VIP – Inteira  1º lote   R$ 350,00  [− 0 +]  │
│ VIP – Meia     1º lote   R$ 175,00  [− 0 +]  │
│   + taxa de conveniência R$ 35,00/ingresso   │
│ Cupom aplicado: VIP20 (−20%)      [Remover]  │
├──────────────────────────────────────────────┤
│ Sobre · Local e mapa · Política · Produtor   │
│ Acessibilidade: área PCD, rota acessível,    │
│ acompanhante — como comprar ingresso PCD     │
├──────────────────────────────────────────────┤
│ 2 ingressos · R$ 595,00    [Escolher lugares]│
└──────────────────────────────────────────────┘
```
- Clicar num setor filtra a lista de ingressos por ele; `[Ver em lista]` troca o mapa por uma lista de setores acessível por teclado e leitor de tela.
- Situação do setor por texto (Disponível, Últimos ingressos, Esgotado), não só por cor.
- Setor numerado: o botão do rodapé vira `[Escolher lugares]` e leva à **B04**; área livre: `[Continuar]` e vai direto à reserva.
- Com link `?cupom=`, os preços já aparecem com desconto e a etiqueta do cupom.
- Seção **Acessibilidade** informa os recursos do evento e como comprar ingresso PCD (Decreto 5.296/2004, art. 23-B).

### B03 · Quantidade em setor de área livre

- É a própria lista de ingressos da **B02** com os seletores `[− n +]`.
- Respeita mín./máx. por pedido e limite por CPF; ao esgotar, o ingresso mostra "Esgotado" e oferece a lista de espera (Release 3).
- **Ingresso PCD em área livre:** tipos próprios (ex.: "PCD — cadeirante + acompanhante") com aviso de que a condição pode ser comprovada na entrada; o acompanhante vem no mesmo pedido.

### B04 · Escolha de lugares — setor numerado (HU-023)

```
┌──────────────────────────────────────────────┐
│ ← Voltar   Setor VIP · escolha 2 lugares     │
│        ╭──────── PALCO ────────╮             │
│  A  1 2 3 4   5 6 7 8 9 10   11 12 13 14     │
│  C  1 2 3 4   · · 7 8 9 10   11 12 13 14     │
│  E  1 2 ♿ A   5 6 ✓ ✓ 9 10   A ♿ 13 14      │
│  F  O 2 3 4   5 6 7 8 9 10   11 12 13 O      │
│ □Livre ·Ocupado ✓Sua escolha ♿ A M O Reservado│
├──────────────────────────────────────────────┤
│ E7, E8 · VIP – Inteira  2 × R$ 350,00        │
│ [Ver lugares em lista]          [Continuar →]│
└──────────────────────────────────────────────┘
```
- O número de lugares a escolher vem da quantidade definida na **B02**; dá para ajustar aqui.
- Lugares ocupados ou em carrinho de outra pessoa ficam indisponíveis em tempo real.
- Ao tocar num lugar reservado (♿, M, O): aviso de comprovação na entrada e de que o lugar vizinho **A** é do acompanhante; até 24 h antes (72 h acima de 10 mil pessoas) só pode ser comprado como ingresso PCD.
- No celular: pinça para zoom e lista alternativa por fileira.

### B05 · Dados dos participantes (HU-051, HU-016)

```
┌──────────────────────────────────────────────┐
│ ⏱ Seus ingressos estão reservados por 14:32  │
│ ① Participantes ── ② Pagamento               │
├──────────────────────────────────────────────┤
│ Ingresso 1 · VIP – Inteira · E7              │
│ [x] Usar meus dados                          │
│ Nome [Maria Souza____]  CPF [___.___.___-__] │
│ E-mail [maria@...____]                       │
│ Tamanho da camiseta * [M ▾]   (pergunta do evento)│
│                                              │
│ Ingresso 2 · VIP – Meia · E8                 │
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
│ VIP – Inteira (E7)            R$ 350,00      │
│ VIP – Meia (E8)               R$ 175,00      │
│ Taxa de conveniência          R$  52,50      │
│ Cupom VIP20                  −R$ 105,00      │
│ Total                         R$ 472,50      │
│ [Tenho um cupom]                             │
├──────────────────────────────────────────────┤
│ (•) Pix — confirmação na hora                │
│ ( ) Cartão de crédito — até 6x               │
│                                              │
│ [Gerar Pix]                                  │
│  ▢▢▢ QR Code   [Copiar código Pix]           │
│  Aguardando pagamento… expira com a reserva  │
└──────────────────────────────────────────────┘
```
- Cupom inválido, expirado ou esgotado: mensagem com o motivo e a compra segue sem desconto.
- Cartão: dados tokenizados pelo gateway, 3DS e antifraude; recusa volta para esta tela com o motivo.
- Pedido gratuito pula o pagamento e vai para a confirmação (HU-120).

### B07 · Pedido confirmado (HU-056, HU-120 a HU-122)

```
┌──────────────────────────────────────────────┐
│ ✓ Compra confirmada! Pedido #48213           │
│ Enviamos os ingressos para cada participante.│
│                                              │
│ ┌ Maria Souza · VIP – Inteira · E7 ────────┐ │
│ │ ▢▢▢ QR Code     Show Banda Y · 15/03 21h │ │
│ │ [Baixar PDF] [Adicionar à carteira]      │ │
│ └──────────────────────────────────────────┘ │
│ ┌ João Lima · VIP – Meia · E8 ─────────────┐ │
│ │ ▢▢▢ QR Code   ⚠ Levar comprovante de meia │ │
│ └──────────────────────────────────────────┘ │
│ [Ver em Meus ingressos]  [📅 Adicionar à agenda]│
└──────────────────────────────────────────────┘
```
- Um QR Code assinado por ingresso; Pix confirmado pelo retorno do gateway.
- Se a emissão ou o e-mail falhar, o pedido fica "Confirmado — emissão pendente" e o sistema reprocessa (HU-122); o comprador vê os ingressos assim que emitidos.

### 4.2 Cupom na compra (HU-052 / HU-134)

```mermaid
flowchart LR
    L["Link com ?cupom=CÓDIGO"] --> P["Página do evento<br/>preços com desconto +<br/>etiqueta 'Cupom aplicado'"]
    P --> K["Checkout<br/>cupom já preenchido<br/>[Remover]"]
    P2["Página do evento<br/>(sem link)"] --> K2["Checkout<br/>[Tenho um cupom]"]
    K2 -->|válido| K
    K2 -->|"inválido / expirado / esgotado"| M["Mensagem com o motivo<br/>e compra segue sem desconto"]
```

---

## 5. Kits de ingressos (EP14)

Protótipo: quadros "K01–K03 · Kits (administrador)" e "K04–K06 · Kits (comprador)", na faixa "Venda de kits".

Exemplo principal: **Kit Expressar** (definição do usuário, 03/12/2026): 5 ingressos gratuitos (cupons de 100%) + 10 cupons de X% em qualquer setor; X definido no cadastro ou informado depois pelo administrador (K03, HU-162). Sem reserva de lugares (área livre).

### 5.1 Fluxo do processo de ponta a ponta

```mermaid
flowchart TD
  subgraph ADM["Administrador"]
    A1["Evento criado e mapa do local definido"] --> A2["K01 · Criar kit: itens, setor, desconto, validade"]
    A2 --> A3{"Reservar lugares?<br/>só setor numerado"}
    A3 -->|"sim"| A4["Lugares do setor numerado bloqueados a cada kit vendido"]
    A3 -->|"não / área livre"| A5["Kit publicado na página do evento"]
    A4 --> A5
    A6["K03 · Definir desconto pendente"]
  end
  subgraph CMP["Comprador do kit"]
    A5 --> B1["K04 · Kits e pacotes na página do evento"]
    B1 --> B2["Checkout do kit · Pix ou cartão · sem taxa"]
    B2 --> B3{"Pagamento confirmado?"}
    B3 -->|"não / expirou"| B9["Kit não vendido · reserva devolvida, se houver"]
    B3 -->|"sim"| B4["Cupons individuais gerados · 1 por ingresso"]
    B4 --> B5["K05 · Meus kits: copiar link, enviar por e-mail ou WhatsApp"]
  end
  subgraph PART["Quem recebe o cupom"]
    B5 --> C1["K06 · Tela de compra: sessão, setor e quantidade<br/>e inclui o cupom (o link já preenche)"]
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
    C5 --> C10["Escolhe lugar se o setor for numerado · dados do participante"]
    C6 --> C10
    C9 --> C10
    C10 --> C11["Ingresso emitido · cupom Usado · QR Code"]
  end
  A6 -.->|"cupons passam a Disponível com o valor"| C7
  C11 --> D1["Check-in normal"]
```

### 5.2 Estados do cupom de kit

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

### 5.3 Telas

| Tela | O que faz | HUs |
|---|---|---|
| K01 · Kits do evento | Lista de kits com vendidos, cupons usados, status, indicadores e cupons não usados por setor (reserva só em setor numerado) | HU-167 |
| K02 · Novo kit (painel lateral) | Cadastro livre de itens, com atalho opcional "Preencher com um exemplo" (o primeiro é o Kit Expressar), itens com quantidade, setor, tipo de desconto, validade e "desconto extra", reserva de lugares (só setor numerado), resumo em texto | HU-160, HU-161, HU-166 |
| K03 · Definir desconto pendente | Alerta de desconto pendente (ex.: X% do Kit Expressar) e confirmação do valor, sem desconto retroativo | HU-162 |
| K04 · Kits e pacotes (comprador) | Cartões dos kits na página do evento, compra sem taxa de conveniência | HU-163, HU-168 |
| K05 · Meus kits | Um cupom por ingresso, status, copiar link, usar agora, enviar e baixar lista | HU-164 |
| K06 · Comprar com cupom | Tela de compra normal com o campo de cupom (código ou link que já preenche), desconto em R$ ou %, R$ 0,00 com cupom de 100%, aviso de desconto a definir, erros de cupom | HU-165 |

### 5.4 O que mais seria necessário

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

**Capacidade e mapa**
11. **Kits em setor numerado e cota PCD.** A reserva para kits (só existe em setor numerado; em área livre não há reserva) não pode usar os lugares da cota PCD. A cota de 24 h/72 h antes do evento continua valendo.
12. **Liberação da reserva perto do evento.** Se a reserva para kits fica até o fim das vendas, o setor pode parecer esgotado sem estar. Definir junto com o item 1.
13. **Setor do kit precisa existir no mapa.** Ex.: "Mezanino" deve ser criado no passo 3 antes de ser usado no kit (passo 4).

**Financeiro e fiscal**
14. **Receita do kit no borderô.** Como o valor do kit entra no relatório de vendas, na conciliação e na base de impostos (ISS) e de direitos autorais (ECAD)? Sugestão: ratear o preço do kit entre os ingressos.
15. **Nota fiscal / recibo** do kit para empresas que compram pacotes.
16. **Parcelamento no cartão** para kits caros.

**Comunicação**
17. E-mails novos: compra do kit com os cupons, desconto definido (item a definir), lembrete de cupons não usados (7 dias e 1 dia antes do evento ou do fim da validade).

**HUs sugeridas a partir disto:** destino dos cupons de 100% não usados (item 1), reembolso proporcional de kit (item 4), limite de kits por CPF (item 8), cancelar e reemitir cupom (item 9), lembretes de cupons não usados (item 17).

---

## 6. Pontos em aberto para UX

1. Painel lateral (C02) ou página inteira no celular? Sugestão: tela cheia abaixo de 768 px.
2. Formato do código gerado automaticamente (prefixo pelo nome do evento?).
3. Publicação sem conta de recebimento para eventos **gratuitos**: confirmar que é permitida.
4. Validar os wireframes com 3 a 5 produtores antes do protótipo de alta fidelidade.
5. Mapa do local no celular: editar setores numa tela pequena é difícil. Sugestão: no celular só visualizar o mapa e editar nome, tipo, capacidade e categoria pela lista de setores.
6. Checkout: confirmar se o comprador escolhe a quantidade antes (B02) ou durante a escolha de lugares (B04) em setor numerado.
7. Confirmar com o jurídico se a distribuição dos lugares PCD "em todos os setores" fica só como recomendação.
