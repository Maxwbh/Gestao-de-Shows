# HU-035 — Cortesias · M · SY/OD

[Índice das HUs](../README.md) · [EP04 — Ingressos](README.md)

**Como** produtor, **quero** dar cortesias a convidados, **para** convidar pessoas sem cobrar.

> Decisão do usuário (04/12/2026): **cortesia é feita via cupom ou via kit**. Não existe um ingresso de cortesia separado.

<!-- telas -->
**Tela no protótipo:** E03 Cortesias

<a href="../../../imagens/prototipo/E03.png"><img src="../../../imagens/prototipo/E03.png" alt="E03 · Cortesias" width="720"></a>

<a href="../../../imagens/prototipo/E03-kit.png"><img src="../../../imagens/prototipo/E03-kit.png" alt="E03 · Cortesia via kit sem cobrança" width="720"></a>

<a href="../../../imagens/prototipo/C01-cortesia.png"><img src="../../../imagens/prototipo/C01-cortesia.png" alt="C01 · Cupons de cortesia na lista de Cupons" width="720"></a>

<a href="../../../imagens/prototipo/K01-emitir.png"><img src="../../../imagens/prototipo/K01-emitir.png" alt="K01 · Emitir kit sem cobrança para a conta do comprador" width="720"></a>

<a href="../../../imagens/prototipo/K01-emitir-sem-conta.png"><img src="../../../imagens/prototipo/K01-emitir-sem-conta.png" alt="K01 · E-mail sem conta de comprador" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): E03 Cortesias

<a href="../../../imagens/prototipo-administracao/E03.png"><img src="../../../imagens/prototipo-administracao/E03.png" alt="E03 · Cortesias (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): aba `Cortesias` do painel do evento. `Emitir e enviar` cria o cupom de cortesia (100% na Inteira, uso único, nominal ao nome e e-mail, código como `MOSTRA-CORT-K7P2`) e manda o e-mail com o código e o link da página com o cupom preenchido. Na compra, só a conta com o e-mail convidado usa o cupom; outra conta vê "Cupom de cortesia de outra pessoa". A lista mostra todas as cortesias do evento, inclusive usadas e canceladas, com a situação Enviado, Não enviado (falha no e-mail), Usado (com o pedido), Pausado, Cancelado ou Expirado. `Reenviar`, `Pausar`, `Retomar` e `Cancelar` (com confirmação, só enquanto não foi usada) vão para a auditoria. O Financeiro só consulta. O kit emitido sem cobrança está na aba Kits ([HU-163](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md)).

<a href="../../../imagens/aplicacao/APP-45-cortesias.png"><img src="../../../imagens/aplicacao/APP-45-cortesias.png" alt="Cortesias na aplicação" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- **Via cupom:** a cortesia é um cupom de 100%, de uso único e nominal (nome, e-mail), na Inteira, válido em qualquer sessão. O convidado recebe o cupom por e-mail, entra com a conta de comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)) e compra o ingresso por R$ 0,00 na tela de compra normal. O cupom de cortesia aparece também na lista de Cupons (C01), com o tipo "Cortesia", onde pode ser pausado ou cancelado. Todos os cupons de cortesia do evento aparecem, inclusive os já usados (usuário, 04/12/2026).
- Situação do cupom de cortesia: **Enviado** (aguardando a compra do convidado), **Usado**, **Pausado**, **Cancelado** ou **Expirado** (usuário, 04/12/2026).
- **Via kit:** o administrador emite um kit sem cobrança (R$ 0,00) para a **conta de comprador** do titular, buscada pelo e-mail; sem conta, não emite e pede que a pessoa crie a conta no site (usuário, 04/12/2026). O kit emitido usa 1 kit do estoque do kit, **conta como kit vendido** (venda é venda, independente do preço; entra com R$ 0,00 no valor pago) e fica na auditoria (usuário, 04/12/2026). Os cupons seguem as regras do kit ([HU-160](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a [HU-165](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
- A cortesia não reserva lugar: o ingresso só ocupa a capacidade da sessão quando o convidado compra com o cupom.
- Não há limite separado de cortesias; o limite é a quantidade de cupons emitidos.
- O cupom de cortesia pode ser cancelado enquanto não for usado. Cupom não usado até o fim das vendas expira.
- Relatório e lista de participantes marcam a origem "Cortesia" (cupom de cortesia ou kit emitido sem cobrança); não gera receita.
