# HU-183 — Regerar cupom de kit vazado · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** administrador ou produtor, **quero** substituir um cupom de kit que vazou por um código novo com os usos que faltam, **para** proteger o titular sem perder o saldo dele.

> Decisão do usuário (04/12/2026): "O administrador busca o cupom vazado, clica em Regerar, informa o motivo; o novo cupom é gerado com os usos faltantes e o antigo é Finalizado."

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Buscar cupom de kit` na aba Kits do painel do evento, com usos, titular mascarado e a lista de usos. `Regerar` (Administrador e Produtor) mostra o efeito, exige o motivo, finaliza o código antigo e cria o novo com os usos restantes, com o e-mail "Cupom de kit substituído" ao titular e o registro na auditoria. Uso reservado que volta passa para o código novo.

<a href="../../../imagens/aplicacao/APP-109-buscar-cupom-de-kit.png"><img src="../../../imagens/aplicacao/APP-109-buscar-cupom-de-kit.png" alt="Buscar cupom de kit" width="720"></a>
<a href="../../../imagens/aplicacao/APP-110-regerar-cupom.png"><img src="../../../imagens/aplicacao/APP-110-regerar-cupom.png" alt="Regerar cupom: efeito e motivo" width="720"></a>
<a href="../../../imagens/aplicacao/APP-111-cupom-regerado.png"><img src="../../../imagens/aplicacao/APP-111-cupom-regerado.png" alt="Cupom regerado" width="720"></a>
<a href="../../../imagens/aplicacao/APP-112-meus-kits-regerado.png"><img src="../../../imagens/aplicacao/APP-112-meus-kits-regerado.png" alt="Meus kits depois da regeração" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** K08 Buscar cupom e Regerar

<a href="../../../imagens/prototipo/K08.png"><img src="../../../imagens/prototipo/K08.png" alt="K08 · Buscar cupom de kit: usos, titular e Regerar" width="720"></a>

<a href="../../../imagens/prototipo/K08-regerar.png"><img src="../../../imagens/prototipo/K08-regerar.png" alt="K08 · Regerar cupom: consequências e motivo obrigatório" width="720"></a>

<a href="../../../imagens/prototipo/K08-regerado.png"><img src="../../../imagens/prototipo/K08-regerado.png" alt="K08 · Código antigo Finalizado e novo com os usos restantes" width="720"></a>

<a href="../../../imagens/prototipo/K05-regerado.png"><img src="../../../imagens/prototipo/K05-regerado.png" alt="K05 · Meus kits depois da regeração" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Quem regera:** Administrador e Produtor ([HU-005](../EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)) (usuário, 04/12/2026). Financeiro e Portaria não veem o botão.
- **Buscar cupom** (Kits): pelo código, mostra kit, titular (nome e e-mail mascarado), desconto, usos ("2 de 5 usados · restam 3"), situação e a lista de usos (data, quem usou, sessão e pedido).
- **Regerar** abre um diálogo com o efeito: o código antigo fica **Finalizado** e não aceita novos usos; os usos já feitos e os ingressos emitidos continuam válidos; um código novo, com os usos restantes, vai para a conta do titular, que recebe e-mail.
- **Motivo** obrigatório; sem ele, o botão "Regerar cupom" fica desativado.
- Uso em pedido aguardando pagamento já conta como usado (fica reservado). Com o código antigo: se o pedido for pago, o uso vale; se expirar, o uso volta para o código novo.
- O código antigo mostra "Finalizado · substituído por <novo código> em dd/mm/aaaa por <usuário>"; em "Meus kits" ([HU-164](HU-164-cupons-do-kit.md)) o titular vê o antigo como Finalizado e o novo como Disponível.
- Só cupom com usos restantes pode ser regerado; Esgotado, Expirado, Cancelado e Finalizado não mostram o botão.
- A regeração fica na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)) com quem fez, a hora, o motivo, o código antigo e o novo.

```gherkin
Cenário: Regerar cupom vazado
  Dado o cupom EXPR26-A3F8L (100%) com 2 de 5 usos feitos
  Quando o administrador busca o código, clica em "Regerar" e informa o motivo "Código divulgado em grupo de WhatsApp"
  Então EXPR26-A3F8L fica "Finalizado" e recusa novos usos
  E um novo código com 3 usos de 100% vai para a conta do titular, com e-mail
  E o uso já pago e o pedido aguardando pagamento continuam valendo; se o pedido expirar, o uso volta para o novo código
  E a auditoria registra o motivo, o código antigo e o novo
```
