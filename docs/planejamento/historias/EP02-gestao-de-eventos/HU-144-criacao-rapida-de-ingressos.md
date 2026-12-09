# HU-144 — Criação rápida de ingressos · M · SY/NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** gerar ingressos com poucos cliques, **para** não configurar cada um manualmente.

<!-- telas -->
**Tela no protótipo:** T04 Assistente ⓷ Ingressos

<a href="../../../assets/telas/T04.png"><img src="../../../assets/telas/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../../../assets/telas/T04-lista.png"><img src="../../../assets/telas/T04-lista.png" alt="T04-lista · Ingressos do evento (lista)" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Modelos Gratuito, Inteira + Meia e Só inteira: preenchem o formulário e nada é salvo sem Salvar ingresso.

<a href="../../../assets/app/APP-08-ingresso-modelo.png"><img src="../../../assets/app/APP-08-ingresso-modelo.png" alt="Modelo Inteira + Meia aplicado" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Modelos prontos: "Gratuito", "Inteira + Meia", "Só inteira". O modelo **preenche o formulário do ingresso** ([HU-030](../EP04-ingressos/HU-030-tipos-de-ingresso.md)); o produtor revisa e clica em `Salvar ingresso`.
- Num ingresso pago, a meia-entrada vem ligada por padrão (50% da inteira; máximo de Meias vazio, sem limite — ver [HU-032](../EP04-ingressos/HU-032-meia-entrada.md)).
- **Não existe lote** (usuário, 04/12/2026): não há gerador de lotes nem virada de preço; cada ingresso tem um preço só.
- Ingressos podem ser reordenados por arrastar e soltar e duplicados.
