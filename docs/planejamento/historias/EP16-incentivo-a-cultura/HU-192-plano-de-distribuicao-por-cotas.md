# HU-192 — Plano de distribuição por cotas · S · NV

[Índice das HUs](../README.md) · [EP16 — Incentivo à cultura](README.md)

**Como** produtor, **quero** montar o plano de distribuição do evento incentivado e acompanhar cada cota, **para** cumprir os percentuais aprovados e não descobrir o problema só na prestação de contas.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): meta × realizado por sessão e no total, preço médio, meia de estudante, parte de cada patrocinador, sobras, sessões exclusivas, cortesia com cota e exportação em PDF e CSV; os avisos não bloqueiam a venda.

<a href="../../../imagens/aplicacao/APP-135-evento-incentivado-e-plano.png"><img src="../../../imagens/aplicacao/APP-135-evento-incentivado-e-plano.png" alt="Aba Incentivo com o plano de distribuição" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- A aba do evento "Incentivo" mostra, por sessão e no total, a quantidade estimada de ingressos e, para cada cota da regra, a meta (quantidade e %) e o realizado.
- O realizado é calculado pelo que o sistema já registra:
  - ingressos vendidos por preço;
  - cupons e kits de cortesia vinculados a uma cota ([HU-035](../EP04-ingressos/HU-035-cortesias.md), [HU-193](HU-193-cortesias-para-entidades.md));
  - meias por tipo.
- Cada cupom ou kit de cortesia do evento incentivado escolhe a cota a que pertence: patrocinador, proponente ou social.
- O sistema avisa, sem bloquear a venda:
  - preço médio do inteiro acima do teto;
  - ingresso da cota popular com preço acima do máximo;
  - cota mínima abaixo da meta perto do fim das vendas;
  - cota máxima ultrapassada;
  - percentual de meia de estudante abaixo do mínimo.
- Uma sessão exclusiva pode ser marcada como sessão de uma cota (por exemplo, sessão social). Ela conta inteira para aquela cota.
- O plano pode ser exportado em CSV e PDF, com as datas em dd/mm/aaaa hh:mm.
