# Fluxo de Telas — Criação de Evento, Cupom, Compra e Kits

Wireframes de baixa fidelidade para orientar UX e desenvolvimento. Cobrem as HUs **[HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) a [HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md)** (criação de evento), **[HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a [HU-137](historias/EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md)** (cupons), a jornada de compra do comprador ([HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md) a [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md)) e os kits (EP14).
No MVP cada sessão tem **1 ingresso do espetáculo** (Inteira ou Meia), sem setor e sem lugar marcado: o público senta em qualquer lugar. Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.
Protótipo navegável: https://claude.ai/artifact/D22ZqddA3Fducb6osScVBQ (privado; compartilhar pelo menu Share).
Legenda dos wireframes: `[Botão]`, `( ) opção`, `[x] marcado`, `[____]` campo, `▾` lista suspensa, `⓵` etapa.

---

## Navegação

- **Organizador** — [Criar evento](#1-criação-de-evento), [Criar cupom](#2-criação-de-cupom) e [Configurar kits](#43-telas).
- **Comprador** — [Comprar ingressos](#3-visão-do-comprador), [Aplicar cupom](#32-cupom-na-compra-hu-052--hu-134) e [Comprar um kit](#4-kits-de-ingressos).
- **Equipe de produto** — [Pontos em aberto](#5-pontos-em-aberto-para-ux) [Validação com produtores](#6-validação-dos-wireframes-com-produtores) e [critérios de aceite das HUs](historias/README.md).

## 1. Criação de evento

### 1.1 Fluxo

```mermaid
flowchart TD
    E0["T01 · Lista de eventos"] -->|"Criar evento"| E1["T02 · ⓵ Básico"]
    E1 -->|Próximo| E2["T03 · ⓶ Data e local"]
    E2 -->|"Cadastrar novo local"| E2a["T03 · Novo local (em linha)"]
    E2a -->|Salvar| E2
    E2 -->|Próximo| E3["T04 · ⓷ Ingresso"]
    E3 -->|"Modelo ou + Novo ingresso"| E3b["T04 · Formulário do ingresso (em linha)"]
    E3b -->|"Salvar ingresso"| E3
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
    E6 -->|"Criar kit"| K2["K02 · Novo kit"]

    E1 -.->|"salvamento automático (HU-141)"| D[("Rascunho")]
    E2 -.-> D
    E3 -.-> D
    E0 -->|"Abrir rascunho"| RES{"Continua da última<br/>etapa preenchida"}
    RES --> E1 & E2 & E3 & E4
```

Regras gerais do assistente:
- Barra de etapas sempre visível; clicar em uma etapa já visitada leva até ela.
- "Salvo às HH:MM" no topo após cada salvamento automático.
- `[Pré-visualizar]` disponível em todas as etapas ([HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md)).
- "Mais opções" recolhido por padrão em todas as etapas.
- No celular (≥ 360 px), as etapas viram uma coluna e os botões ficam fixos no rodapé ([HU-146](historias/EP02-gestao-de-eventos/HU-146-criacao-de-evento-pelo-celular.md)).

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
│ [Festival Expressar 2026 — Além da Terra do Nunca______]         │
│                                                                  │
│ Categoria *              Classificação etária                    │
│ [Dança ▾]                [Livre ▾]                               │
│                                                                  │
│ Imagens do evento (carrossel) *          4 de 10 · 1ª = capa     │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ 1 [Cartaz ] Texto alternativo [Cartaz do festival…] ★Capa ↑↓🗑│ │
│ │ 2 [Ensaio1] Texto alternativo [Bailarinas…] [Definir capa] ↑↓🗑│ │
│ │ 3 [Ensaio2] Texto alternativo [Número dos piratas] [Capa] ↑↓🗑 │ │
│ │ 4 [Elenco ] Texto alternativo [Elenco no palco___] [Capa] ↑↓🗑 │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌──────────────────────────────────────────┐                     │
│ │ Arraste imagens aqui ou [Selecionar]     │ até 10 · JPG/PNG/   │
│ └──────────────────────────────────────────┘ WebP 5 MB · 1200×600│
│                                                                  │
│ Prévia: como o comprador vê     [Troca automática: ligada (5 s)] │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ 1/4 · capa                                                   │ │
│ │ (‹)                     Cartaz                          (›)  │ │
│ │                        ▬ ● ● ●                               │ │
│ └──────────────────────────────────────────────────────────────┘ │
│                                                                  │
│ Descrição                                                        │
│ [B I • Link] ___________________________________________         │
│                                                                  │
│ ▸ Mais opções (visibilidade, política, perguntas de inscrição)   │
├──────────────────────────────────────────────────────────────────┤
│                            [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- Imagens do carrossel ([HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)): até 10, JPG/PNG/WebP até 5 MB cada, mínimo 1200×600. Reordenar por arrastar ou ↑ ↓; a 1ª é a **capa** (vitrine e compartilhamento); `[Definir como capa]` leva a imagem para a 1ª posição; cada imagem tem texto alternativo.
- Imagem sem texto alternativo mostra aviso no campo e vira item recomendado no checklist.
- Só o **nome** é obrigatório para criar o rascunho; categoria e ao menos 1 imagem são cobradas no checklist.

### T03 · ⓶ Data e local

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ Básico ✓ ── ⓶ Data e local ── ⓷ Ingresso ─── ⓸ Revisar         │
├──────────────────────────────────────────────────────────────────┤
│ Locais cadastrados                       [+ Cadastrar novo local]│
│   UNIFEMM — Auditório principal                      600 lugares │
│   Sede da Expressar — Sala de espetáculos            120 lugares │
│ ┌ Novo local (em linha) ───────────────────────────────────────┐ │
│ │ Nome * [__________]  Endereço * [__________]                 │ │
│ │ Cidade/UF * [Sete Lagoas/MG]  Capacidade (lugares) * [350]   │ │
│ │                                    [Cancelar] [Salvar local] │ │
│ └──────────────────────────────────────────────────────────────┘ │
│                                                                  │
│ Sessões * (2)            Fuso: America/Sao_Paulo (Brasília)      │
│ ┌ Sessão 1 ─────────────────────────────── [Duplicar] [Remover]┐ │
│ │ Data * [Sáb 19/12/2026] Início * [16:30] Término [18:30]     │ │
│ │ Portões [15:45]  Local * [UNIFEMM ▾]  vende até 520          │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ┌ Sessão 2 ─────────────────────────────── [Duplicar] [Remover]┐ │
│ │ Data * [Dom 20/12/2026] Início * [16:30] Término [18:30]     │ │
│ │ Portões [15:45]  Local * [Sede ▾]  vende até 100             │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ [+ Adicionar sessão]                                             │
│                                                                  │
│ Capacidade do evento em cada local *                             │
│ UNIFEMM — Auditório principal   [520] lugares (máx. 600 do local)│
│ Sede da Expressar               [100] lugares (máx. 120 do local)│
│ ℹ 1 ingresso do espetáculo, em qualquer lugar (sem lugar marcado)│
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- **Novo local (em linha, [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)):** nome*, endereço*, cidade/UF*, capacidade* → `[Salvar local]` grava em Cadastros › Locais e deixa o local escolhido.
- Sessões ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)): data*, início* e local* obrigatórios (o local vem da sessão anterior); término e abertura dos portões opcionais. O mesmo evento pode ter sessões em locais diferentes. Capacidade em dois níveis (usuário, 09/12/2026): o local tem a capacidade máxima (Cadastros › Locais); o evento tem a sua capacidade em cada local usado pelas sessões (padrão: a do local; não pode passar dela). Ela vale para todas as sessões do evento naquele local. `[Duplicar]` copia a sessão logo abaixo; `[Remover]` some quando só há uma sessão.
- Erros no campo: "A data precisa estar no futuro"; "Mesma data e horário da Sessão 1"; "Escolha o local da sessão"; "Capacidade 650 acima do limite do local (600 lugares no UNIFEMM). Reduza para até 600."

### T04 · ⓷ Ingresso

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ ✓ ── ⓶ ✓ ── ⓷ Ingresso ─── ⓸ Revisar                           │
├──────────────────────────────────────────────────────────────────┤
│ Comece por um modelo (preenche o formulário):                    │
│ [Gratuito] [Inteira + Meia] [Só inteira]                         │
│                                                                  │
│ ┌ Ingressos do evento (1) ─────────────────── [+ Novo ingresso] ┐│
│ │ Ingresso do espetáculo  Visível        [Editar][Duplicar][🗑] ││
│ │ Inteira R$ 80,00 · Meia R$ 40,00                              ││
│ │ até a capacidade do evento · meias sem limite · até 6/pedido  ││
│ └───────────────────────────────────────────────────────────────┘│
│ ┌ Novo ingresso ──────────── Preenchido pelo modelo Inteira+Meia┐│
│ │ Nome * [Ingresso do espetáculo]   Preço da inteira * [80,00]  ││
│ │ Descrição curta [Acesso a uma sessão, em qualquer lugar____]  ││
│ │ ┌ Meia-entrada ─────────────────────────────── [Ligada] ────┐ ││
│ │ │ Tipos: [✓ Estudante][✓ Idoso 60+][✓ PCD e acomp.][✓ ID    │ ││
│ │ │        Jovem][+ Professor da rede pública]                │ ││
│ │ │ Regra: [50% da inteira (padrão)] [Valor fixo]             │ ││
│ │ │ Preço da meia [40,00]   Máx. de meias/sessão [____]       │ ││
│ │ │ Vazio = sem limite · ! abaixo de 40%: só alerta           │ ││
│ │ └───────────────────────────────────────────────────────────┘ ││
│ │ Limite por sessão [____] (vazio = evento) Limite por pedido [6]││
│ │ Período de vendas: [Segue a abertura da venda] [Datas próprias]││
│ │ Visibilidade: [Visível na página] [Oculto (só com link)]      ││
│ │                                  [Cancelar] [Salvar ingresso] ││
│ └───────────────────────────────────────────────────────────────┘│
│ Resumo por sessão                                                │
│ Sessão (local)        Capacidade  À venda   Meias (máx.)         │
│ Sáb 19/12 16:30 UNIFEMM   520       520     sem limite           │
│ Dom 20/12 16:30 Sede      100       100     sem limite           │
│                                                                  │
│ Taxa de conveniência: (•) Não cobrar (padrão)  ( ) Cobrar        │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]                 [Pré-visualizar]        [Próximo →]   │
└──────────────────────────────────────────────────────────────────┘
```
- Os modelos **preenchem o formulário** do ingresso ([HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)); nada é salvo até `[Salvar ingresso]`. `[Editar]` abre o mesmo formulário com o ingresso salvo; `[Excluir]` só enquanto não houver vendas.
- Meia-entrada configurável no ingresso ([HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)): liga/desliga, tipos aceitos, regra de preço e máximo de meias por sessão. O máximo começa vazio (sem limite); abaixo de 40% mostra só um alerta, sem bloquear.
- O limite por sessão do ingresso é opcional; vazio, vale a capacidade do evento no local da sessão. Período de vendas segue a abertura da venda de ingressos ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) ou datas próprias.
- Não existe lote (usuário, 04/12/2026): cada ingresso tem um preço só, sem virada.
- Não há campo de setor: Inteira e Meia consomem a mesma capacidade da sessão, e o público senta em qualquer lugar.
- PCD e cadeirantes ficam fora do sistema no MVP: a equipe acomoda quem precisa na entrada.

### T05 · ⓸ Revisar e publicar

```
┌──────────────────────────────────────────────────────────────────┐
│ ⓵ ✓ ── ⓶ ✓ ── ⓷ ✓ ── ⓸ Revisar e publicar                        │
├──────────────────────────────────────────────────────────────────┤
│ Resumo                            Checklist (HU-143)             │
│ [capa · 4 imagens] Festival 2026  Para publicar                  │
│ 2 sessões: Sáb 19/12 e Dom 20/12  ✓ Nome e categoria             │
│ 16:30 · UNIFEMM (600 lugares)     ✓ Ao menos 1 imagem            │
│ Inteira R$ 80,00 → R$ 72,00       ✓ Sessões e local              │
│ Meia    R$ 40,00 (cupom não vale) Para abrir as vendas           │
│ [Editar básico]                   (não bloqueiam a publicação)   │
│ [Editar data e local]             ! Conta de recebimento         │
│ [Editar ingressos]                  → [Configurações › Conta]    │
│                                   ! Ao menos 1 kit → [Criar kit] │
│ Promoção (opcional)               ✓ Ao menos 1 ingresso          │
│ EXPR10-K7P2 · 10% · Só Inteira    Recomendados                   │
│ [Editar cupom]                    ! Descrição curta              │
│                                   ! Imagem sem texto alt.        │
│                                                                  │
│ Publicação: (•) Agora  ( ) Agendar [__/__/____ __:__]            │
│ Vendas (cada uma abre e fecha separada, HU-181)                  │
│ Venda de kits: por data · 20/09/2026 10:00 a 20/10/2026 23:59    │
│ Venda de ingressos: por data · 10/11/2026 10:00 até cada sessão  │
├──────────────────────────────────────────────────────────────────┤
│ [← Voltar]               [Pré-visualizar]   [Publicar evento]    │
│ "A venda de kits só abre com 1 kit e a conta de recebimento."    │
└──────────────────────────────────────────────────────────────────┘
```
- Checklist em dois grupos ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)), como no protótipo. **Para publicar:** nome e categoria, ao menos 1 imagem, sessões e local; só estes itens desabilitam `[Publicar evento]`. **Para abrir as vendas** (não bloqueiam a publicação): conta de recebimento (venda de kits e venda de ingressos pagos), ao menos 1 kit (venda de kits) e ao menos 1 ingresso (venda de ingressos).
- Venda de kits e venda de ingressos abrem e fecham separadas, por botão ou por data ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). Sugestão do protótipo: kits abrem 90 dias antes da 1ª sessão e ficam 30 dias abertos; ingressos abrem 30 a 40 dias antes. Publicado com as vendas fechadas, o evento mostra "Vendas em breve" e a data da próxima abertura.
- Itens pendentes levam diretamente à etapa ou ao cadastro correspondente; ao concluir, o usuário volta à revisão.
- `[+ Criar cupom de lançamento]` abre o painel **Novo cupom** com o evento já selecionado: código, desconto e **Vale para: (•) Inteira e Meia ( ) Só Inteira ( ) Só Meia** ([HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)). O resumo mostra o exemplo ("Inteira R$ 80,00 → R$ 72,00 · Meia R$ 40,00 sem desconto"); ao salvar ou fechar, retorna à revisão.
- O resumo e a prévia aplicam o desconto só no tipo escolhido.

### T06 · Pré-visualização (HU-142)

```
┌──────────────────────────────────────────────────────────────────┐
│ ▓▓ PRÉ-VISUALIZAÇÃO — NÃO PUBLICADO ▓▓  [🖥 Desktop|📱 Celular]  │
│                              [Copiar link para equipe] [Fechar]  │
├──────────────────────────────────────────────────────────────────┤
│ ┌ Carrossel ───────────────────────────────────────── 1/4 capa ┐ │
│ │ (‹)                    Cartaz                           (›)  │ │
│ │ Festival Expressar 2026 — Além da Terra do Nunca             │ │
│ │                        ▬ ● ● ●                               │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ Sáb 19/12/2026 às 16:30 ·         ┌ Ingressos ──────────────────┐│
│ Dom 20/12/2026 às 16:30           │ Ingressos a partir de 10/11 ││
│ UNIFEMM — Auditório principal,    │ 1. Sessão: (•) Sáb ( ) Dom  ││
│ Sete Lagoas/MG                    │ 2. Inteira ou Meia          ││
│ Espetáculo de fim de ano…         │ Inteira R$ 80,00 → R$ 72,00 ││
│                                   │ Meia    R$ 40,00            ││
│                                   │ Com o cupom EXPR10-K7P2     ││
│                                   │ [Comprar] (desativado)      ││
│                                   └─────────────────────────────┘│
└──────────────────────────────────────────────────────────────────┘
```
- O comprador escolhe a sessão antes de Inteira ou Meia, e o quadro mostra a situação das vendas (ex.: "Vendas em breve · Kits à venda de 20/09 a 20/10" sem ingresso cadastrado).
- O carrossel usa as imagens na ordem do ⓵ Básico, com setas, pontos e troca automática opcional; o texto alternativo de cada imagem vai para o leitor de tela.

### T07 · Evento publicado

```
┌──────────────────────────────────────────────────────────────────┐
│                   ✓ Seu evento está no ar!                       │
│  gestaodeshows.com.br/e/festival-expressar-2026  [Copiar link]   │
│  [WhatsApp] [Instagram] [QR Code]                                │
│                                                                  │
│  Próximos passos                                                 │
│  [Criar cupom] [Criar kit] [Painel do evento] [Convidar equipe]  │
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
│ VIP20         Show Banda Y    20%       3/∞      ● Ativo    [⋮]  │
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
│ Faixas de desconto (opcional)                  │
│  Faixa 1 · primeiros usos  [ 2 ] (•) Gratuito  │
│                     ( ) Percentual ( ) R$/ingr.│
│  [+ Adicionar faixa]                           │
│  Depois das faixas: 20% em cada uso            │
```

**Faixas de desconto** (C05, usuário, 09/12/2026): os primeiros usos do cupom podem ter outro desconto, por exemplo DESCONTO100 com 100% nos 2 primeiros usos e 20% nos demais. As faixas contam em todas as compras, e um uso devolvido libera a vaga. Valem para desconto por ingresso; com "R$ por pedido" o cupom tem um só desconto. Se o limite total for menor que a soma das faixas, a tela avisa ([HU-132](historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md)).

<a href="../assets/telas/C05.png"><img src="../assets/telas/C05.png" alt="C05 · Cupom com faixa: 100% nos 2 primeiros usos, depois 20%" width="720"></a>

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
│ Prefixo [PROMO-]      Quantidade [500]  (máx. 10.000)    │
│ Desconto (•) % ( ) R$  [15]                              │
│ Cada código: uso único  ✓                                │
│ ▸ Mais opções (validade, ingressos)                      │
│ Exemplo: PROMO-8KD2Q, PROMO-M3ZT7 …                      │
│                         [Cancelar]  [Gerar 500 cupons]   │
└──────────────────────────────────────────────────────────┘
```
- Ao concluir: "500 cupons gerados" com `[Baixar CSV]` (código, status, pedido, data de uso).

---

## 3. Visão do comprador

Jornada de compra do participante, do link ou da vitrine até o ingresso com QR Code. Cobre [HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md) a [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md), [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) a [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md), [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md) e [HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md) a [HU-122](historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md). Tudo em web responsivo, pensado primeiro para o celular.

### 3.1 Fluxo

A compra acontece na mesma tela, com **Ingressos → Participantes → Pagamento**, total visível e ação **Voltar**. A seleção pode começar pela vitrine, por um link do evento ou por **Usar cupom** em **Meus kits**.

```mermaid
flowchart TD
    E["B02 · Página do evento"] --> I["B03 · Ingressos"]
    I -->|"Continuar ou aplicar cupom"| L{"Comprador conectado?"}
    L -->|Não| A["B04 · Entrar ou criar conta"]
    A -->|"Recuperar carrinho e código"| I
    L -->|Sim| V{"Qual ação?"}
    V -->|"Aplicar cupom"| I
    V -->|Continuar| R["Reservar ingressos"]
    R --> D["B05 · Participantes"]
    D --> P["B06 · Pagamento"]
    P -->|"Pagamento confirmado ou pedido gratuito confirmado"| C["B07 · Pedido confirmado"]
    P -->|"Pagamento pendente"| M["B08 · Meus ingressos"]
    C --> M
    M -->|"Ingresso disponível"| Q["B09 · Ingresso para entrada"]
```

- A reserva começa ao continuar com a conta conectada, após validar a disponibilidade ([HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)). O prazo padrão é de 5 minutos e pode ser configurado.
- A compra do kit libera cupons em **Meus kits**. Para receber um ingresso, o comprador escolhe uma sessão e confirma o pedido de ingresso. Veja o [fluxo do kit](#41-fluxo-do-processo-de-ponta-a-ponta).
- Para quem está conectado, o menu do comprador mostra **Eventos**, **Meus kits**, **Meus ingressos** e **Carrinho**. Perfil e **Sair** ficam no menu da conta ([HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md)).

### B01 · Vitrine e busca (HU-040, HU-041)

> No MVP a vitrine lista os eventos sem busca nem filtros; busca e filtros ficam para a Release 2 (usuário, 09/12/2026).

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
│ Seg, 15/03/2027 · 21:00 · Arena Centro, BH   │
│ [📅 Adicionar à agenda] [↗ Compartilhar]     │
├──────────────────────────────────────────────┤
│ Sessão: [Seg 15/03 · 21:00 ▾]                │
│ Ingresso do espetáculo · lugar livre         │
│ Inteira                  R$ 80,00  [− 1 +]   │
│ Meia-entrada             R$ 40,00  [− 1 +]   │
│   + taxa de conveniência de 10%              │
│ Cupom aplicado: VIP20 (−20%)      [Remover]  │
├──────────────────────────────────────────────┤
│ Sobre · Local · Política · Produtor          │
├──────────────────────────────────────────────┤
│ 2 ingressos · R$ 108,00          [Continuar] │
└──────────────────────────────────────────────┘
```
- Situação do ingresso por texto (Disponível, Últimos ingressos, Esgotado), não só por cor.
- **Continuar** valida a disponibilidade e inicia a reserva quando o comprador está conectado. Para o visitante, abre **Entrar ou criar conta**.
- Um link com `?cupom=` preenche o código. O desconto aparece após a validação na conta do comprador.
- O exemplo supõe taxa de conveniência de 10% configurada na produtora (S01). Sem taxa, o padrão da Expressar, a linha da taxa não aparece.

### B03 · Ingressos

- É a própria lista de ingressos da **B02** com os seletores `[− n +]`.
- Respeita mín./máx. por pedido (sem limite por CPF); ao esgotar a capacidade da sessão, o ingresso mostra "Esgotado" e oferece a lista de espera (Release 3).

### B04 · Entrar ou criar conta (HU-001, HU-002)

| Situação | O que acontece após entrar |
|---|---|
| O visitante escolheu **Continuar** | Retoma o carrinho e valida a disponibilidade para iniciar a reserva. |
| O visitante tentou aplicar um cupom | Retoma o carrinho com o código preenchido para validação. A reserva começa quando o comprador continua. |

### B05 · Dados dos participantes (HU-051, HU-016)

> Perguntas de inscrição ([HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md)) ficam para a Release 2 (usuário, 09/12/2026).

```
┌──────────────────────────────────────────────┐
│ ⏱ Seus ingressos estão reservados por 04:32  │
│ ① Ingressos ✓ · ② Participantes · ③ Pagamento               │
├──────────────────────────────────────────────┤
│ Ingresso 1 · Inteira · 15/03 21:00           │
│ [x] Usar meus dados                          │
│ Nome [Maria Souza____]                       │
│ E-mail [maria@...____]                       │
│ Tamanho da camiseta * [M ▾]   (pergunta do evento)│
│                                              │
│ Ingresso 2 · Meia-entrada · 15/03 21:00      │
│ Nome [__________]                            │
│ E-mail [__________]                          │
│ ⚠ Meia-entrada: leve o documento que comprove│
│   o direito no dia do evento.                │
├──────────────────────────────────────────────┤
│ [Voltar]  Total R$ 108,00  [Ir para pagamento]  │
└──────────────────────────────────────────────┘
```
- O comprador chega aqui logado ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)): entrou com e-mail e senha ou login social, ou criou a conta. `[x] Usar meus dados` preenche com os dados da conta.
- Por ingresso: nome e e-mail do participante; o CPF fica vinculado ao do comprador e não é pedido ([HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)). Cada participante recebe o próprio ingresso.

### B06 · Pagamento (HU-052 a HU-055)

```
┌──────────────────────────────────────────────┐
│ ⏱ 03:05   ① Ingressos ✓ · ② Participantes ✓ · ③ Pagamento   │
├──────────────────────────────────────────────┤
│ Resumo                                       │
│ Inteira                       R$  80,00      │
│ Meia-entrada                  R$  40,00      │
│ Taxa de conveniência          R$  12,00      │
│ Cupom VIP20                  −R$  24,00      │
│ Total                         R$ 108,00      │
│ [Tenho um cupom]                             │
├──────────────────────────────────────────────┤
│ (•) Pix — confirmação após o pagamento                │
│ ( ) Cartão de crédito — até 12x              │
│     Parcelas: [ 7x de R$ 17,55 ▾]            │
│     7 parcelas de cerca de R$ 17,55 · total R$ 122,87         │
│     (acréscimo de 13,77%)                    │
│     1x–6x sem juros (ex.: 3x de R$ 36,00)    │
│     7x–12x com acréscimo (12x: R$ 132,57)    │
│     [Pagar no site do banco (C6)]            │
│                                              │
│ [Voltar]                       [Gerar Pix]                                  │
│  ▢▢▢ QR Code   [Copiar código Pix]           │
│  Aguardando pagamento · pague até 16:47      │
│  (antes do QR: "Gerando o Pix…" e, em erro,  │
│   "Não foi possível gerar o Pix" [Tentar de  │
│   novo] [Pagar com cartão])                  │
└──────────────────────────────────────────────┘
```
- Como na B02, o exemplo supõe taxa de conveniência de 10%. Sem taxa (padrão da Expressar), a linha não aparece.
- Cupom inválido, expirado ou esgotado (inclusive o último uso levado por outra compra): mensagem com o motivo, o cupom sai e a tela mostra o **total recalculado**. Não há confirmação gratuita com cupom recusado: com total acima de R$ 0,00, o comprador escolhe o pagamento.
- Pix: o vencimento é o prazo para pagar do pedido (`pagamento_expira_em`, padrão 15 min depois de gerar o Pix, configurável nas regras de venda, [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) e [HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)). A tela mostra o horário ("pague até 16:47") e a contagem regressiva. Até o QR chegar, o pedido segue reservado e vale a contagem da reserva. Recusa: "Não foi possível gerar o Pix" com **Tentar de novo** ou outro meio. Sem resposta do banco: "Gerando o Pix…" com **Tentar de novo**, que repete a mesma cobrança, sem duplicar ([HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md)).
- Cupom de kit com outro cupom, ou na Meia: "Cupom não disponível para esta compra"; o cupom de kit não é aplicado ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
- Só aparecem os meios de pagamento aceitos para ingressos (S02, [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)).
- Cartão: o comprador escolhe as parcelas aqui e paga num link do C6 ([HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)); o cartão é digitado no site do banco e não passa pelo Gestão de Shows.
- Parcelas do cartão: cada opção mostra parcela, acréscimo e total antes de pagar (CDC). Até o "sem juros até", o valor do pedido; acima, total = (pedido + tarifa) ÷ (1 − (taxa base + adicional × N)), com as taxas do contrato C6 em S02 ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). Para um ingresso Inteira de R$ 80,00 com os padrões: "7x de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)". O link do C6 sai sempre com `juros_por=loja` e parcelas fixas.
- Com total de R$ 0,00, recalculado no servidor ao confirmar, a etapa final exibe o resumo e o botão **Confirmar ingresso**. A confirmação dispensa a escolha de um meio de pagamento ([HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md)).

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
- Um QR Code assinado por ingresso; Pix confirmado pelo aviso de pagamento da Cobranca-API.
- `[Adicionar à carteira]` é da Release 3 ([HU-064](historias/EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md)).
- Se a emissão ainda estiver em andamento ou precisar ser reprocessada, **Meus ingressos** mostra **Emitindo ingresso**. Se o envio por e-mail falhar depois da emissão, o ingresso continua disponível na conta ([HU-122](historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md)).

### B08 · Meus ingressos (HU-060)

| Estado | O que o comprador vê e pode fazer |
|---|---|
| **Aguardando pagamento** | Vê a situação do pedido e as instruções do meio escolhido. |
| **Emitindo ingresso** | Vê que o pedido está confirmado e aguarda a emissão. |
| **Disponível** | Pode abrir o ingresso para entrada, baixar o PDF ou consultar o comprovante de pagamento, quando houver. |

### B10 · Carrinho com vários eventos (HU-050, HU-052)

O carrinho é um por conta. **Adicionar ao carrinho** em qualquer sessão da vitrine (B01) junta ingressos de sessões e eventos diferentes num só pedido e num só pagamento (usuário, 09/12/2026). A tela agrupa os ingressos por evento e sessão; cada ingresso tem **Tenho um cupom**, e cada código aplicado aparece abaixo como "Cupom aplicado a N ingressos", com **Remover**. O resumo mostra o subtotal de cada evento, os descontos e o total. Antes de ir para o pagamento, o comprador aceita a política de **cada** evento do pedido ([HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)).

| Estado | O que o comprador vê |
|---|---|
| Cupons em ingressos diferentes | DESCONTO100 com 100% (última vaga da faixa) e 20%, cupom de kit de 100% e DESCONTO20 no Recital; total R$ 158,00 |
| Cupom de outro evento | "Este cupom não vale para o Recital Infantil Expressar 2026. Ele vale só no Festival Expressar 2026."; o botão vira **Corrija o cupom** |
| Falta aceitar política | "Marque o aceite desta política." em cada política não marcada |
| Pronto para pagar | Total, Pix ou cartão, e a reserva de 5 min dos lugares de todas as sessões |

<a href="../assets/telas/B10.png"><img src="../assets/telas/B10.png" alt="B10 · Carrinho com Festival e Recital, três cupons e duas políticas" width="720"></a>

### B09 · Ingresso para entrada (HU-056)

No celular, a tela destaca o QR Code, o participante, a sessão, o horário de abertura dos portões e o tipo de ingresso. Em pedidos com mais de um ingresso, indica a posição, como **1 de 3**. O ingresso salvo no aparelho pode ser aberto sem internet. Para um ingresso cancelado, a tela mostra a situação sem exibir o QR Code.

### 3.2 Cupom na compra (HU-052 / HU-134)

| Situação | Resposta da tela |
|---|---|
| Link com cupom | Preserva o código ao entrar na conta e atualiza o total depois de validá-lo. |
| Código informado manualmente | **Tenho um cupom** abre o campo para informar o código. O resumo mostra o desconto aplicado e permite remover o cupom. |
| Código inválido, vencido ou esgotado | Mostra o motivo e o total atualizado. O comprador decide se quer continuar. |
| Cupom de kit com vários usos | Aplica um uso por ingresso Inteira elegível. O mesmo pedido pode usar um código várias vezes ou combinar códigos de kit conforme o saldo. |
| Cupom de kit na Meia, ou segundo cupom no mesmo ingresso | Mostra **Cupom não disponível para esta compra**. Ingressos diferentes podem ter cupons diferentes, de kit ou promocionais. |
| Cupom com faixas | O desconto de cada ingresso depende da vaga da faixa (ex.: 100% na última vaga e 20% no seguinte); o resumo mostra quantos ingressos ficaram em cada faixa. |
| Cupom de outro evento, no carrinho com vários eventos | Mostra em qual evento o cupom vale; o ingresso fica sem desconto. |
| Último uso confirmado em outro pedido | Informa a indisponibilidade, mantém o ingresso no carrinho e permite revisar o novo total antes de pagar. |

Veja as [decisões da jornada do comprador](revisao-comprador.md) e o [comparativo com Sympla, Eventbrite e Odoo Eventos](../../README.md#referências-para-o-checkout).

---

## 4. Kits de ingressos (EP14)

Protótipo: quadros "K01–K03 · Kits (administrador)" e "K04–K07 · Kits (comprador)", na faixa "Venda de kits". A K07 é uma variação da tela Compra com desconto percentual e cartão em 10x. A opção **5 ingressos** na K06 simula cinco Inteiras de R$ 80,00 no mesmo pedido, com o cupom de 100% em três ingressos, o de 20% em um e um ingresso sem cupom: subtotal R$ 400,00, descontos R$ 256,00, total R$ 144,00, sem taxa de conveniência no exemplo. As capturas `K07-meia` (cupom de kit na Meia) e `K07-deslogado` (comprador sem login) mostram outros estados da mesma tela.

A venda de kits abre antes da venda de ingressos; cada uma abre e fecha separada, por botão ou por data ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). Exemplo 2026: kits de 20/09 a 20/10; ingressos a partir de 10/11.

Exemplo principal: **Kit Expressar** (definição do usuário, 03/12/2026): cada kit gera 2 cupons, um de 100% com 5 usos e um de X% com 10 usos; cada uso vale 1 ingresso Inteira do espetáculo (usuário, 04/12/2026); X definido no cadastro ou informado depois pelo administrador (K03, [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)). Enquanto houver desconto a definir, a venda de ingressos não abre (usuário, 04/12/2026). Sem reserva de lugares: o público senta em qualquer lugar.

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
    B1 --> B0["Login do comprador (HU-001)"]
    B0 --> B2["Checkout do kit · meios aceitos para kits · sem taxa"]
    B2 --> B3{"Pagamento confirmado?"}
    B3 -->|"não / expirou"| B9["Kit não vendido"]
    B3 -->|"sim"| B4["Cupons gerados · 1 por item do kit, com usos"]
    B4 --> B5["K05 · Meus kits: copiar link, enviar por e-mail ou WhatsApp"]
  end
  subgraph PART["Quem recebe o cupom"]
    B5 --> C1["K06 · Tela de compra (logado): sessão, Inteira e quantidade<br/>e inclui o cupom (o link já preenche)"]
    C1 --> C2{"Cupom válido?"}
    C2 -->|"usado, expirado, fora do período ou outro evento"| C3["Informar o motivo e revisar o carrinho"]
    C2 -->|"na Meia ou com outro cupom"| C3b["Cupom não disponível para esta compra"]
    C3 --> C1
    C3b --> C1
    C2 -->|"sim"| C4{"Tipo de desconto"}
    C4 -->|"100% (5 gratuitos do Kit Expressar)"| C5["Compra por R$ 0,00"]
    C4 -->|"percentual ou valor (R$)"| C6["Compra com desconto"]
    C5 --> C10["Dados do participante"]
    C6 --> C10
    C10 --> C12["Confirmar pedido gratuito ou aguardar pagamento"]
    C12 --> C11["Emitir ingresso e registrar o uso do cupom"]
  end
  A6 -.->|"desconto definido libera a venda de ingressos"| C1
  C11 --> D1["Check-in normal"]
```

### 4.2 Estados do cupom de kit

```mermaid
stateDiagram-v2
  [*] --> Disponivel: kit pago (N usos ou ilimitado)
  [*] --> DescontoADefinir: kit pago, item a definir
  DescontoADefinir --> Disponivel: administrador define o valor
  Disponivel --> Disponivel: pedido confirmado gasta usos (restam usos)
  Disponivel --> Esgotado: pedido confirmado gasta o último uso
  Esgotado --> Disponivel: pedido cancelado devolve usos
  Disponivel --> Expirado: fim da validade ou das vendas (usos restantes)
  Disponivel --> Cancelado: kit estornado
  Disponivel --> Finalizado: administrador ou produtor regera o código vazado (novo código com os usos restantes, HU-183)
  Finalizado --> [*]
  DescontoADefinir --> Cancelado: kit estornado
  Esgotado --> [*]
  Expirado --> [*]
  Cancelado --> [*]
```

### 4.3 Telas

| Tela | O que faz | HUs |
|---|---|---|
| K01 · Kits do evento | Lista de kits com vendidos, usos gastos e restantes, status e indicadores (só informação; cada cupom vale para qualquer sessão) | [HU-167](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md) |
| K02 · Novo kit (painel lateral) | Cadastro livre de itens, com atalho opcional "Preencher com um exemplo" (o primeiro é o Kit Expressar), itens com quantidade, tipo de desconto, validade e "desconto extra" (cupom só na Inteira), resumo em texto | [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md) |
| K03 · Definir desconto pendente | Alerta de desconto pendente (ex.: X% do Kit Expressar) e confirmação do valor; a venda de ingressos só abre depois da definição | [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md) |
| K04 · Kits e pacotes (comprador) | Cartões dos kits na página do evento, compra logado e sem taxa de conveniência | [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md) |
| K05 · Meus kits | Um cupom por item do kit com o saldo de usos ("2 de 5 usados · restam 3"), quem usou, copiar código ou link, usar, enviar | [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) |
| K06 · Compra de ingressos | Compra em 3 etapas (Ingressos → Participantes → Pagamento) com total visível e Voltar; o visitante monta o carrinho, e cupom ou continuar pedem login (carrinho gravado, sem reserva até continuar); campo de cupom (código ou link que já preenche), desconto em R$ ou %, R$ 0,00 com cupom de 100%, erros de cupom (não há cupom a definir: a venda de ingressos só abre com os descontos definidos) | [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) |
| K07 · Compra com cartão parcelado | A mesma tela com cupom de % e cartão em 10x: parcela, acréscimo e total antes de pagar no link do C6 | [HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) |

### 4.4 O que mais seria necessário

Lacunas encontradas ao montar o fluxo. As marcadas **antes do MVP** mudam regra de negócio ou dinheiro e precisam de decisão antes de construir.

**Regras de negócio — antes do MVP**
1. ~~**Cupom de 100% não usado.**~~ Decidido em 04/12/2026: cupom não usado até o fim das vendas expira, sem reembolso nem crédito ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).
2. ~~**Preço de referência do desconto.**~~ Decidido em 04/12/2026: o desconto percentual incide sobre o preço do ingresso no momento da compra ([HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)). Não existe lote (04/12/2026).
3. ~~**Meia-entrada.**~~ Decidido em 04/12/2026: o cupom de kit vale só na Inteira; na Meia, "Cupom não disponível para esta compra" ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)). Por isso, o cupom de kit não afeta o máximo de Meias.
4. ~~**Arrependimento e reembolso (CDC art. 49).**~~ Decidido em 04/12/2026: o kit só é reembolsado inteiro e só se nenhum uso dos cupons foi feito; não há reembolso parcial ([HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
5. ~~**Evento cancelado ou adiado.**~~ Decidido: no cancelamento, o kit só é reembolsado se nenhum uso dos cupons foi feito ([HU-018](historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md), [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)); ingressos comprados com cupom seguem a regra dos ingressos. No adiamento, ingressos e cupons de kit continuam válidos para a nova data ([HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md)).
6. **Preço do Kit Expressar.** O protótipo usa R$ 400,00 (fictício); confirmar o preço real. ~~Kit de graça~~ decidido em 04/12/2026: cortesia é feita via cupom ou via kit emitido sem cobrança ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md), [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md)).
7. ~~**Cupom de desconto extra (ex.: 10% do Exemplo 1).**~~ Decidido em 04/12/2026: o kit gera um cupom por item com quantidade de usos ou ilimitado; o 10% do Exemplo 1 é ilimitado e vale em várias compras, cada uso para 1 Inteira ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).

