# HU-168 — Kits na página do evento · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** comprador, **quero** ver os kits públicos na página do evento, **para** comprar um pacote para meu grupo.

<!-- telas -->
**Tela no protótipo:** K04 Kits na página do evento

<a href="../../../imagens/prototipo/K04.png"><img src="../../../imagens/prototipo/K04.png" alt="K04 · Kits na página do evento" width="720"></a>

<a href="../../../imagens/prototipo/K04-quantidade.png"><img src="../../../imagens/prototipo/K04-quantidade.png" alt="K04 · Dois kits no mesmo pedido" width="720"></a>

<a href="../../../imagens/prototipo/K04-encerrada.png"><img src="../../../imagens/prototipo/K04-encerrada.png" alt="K04 · Venda de kits encerrada" width="720"></a>

<a href="../../../imagens/prototipo/K04-deslogado.png"><img src="../../../imagens/prototipo/K04-deslogado.png" alt="K04 · Visitante: entrar ou criar conta para comprar o kit" width="720"></a>

<a href="../../../imagens/prototipo/K04-regras.png"><img src="../../../imagens/prototipo/K04-regras.png" alt="K04 · Aceite das regras do kit antes de pagar" width="720"></a>

<a href="../../../imagens/prototipo/K04-idealizado.png"><img src="../../../imagens/prototipo/K04-idealizado.png" alt="K04 · Kits na página com Data e local a definir" width="720"></a>

<a href="../../../imagens/prototipo/K04-idealizado-regras.png"><img src="../../../imagens/prototipo/K04-idealizado-regras.png" alt="K04 · Aceite com data e local ainda não definidos" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): seção "Kits e pacotes" na página do evento com preço, cupons e usos, economia sobre a Inteira (só com ingresso cadastrado), janela de uso, "O kit não reserva lugar" e quantos restam; esgotado, fora do período ou venda fechada em texto. `Comprar kit` leva ao login e volta ao kit; a tela de compra tem quantidade (até 10 e até o estoque), total, aceite das regras (com "Data e local ainda não definidos" sem sessão) e os dados da conta. Pagamento só por Pix por enquanto.

<a href="../../../imagens/aplicacao/APP-57-kits-na-pagina.png"><img src="../../../imagens/aplicacao/APP-57-kits-na-pagina.png" alt="Kits na página do evento" width="720"></a> <a href="../../../imagens/aplicacao/APP-58-comprar-kit.png"><img src="../../../imagens/aplicacao/APP-58-comprar-kit.png" alt="Comprar kit" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Seção "Kits e pacotes" com composição, preço, economia em relação aos ingressos avulsos e validade dos cupons.
- O cartão do kit mostra o **preço total**, os **cupons com os usos** (Kit Expressar: "2 cupons: 100% para 5 ingressos + 20% para 10 ingressos"; com o percentual a definir, "desconto a definir antes da abertura da venda de ingressos") e a **janela de uso** dos cupons (da abertura da venda de ingressos até o fim das vendas) (matriz de UX do comprador, 04/12/2026).
- Desde o início fica claro que **comprar o kit libera cupons, não ingressos**: "O kit não reserva lugar. Cada uso do cupom compra 1 ingresso Inteira na sessão que você escolher." O ingresso com QR Code só existe depois da compra para uma sessão ([HU-165](HU-165-aplicar-cupons-de-kit-na-compra.md)).
- Na venda antecipada, informar antes do pagamento que o kit ajuda a financiar a produção do espetáculo. Mostrar nome, preço e condições do kit, com o aviso de que data e local serão definidos após essa etapa.
- **Evento sem data e local** (usuário, 10/12/2026): a página mostra "Data e local a definir" e, junto aos kits, "A data e o local serão anunciados depois da venda dos kits. Você recebe um e-mail quando forem definidos." Sem ingresso cadastrado, a economia em reais não aparece; o cartão mostra só os cupons e os percentuais.
- Kit esgotado ou fora do período de venda aparece como tal, por texto.
- O comprador pode comprar **mais de um kit no mesmo pedido**, até o estoque do kit; recebe os cupons de cada kit (ex.: 2 Kits Expressar = 4 cupons, 2 de 100% com 5 usos e 2 de 20% com 10 usos) (usuário, 04/12/2026).
- "Comprar kit" leva ao login quando o comprador não está logado e volta ao mesmo kit depois de entrar ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](../EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)).
- Antes de pagar, o comprador vê o resumo do kit e aceita as regras do kit (cupons expiram no fim das vendas; reembolso só sem nenhum uso) (revisão do comprador, 09/12/2026): cupons que vai receber (ex.: 100% com 5 usos + 20% com 10 usos), que cada uso vale 1 Inteira em qualquer sessão, a partir de quando os cupons podem ser usados (abertura da venda de ingressos), o preço sem taxa e a regra de reembolso (só se nenhum cupom for usado). Com o evento sem data e local, o resumo traz "Data e local ainda não definidos" entre as regras aceitas; se o evento for cancelado, vale a política de cancelamento do evento ([HU-018](../EP02-gestao-de-eventos/HU-018-cancelar-evento.md)) (usuário, 10/12/2026).
