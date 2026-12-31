# HU-040 — Página inicial / vitrine · M · SY

[Índice das HUs](../README.md) · [EP05 — Vitrine e Descoberta](README.md)

**Como** visitante, **quero** ver os eventos publicados, os próximos primeiro, **para** descobrir shows.

<!-- telas -->
**Tela no protótipo:** B01 Eventos

<a href="../../../imagens/prototipo/B01.png"><img src="../../../imagens/prototipo/B01.png" alt="B01 · Eventos (comprador logado)" width="720"></a>

<a href="../../../imagens/prototipo/B01-deslogado.png"><img src="../../../imagens/prototipo/B01-deslogado.png" alt="B01 · Eventos para visitante" width="720"></a>

<a href="../../../imagens/prototipo/B01-conta.png"><img src="../../../imagens/prototipo/B01-conta.png" alt="B01 · Menu da conta" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Vitrine em `/`: eventos publicados, públicos e com sessão futura, pela data da próxima sessão, com a capa e `Escolher ingressos` como ação de cada cartão (`Ver evento e kits` no evento só idealizado). Sem filtros, como no MVP (a busca veio no lote 4, abaixo). No protótipo (`B01`), cada sessão tem a mesma ação principal, `Escolher ingressos`, e a política fica em `Ver política de cancelamento`; o aceite é pedido na compra. Em 18/12/2026 (lote 4): busca por evento, local ou cidade, com a contagem e `Limpar busca`; cada cartão mostra também o local e a cidade.

<a href="../../../imagens/aplicacao/APP-20-vitrine.png"><img src="../../../imagens/aplicacao/APP-20-vitrine.png" alt="Vitrine" width="720"></a>
<!-- /app -->

**Critérios de aceite** (usuário, 04/12/2026)
- A página inicial do comprador abre em **Eventos**, com a lista pública disponível antes do login. Selecionar um evento abre sua página com sessões e ingressos conforme a disponibilidade das vendas.
- A lista mostra os eventos publicados, os próximos primeiro, com imagem de capa, nome, datas das sessões, local e o estado da venda de ingressos em texto ("Ingressos à venda", "Em breve").
- **Duas vitrines independentes** (usuário, 30/12/2026): esta é a vitrine de **Eventos** (ingressos), em `/`; a de **Kits** fica em `/VendaKit/` ([HU-197](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md)). Esta vitrine não mostra kits, e evento sem data e local (só kits) não aparece nela.
- O cabeçalho para visitantes oferece **Eventos**, **Kits** e **Entrar**. Depois do login, a navegação principal oferece **Eventos**, **Meus kits** e **Meus ingressos**. Perfil e **Sair** ficam no menu da conta. A área do comprador usa essa navegação também no celular. O comprador não vê nenhuma tela da administração.
- Ao entrar a partir de uma compra, retornar ao fluxo iniciado, mantendo o evento, a oferta e o cupom quando aplicável. Ao entrar pela vitrine, retornar à lista de eventos.
- Sem busca, filtros nem categorias no MVP (Release 2, [HU-041](HU-041-busca-e-filtros.md)) (revisão do comprador, 09/12/2026).