**Segurança e controle**
8. ~~**Limite por CPF.**~~ Decidido em 04/12/2026: sem limite por CPF ([HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)).
9. ~~**Cupom vazado.**~~ Decidido em 04/12/2026: o comprador não cancela cupom; fala com a organização, e o administrador regera o código, finaliza o anterior e emite outro com os usos restantes ([HU-183](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)).
10. **Papéis.** Quem pode definir um desconto pendente e estornar kits: só o administrador ou também o financeiro? Registrar na auditoria ([HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).

**Financeiro e fiscal**
11. **Receita do kit no borderô.** Como o valor do kit entra no relatório de vendas, na conciliação e na base de impostos (ISS) e de direitos autorais (ECAD)? Sugestão: ratear o preço do kit entre os ingressos.
12. **Nota fiscal / recibo** do kit para empresas que compram pacotes.
13. ~~**Parcelamento no cartão** para kits caros.~~ Decidido: o kit é pago pelos meios aceitos para kits em S02 (Pix e cartão em até 12x; boleto na Release 2), configurados separadamente dos meios do ingresso ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md)).

**Comunicação**
14. E-mails novos: compra do kit com os cupons, desconto definido (item a definir), lembrete de usos restantes (7 dias e 1 dia antes do fim das vendas; decidido, [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).

**HUs sugeridas a partir disto:** lembretes de cupons não usados (item 14) — incluído na [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) (04/12/2026).

---

## 5. Pontos em aberto para UX

1. Painel lateral (C02) ou página inteira no celular? Sugestão: tela cheia abaixo de 768 px.
2. Formato do código gerado automaticamente (prefixo pelo nome do evento?).
3. ~~Publicação sem conta de recebimento para eventos **gratuitos**: confirmar que é permitida.~~ Decidido em 04/12/2026: publicar não exige a conta; ela é exigida para abrir a venda de kits e, se houver ingresso pago, a de ingressos ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md)).
## 6. Validação dos wireframes com produtores

