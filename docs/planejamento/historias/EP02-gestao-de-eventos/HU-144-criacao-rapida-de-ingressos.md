# HU-144 — Criação rápida de ingressos · M · SY/NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** gerar ingressos com poucos cliques, **para** não configurar cada um manualmente.

<!-- telas -->
**Tela no protótipo:** T04 Assistente ⓷ Ingressos

<a href="../../../imagens/prototipo/T04.png"><img src="../../../imagens/prototipo/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../../../imagens/prototipo/T04-lista.png"><img src="../../../imagens/prototipo/T04-lista.png" alt="T04-lista · Ingressos do evento (lista)" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Modelos Gratuito, Inteira + Meia e Só inteira: preenchem o formulário e nada é salvo sem Salvar ingresso. Em 10/12/2026: a etapa começa com `Configurar ingressos` ou `Configurar depois`; cada modelo diz o que carrega; o formulário mostra o essencial e o resto fica em Mais opções; com o formulário aberto, o botão principal é `Salvar ingresso e continuar`. Em 18/12/2026: com ingresso salvo, os modelos ficam recolhidos em "Adicionar outro ingresso a partir de um modelo".

<a href="../../../imagens/aplicacao/APP-08-ingresso-modelo.png"><img src="../../../imagens/aplicacao/APP-08-ingresso-modelo.png" alt="Modelo Inteira + Meia aplicado" width="720"></a>
<a href="../../../imagens/aplicacao/APP-32-ingresso-agora-ou-depois.png"><img src="../../../imagens/aplicacao/APP-32-ingresso-agora-ou-depois.png" alt="Configurar ingressos ou Configurar depois" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- A etapa começa com duas ações: **Configurar ingressos** (mostra os modelos) e **Configurar depois** (vai à revisão; a página pode ser publicada e a venda de ingressos fica fechada até haver um ingresso) (revisão de UX, 10/12/2026).
- Modelos prontos: "Gratuito", "Inteira + Meia", "Só inteira" e "Em branco". O modelo **preenche o formulário do ingresso** ([HU-030](../EP04-ingressos/HU-030-tipos-de-ingresso.md)); o produtor revisa e clica em `Salvar ingresso`.
- **Cada modelo diz o que carrega antes da escolha** (revisão de UX, 10/12/2026), para o produtor prever o resultado:
  - Gratuito: R$ 0,00, sem meia-entrada.
  - Inteira + Meia: meia ligada, 50% da inteira, todos os tipos de meia aceitos, máximo de Meias vazio (sem limite — ver [HU-032](../EP04-ingressos/HU-032-meia-entrada.md)).
  - Só inteira: um preço só, sem meia-entrada.
  - Em branco: sem meia-entrada; ao ligar a meia, ela vem com 50% e todos os tipos.
- O formulário mostra o essencial (nome, preço da inteira, meia ligada ou não, quantidade por sessão); descrição, regras da meia, limite por pedido, período de vendas e visibilidade ficam em **Mais opções**, que abre sozinho quando há erro num desses campos.
- **Nada se perde ao seguir:** com o formulário aberto, o botão principal é `Salvar ingresso e continuar`, e `Salvar e sair` também salva o ingresso. Se houver erro, a etapa não avança e mostra o campo a corrigir.
- **Não existe lote** (usuário, 04/12/2026): não há gerador de lotes nem virada de preço; cada ingresso tem um preço só.
- Ingressos podem ser reordenados por arrastar e soltar e duplicados.
