# HU-197 — Vitrine de kits (/VendaKit) · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** comprador, **quero** ver todos os kits à venda numa vitrine própria, **para** comprar um pacote para meu grupo.

> **Origem (usuário, 30/12/2026):** substitui a antiga HU-168 "Kits na página do evento", que deixou de existir: "não existe venda de kit no evento". "KIT é uma venda. Evento é outra. Os dois não existem na mesma página." "São 2 vitrines independentes: Kits e Eventos (Ingressos)." A vitrine de eventos é a [HU-040](../EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md); esta é a de kits. As telas K04 do protótipo abaixo são da versão anterior, com os kits na página do evento, e valem só como referência do cartão e da compra.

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
**Na aplicação** (17/12/2026, ainda na página do evento; [o que já foi desenvolvido](../../../aplicacao/README.md)): seção "Kits e pacotes" na página do evento com preço, cupons e usos, economia sobre a Inteira (só com ingresso cadastrado), janela de uso, "O kit não reserva lugar" e quantos restam; esgotado, fora do período ou venda fechada em texto. `Comprar kit` leva ao login e volta ao kit; a tela de compra tem quantidade (até 10 e até o estoque), total, aceite das regras (com "Data e local ainda não definidos" sem sessão) e os dados da conta. Pagamento só por Pix por enquanto.

<a href="../../../imagens/aplicacao/APP-57-kits-na-pagina.png"><img src="../../../imagens/aplicacao/APP-57-kits-na-pagina.png" alt="Kits na página do evento" width="720"></a> <a href="../../../imagens/aplicacao/APP-58-comprar-kit.png"><img src="../../../imagens/aplicacao/APP-58-comprar-kit.png" alt="Comprar kit" width="720"></a>

Desde 30/12/2026 a vitrine de kits fica em `/VendaKit/`, fora da página do evento e da vitrine de eventos, com o cartão enxuto e "Como funciona?" e "Detalhes" recolhidos (ver os critérios). A prévia do evento tem os botões `Ingressos` e `Kits`.
<!-- /app -->

**Critérios de aceite**
- **Vitrine própria** (30/12/2026): a vitrine de kits fica em `/VendaKit/`, independente do evento e da vitrine de eventos (`/`), numa página com todos os kits à venda. O topo do site tem `Eventos` e `Kits`, um para cada vitrine. Cada evento com kits é um bloco com as imagens (galeria), o nome, a data e o local, e os cartões dos kits; o endereço não leva o nome do evento, mas a página continua dizendo de qual evento são os cupons.
- **Sem kits no evento:** a página do evento e a vitrine de eventos mostram só sessões e ingressos, sem nenhuma menção a kit.
- **Endereços:** `/e/<evento>/kits/` e `/vendakit/` levam ao `/VendaKit/` (no bloco do evento), para não quebrar links já enviados. Evento só por link ([HU-148](../EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md)) fica fora da lista e entra pelo link do evento (`?evento=<endereço>`). Evento sem kits à venda responde "não encontrada" no endereço antigo.
- **Página enxuta** (30/12/2026): o cartão mostra nome, situação, preço, economia, cupons, "O kit não reserva lugar", quantos restam e `Comprar kit`. "Como funciona?" (os 3 passos e o aviso de conta) e os "Detalhes" de cada kit (preço sem taxa, cupons por kit, janela de uso, reserva de lugar, descrição, desconto a definir, data e local a anunciar) ficam recolhidos. O contato do produtor fica numa linha no fim.
- O cartão traz composição, preço, economia em relação aos ingressos avulsos e validade dos cupons (validade em "Detalhes").
- O cartão do kit mostra o **preço total**, os **cupons com os usos** (Kit Expressar: "2 cupons: 100% para 5 ingressos + 20% para 10 ingressos"; com o percentual a definir, "desconto a definir antes da abertura da venda de ingressos") e a **janela de uso** dos cupons (da abertura da venda de ingressos até o fim das vendas) (matriz de UX do comprador, 04/12/2026).
- Desde o início fica claro que **comprar o kit libera cupons, não ingressos**: o cartão diz "O kit não reserva lugar" e os detalhes completam: "Cada uso do cupom compra 1 ingresso Inteira na sessão que você escolher." O ingresso com QR Code só existe depois da compra para uma sessão ([HU-165](HU-165-aplicar-cupons-de-kit-na-compra.md)).
- Na venda antecipada, informar antes do pagamento que o kit ajuda a financiar a produção do espetáculo. Mostrar nome, preço e condições do kit, com o aviso de que data e local serão definidos após essa etapa.
- **Evento sem data e local** (usuário, 10/12/2026): o bloco do evento mostra "Data e local a definir" e os detalhes do kit, "A data e o local serão anunciados depois da venda dos kits. Você recebe um e-mail quando forem definidos." Esse evento não tem página de evento: o link dele leva ao `/VendaKit/` (30/12/2026). Sem ingresso cadastrado, a economia em reais não aparece; o cartão mostra só os cupons e os percentuais.
- Kit esgotado ou fora do período de venda aparece como tal, por texto.
- O comprador pode comprar **mais de um kit no mesmo pedido**, até o estoque do kit; recebe os cupons de cada kit (ex.: 2 Kits Expressar = 4 cupons, 2 de 100% com 5 usos e 2 de 20% com 10 usos) (usuário, 04/12/2026).
- "Comprar kit" leva ao login quando o comprador não está logado e volta ao mesmo kit depois de entrar ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](../EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)).
- Antes de pagar, o comprador vê o resumo do kit e aceita as regras do kit (cupons expiram no fim das vendas; reembolso só sem nenhum uso) (revisão do comprador, 09/12/2026): cupons que vai receber (ex.: 100% com 5 usos + 20% com 10 usos), que cada uso vale 1 Inteira em qualquer sessão, a partir de quando os cupons podem ser usados (abertura da venda de ingressos), o preço sem taxa e a regra de reembolso (só se nenhum cupom for usado). Com o evento sem data e local, o resumo traz "Data e local ainda não definidos" entre as regras aceitas; se o evento for cancelado, vale a política de cancelamento do evento ([HU-018](../EP02-gestao-de-eventos/HU-018-cancelar-evento.md)) (usuário, 10/12/2026).
