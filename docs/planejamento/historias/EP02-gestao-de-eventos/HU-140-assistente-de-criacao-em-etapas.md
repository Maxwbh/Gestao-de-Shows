# HU-140 — Assistente de criação em etapas · M · SY

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** criar o evento por um assistente com poucas etapas, **para** não me perder em um formulário longo.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico · T03 Assistente ⓶ Data e local · T04 Assistente ⓷ Ingressos · T05 Assistente ⓸ Revisar e publicar

<a href="../../../imagens/prototipo/T02.png"><img src="../../../imagens/prototipo/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<a href="../../../imagens/prototipo/T03.png"><img src="../../../imagens/prototipo/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<a href="../../../imagens/prototipo/T04.png"><img src="../../../imagens/prototipo/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../../../imagens/prototipo/T05.png"><img src="../../../imagens/prototipo/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../../../imagens/prototipo/T03-definir-depois.png"><img src="../../../imagens/prototipo/T03-definir-depois.png" alt="T03 · Data e local com Definir depois (evento só idealizado)" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Assistente com as quatro etapas, `Pré-visualizar` no topo, Voltar, Salvar e sair, Próximo; Meus eventos leva de volta à etapa em que o rascunho parou. Falta o salvamento automático ([HU-141](HU-141-salvamento-automatico-de-rascunho.md)). Em 10/12/2026, a etapa Ingresso passou a começar com `Configurar ingressos` ou `Configurar depois`, que leva direto à revisão. Em 18/12/2026, Meus eventos passou a mostrar a próxima sessão e a quantidade, com filtros de situação e período e a busca guardada ao voltar de um evento.

<a href="../../../imagens/aplicacao/APP-02-meus-eventos.png"><img src="../../../imagens/aplicacao/APP-02-meus-eventos.png" alt="Meus eventos" width="720"></a>

<a href="../../../imagens/aplicacao/APP-02-meus-eventos-filtros.png"><img src="../../../imagens/aplicacao/APP-02-meus-eventos-filtros.png" alt="Meus eventos filtrado por situação e período" width="720"></a>
<a href="../../../imagens/aplicacao/APP-12-revisar.png"><img src="../../../imagens/aplicacao/APP-12-revisar.png" alt="Etapa Revisar e publicar" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): T01 Meus eventos

<a href="../../../imagens/prototipo-administracao/T01.png"><img src="../../../imagens/prototipo-administracao/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Etapas: **1. Básico** (nome, categoria — no MVP vem escolhida a categoria **Base** (usuário, 09/12/2026), [HU-179](../EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) —, imagens do carrossel) → **2. Data e local** (local escolhido ou cadastrado ali mesmo, com capacidade; várias sessões; ou **Definir depois**, para o evento só idealizado) → **3. Ingresso** (lista e formulário do ingresso do espetáculo, Inteira e Meia, em qualquer lugar; resumo por sessão) → **4. Revisar e publicar** (resumo, checklist, cupom opcional com "Vale para").
- Barra de progresso mostrando a etapa atual; é possível voltar sem perder dados.
- Apenas os campos essenciais aparecem por padrão; os avançados (classificação, perguntas, política, visibilidade) ficam em "Mais opções", com valores padrão sensatos.
- Validação acontece no campo, ao sair dele, com mensagem que diz como corrigir.
- O botão “Criar evento” abre o assistente diretamente na lista de eventos. É possível selecionar um local já cadastrado ou incluir nome e endereço no próprio fluxo.
- **Caminho mais curto do primeiro evento** (revisão de UX, 10/12/2026): Básico → Data e local (uma sessão) → Ingresso com **Configurar depois** → Revisar → Publicar. Com nome, categoria, imagem e sessão válida, o produtor publica a página e vê, junto ao botão, quais vendas ficam fechadas ([HU-012](HU-012-publicar-evento.md)).
- **Evento só idealizado** (usuário, 10/12/2026): a etapa Data e local começa com **Informar data e local** e **Definir depois**. "Definir depois" avança sem sessão e avisa "A página pode ser publicada e vender kits; a venda de ingressos só abre depois de informar data, local e capacidade." No Básico, informe apenas o nome. O sistema aplica a categoria Base e permite adicionar a capa depois ([HU-012](HU-012-publicar-evento.md)). Caminho da Expressar: Básico → Data e local com **Definir depois** → Ingresso com **Configurar depois** → Revisar → Publicar → criar o kit e abrir a venda de kits ([HU-160](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). Depois da venda dos kits, o administrador volta à etapa Data e local pela edição do evento.
- A etapa Ingressos começa com duas ações, **Configurar ingressos** e **Configurar depois**, e oferece a criação do primeiro ingresso sem sair do assistente ([HU-144](HU-144-criacao-rapida-de-ingressos.md)). A etapa de revisão oferece o atalho opcional “Criar cupom” ([HU-130](../EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)) e retorna à revisão após salvar ou fechar o formulário.
- Se a publicação exigir ajustes, o produtor volta diretamente à etapa correspondente pelo checklist ([HU-143](HU-143-checklist-de-publicacao.md)). Na edição posterior, as abas usam as mesmas seções do assistente.
