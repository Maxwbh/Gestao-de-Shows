# HU-194 — Borderô por sessão · S · NV

[Índice das HUs](../README.md) · [EP16 — Incentivo à cultura](README.md)

**Como** produtor ou financeiro, **quero** emitir o borderô de cada sessão, **para** comprovar a bilheteria e o público na prestação de contas e no fechamento com o local.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): aba **Borderô** no painel do evento, por sessão ou o evento todo, com ingressos válidos por tipo e preço, cortesias, reembolsos, resultado da bilheteria e público pelo check-in. PDF para assinar e CSV. "Parcial" antes do fim da sessão; cada download fica na auditoria. Os dados do projeto incentivado (marcas, número) entram com a [HU-191](HU-191-evento-incentivado.md).

<a href="../../../imagens/aplicacao/APP-107-bordero.png"><img src="../../../imagens/aplicacao/APP-107-bordero.png" alt="Borderô da sessão" width="720"></a>
<a href="../../../imagens/aplicacao/APP-108-bordero-pdf.png"><img src="../../../imagens/aplicacao/APP-108-bordero-pdf.png" alt="PDF do borderô para assinar" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- O borderô da sessão mostra:
  - capacidade;
  - ingressos por tipo (inteira e cada meia), preço unitário, quantidade e valor;
  - cortesias por cota, cupom e entidade;
  - kits usados;
  - receita bruta, descontos, acréscimo do cartão, reembolsos e resultado (pago − devolvido). As taxas do Pix e do cartão ficam no extrato do banco: o sistema não as conhece, como em Financeiro › Recebimentos;
  - público presente pelo check-in, com a hora do primeiro e do último check-in.
- Vale também para eventos sem incentivo. No incentivado, o cabeçalho traz as marcas, o número do projeto e o proponente.
- Opções de exportação: PDF para assinar (campos de assinatura do produtor e do responsável pelo local) e CSV.
- O borderô consolidado do evento soma todas as sessões.
- Emitir o borderô antes do fim da sessão mostra a marca "Parcial" e a data e hora da emissão.
