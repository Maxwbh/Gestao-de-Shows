# HU-130 — Criação rápida de cupom · M · SY

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** produtor/marketing, **quero** criar um cupom informando só código e desconto, **para** lançar uma promoção na hora.

<!-- telas -->
**Tela no protótipo:** C02 Cupom rápido · C04 Cupom criado

<a href="../../../imagens/prototipo/C02.png"><img src="../../../imagens/prototipo/C02.png" alt="C02 · Cupom rápido" width="720"></a>

<a href="../../../imagens/prototipo/C04.png"><img src="../../../imagens/prototipo/C04.png" alt="C04 · Cupom criado" width="720"></a>

<a href="../../../imagens/prototipo/T05-cupom.png"><img src="../../../imagens/prototipo/T05-cupom.png" alt="T05-cupom · Novo cupom com "Vale para"" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Cupom de lançamento aberto pela revisão, com o evento já escolhido: código com `Gerar código`, desconto em % ou R$ por ingresso, Vale para, e em "Mais opções" limite de usos e validade. Código único sem diferenciar maiúsculas. O resumo mostra o efeito em cada preço; a revisão e a prévia aplicam o desconto só no tipo escolhido. A lista geral e o link com cupom aplicado vieram em 18/12/2026.

<a href="../../../imagens/aplicacao/APP-13-cupom.png"><img src="../../../imagens/aplicacao/APP-13-cupom.png" alt="Novo cupom de lançamento" width="720"></a>

**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): além do cupom de lançamento da revisão (09/12/2026), `Painel › Cupons › Novo cupom` (ou `Novo cupom` no topo do evento, já com o evento marcado) cria o cupom com evento, código (`Gerar código` sugere a partir do nome do evento), desconto e Vale para; o resumo em texto acompanha cada envio. Salvo, a tela mostra o código e o link da página com o cupom para copiar.

<a href="../../../imagens/aplicacao/APP-69-cupom-novo.png"><img src="../../../imagens/aplicacao/APP-69-cupom-novo.png" alt="Novo cupom no painel" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): C01 Cupons promocionais

<a href="../../../imagens/prototipo-administracao/C01.png"><img src="../../../imagens/prototipo-administracao/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Botão "Criar cupom" na tela do evento e na lista de cupons.
- Campos obrigatórios: código e desconto. Os padrões são: válido para todos os ingressos do evento, sem limite de usos, válido até o fim das vendas.
- Botão "Gerar código" sugere um código legível (ex.: `SHOW10-K7P2`).
- No formulário aberto pelo assistente ou pelo painel do evento, o evento já vem selecionado. Na lista geral, o produtor escolhe o evento antes de salvar.
- **Vale para**: Inteira e Meia (padrão), Só Inteira ou Só Meia. O resumo antes de salvar mostra o efeito (ex.: "Inteira R$ 80,00 → R$ 72,00 · Meia R$ 40,00 sem desconto"), e o resumo da revisão (T05) e a prévia do comprador (T06) aplicam o desconto só no tipo escolhido.
- Validade, limites de uso e restrição por ingresso ficam em “Mais opções”. O resumo anterior ao salvamento mostra o desconto, o evento e a validade e sinaliza quando não há limite de usos.
- O código é único na produtora, sem distinção de maiúsculas e minúsculas. Em caso de duplicidade, o formulário mantém os dados e permite corrigir ou gerar outro código.
- Depois de salvar, o produtor pode copiar o código. Para um evento já publicado, também pode copiar o link com o cupom aplicado ([HU-134](HU-134-link-com-cupom-aplicado.md)).
