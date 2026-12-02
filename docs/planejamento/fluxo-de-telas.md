# Fluxo de Telas — Criação de Evento e de Cupom

Wireframes de baixa fidelidade para orientar UX e desenvolvimento. Cobrem as HUs **HU-140 a HU-147** (criação de evento) e **HU-130 a HU-137** (cupons).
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
    E2 -->|Próximo| E3["T04 · ⓷ Ingressos"]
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
│ Gestão de Shows                     Organização: Produtora X ▾   │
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
│ ▸ Mais opções (setores, várias sessões)                          │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- **T03a · Novo local (modal):** nome, CEP (preenche o endereço), número, capacidade → `[Salvar]` retorna com o local selecionado.
- Sem setores configurados, o sistema cria um setor único "Geral" com a capacidade do local.
- Erro no campo: "O término deve ser depois do início".

### T04 · ⓷ Ingressos

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ ✓ ── ⓶ ✓ ── ⓷ Ingressos ── ⓸ Revisar                           │
├──────────────────────────────────────────────────────────────────┤
│ Comece por um modelo:                                            │
│ [Gratuito] [Inteira + Meia] [Pista + Camarote] [Lotes progressivos]│
│                                                                  │
│ ┌ Ingressos ──────────────────────────────────────────────────┐  │
│ │ ⋮⋮ Pista — Inteira   1º lote  R$ 100,00   300 un   [✎][⧉][🗑]│  │
│ │ ⋮⋮ Pista — Meia      1º lote  R$  50,00   200 un   [✎][⧉][🗑]│  │
│ └─────────────────────────────────────────────────────────────┘  │
│ [+ Adicionar ingresso]   [Gerar lotes]                           │
│                                                                  │
│ Taxa de serviço: (•) Paga pelo comprador  ( ) Absorvida por mim  │
│ ⚠ Meia-entrada: 40% dos ingressos (mínimo legal: 40%) ✓          │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```

**Adicionar ingresso (formulário em linha):**
```
│ Nome [Pista – Inteira___]  Setor [Geral ▾]  Preço [R$ 100,00]    │
│ Quantidade [300]   [x] Criar também a Meia-entrada (R$ 50,00)    │
│ ▸ Mais opções (mín./máx. por pedido, período de venda, oculto)   │
│                                         [Cancelar] [Salvar]      │
```

**T04a · Gerador de lotes (modal, HU-144):**
```
┌ Gerar lotes ─────────────────────────────────────────────┐
│ Ingresso base [Pista – Inteira ▾]                        │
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
│ │ 2 ingressos · 500 un         │          ✓ Ao menos 1 ingresso  │
│ │ R$ 50,00 a R$ 100,00         │          ✗ Dados bancários      │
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
    C2 -->|Salvar| V{"Código já existe<br/>na organização?"}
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
- Código duplicado: "Este código já existe nesta organização." com `[Gerar outro código]`; os demais campos são mantidos.

### C03 · Mais opções (expande dentro do C02, HU-132)

```
│ ▾ Mais opções                                  │
│ Validade   De [__/__/____]  até [__/__/____]   │
│ Limite total de usos      [ 50 ]  [ ] Sem limite│
│ Usos por CPF              [ 1 ]                │
│ Ingressos no pedido  mín. [ 1 ]  máx. [ 4 ]    │
│ Aplicar a:  (•) Todos os ingressos             │
│             ( ) Selecionar: [x] Pista – Inteira│
│                             [ ] Pista – Meia   │
│                             [ ] Camarote       │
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

## 3. Visão do comprador com cupom (HU-052 / HU-134)

```mermaid
flowchart LR
    L["Link com ?cupom=CÓDIGO"] --> P["Página do evento<br/>preços com desconto +<br/>etiqueta 'Cupom aplicado'"]
    P --> K["Checkout<br/>cupom já preenchido<br/>[Remover]"]
    P2["Página do evento<br/>(sem link)"] --> K2["Checkout<br/>[Tenho um cupom]"]
    K2 -->|válido| K
    K2 -->|"inválido / expirado / esgotado"| M["Mensagem com o motivo<br/>e compra segue sem desconto"]
```

---

## 4. Pontos em aberto para UX

1. Painel lateral (C02) ou página inteira no celular? Sugestão: tela cheia abaixo de 768 px.
2. Formato do código gerado automaticamente (prefixo pelo nome do evento?).
3. Publicação sem dados bancários para eventos **gratuitos**: confirmar que é permitida.
4. Validar os wireframes com 3 a 5 produtores antes do protótipo de alta fidelidade.