**Situação:** sessões pendentes. Realizar a rodada com **3 a 5 produtores** antes de avançar para o protótipo de alta fidelidade.

Convidar pessoas que organizam eventos e operam a venda de ingressos. Incluir, se possível, alguém da Expressar com experiência na venda antecipada de kits. Reservar cerca de **30 minutos por pessoa**, em sessões individuais. Usar um festival e dados fictícios. Pedir que a pessoa pense em voz alta e apresentar as tarefas sem indicar qual botão usar.

| Tarefa apresentada ao produtor | O que observar |
|---|---|
| Prepare um festival com duas sessões em locais diferentes, Inteira e Meia. Deixe a publicação agendada. | Se encontra o assistente, identifica onde configurar a capacidade e entende quando o evento ficará visível. |
| Crie um cupom promocional de 20% válido apenas para Inteira e encontre o link para compartilhar. | Se configura a elegibilidade, confere o desconto e encontra o link. |
| Configure um kit com cinco usos de 100% e dez usos de 20%. Faça a venda do kit começar antes da venda dos ingressos. | Se diferencia a quantidade de usos de cada cupom, as datas de venda e o efeito da compra do kit. |
| No celular, abra o link de um cupom de 100% como visitante e simule a compra de uma Inteira. | Se entende a entrada na conta, a retomada do carrinho, o total de R$ 0,00 e onde encontrar o QR Code. |

Para cada tarefa, registrar **concluiu sozinho**, **concluiu com ajuda** ou **não concluiu**. Anotar a tela, a ação esperada, o que aconteceu e o impacto. Quando o wireframe for estático, o facilitador pode trocar de tela após a ação indicada pelo participante, sem sugerir a próxima ação. A simulação do checkout com produtores serve para avaliar a clareza do fluxo e pode orientar uma rodada posterior com compradores.

**Critério proposto para avançar:** realizar as sessões, consolidar os achados, corrigir os bloqueios que impeçam a publicação, a configuração de cupons e kits ou a confirmação do pedido, e repetir as tarefas afetadas nos wireframes revisados. Registrar as melhorias menores para a próxima versão.
