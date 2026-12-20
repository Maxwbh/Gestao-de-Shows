# HU-067 — Ingressos em meu nome · S · NV

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** participante que ganhou um ingresso comprado por outra pessoa, **quero** ver esse ingresso na minha conta, **para** abrir o QR Code na portaria sem procurar o e-mail.

**Pedido do usuário** (19/12/2026): Maria (maria@email.com.br) cria a conta e vê o ingresso que o João comprou para ela. Hoje ela não vê: Meus ingressos ([HU-060](HU-060-meus-ingressos.md)) lista só os pedidos de quem comprou, e a Maria abre o ingresso pelo link do e-mail ([HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).

<!-- app -->
**Na aplicação** (20/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): com o e-mail confirmado, Meus ingressos mostra também os ingressos em seu nome comprados por outra pessoa, com o selo "Comprado por" e o primeiro nome de quem comprou; sem confirmar, aparece o aviso para confirmar o e-mail. O ingresso aberto pela participante não mostra o pedido e diz "Comprado por Maria. Para cancelar ou trocar, fale com quem comprou." O e-mail do ingresso convida a criar a conta (cadastro já com o e-mail) ou a entrar. **Ainda não:** a troca de conta quando o e-mail é corrigido pela [HU-061](HU-061-editar-dados-do-participante.md), que ainda não existe; a regra já segue o e-mail gravado no ingresso.

<a href="../../../imagens/aplicacao/APP-113-ingressos-em-meu-nome.png"><img src="../../../imagens/aplicacao/APP-113-ingressos-em-meu-nome.png" alt="Meus ingressos da participante com o selo Comprado por" width="720"></a>
<a href="../../../imagens/aplicacao/APP-114-ingresso-da-participante.png"><img src="../../../imagens/aplicacao/APP-114-ingresso-da-participante.png" alt="Ingresso aberto pela participante" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- **Vínculo pelo e-mail:** o ingresso aparece na conta cujo e-mail é igual ao e-mail do participante, sem diferença de maiúsculas, minúsculas e espaços. Vale para ingressos comprados antes ou depois de a conta existir; nada é copiado, a lista é montada na hora.
- **Só com e-mail confirmado** ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)): qualquer pessoa pode criar conta com o e-mail de outra. Antes da confirmação, Meus ingressos mostra "Confirme seu e-mail para ver os ingressos em seu nome", com o botão de reenviar o link.
- **Onde aparece:** em Meus ingressos, nos mesmos cartões por evento e sessão, com a etiqueta "Comprado por João". Os ingressos que a própria Maria comprou continuam como hoje.
- **Quais aparecem:** ingressos emitidos de pedidos pagos ou gratuitos, com a situação (Disponível, Utilizado, Cancelado ou Reembolsado). Pedidos em andamento do comprador (reservado, aguardando pagamento) não aparecem.
- **O que a participante pode fazer:** `Abrir ingresso` (tela Ingresso para entrada, com o QR Code) e `Baixar PDF`. A tela do ingresso aceita a participante logada, além do comprador e do link do e-mail.
- **O que fica com o comprador:** cancelar, pedir reembolso ([HU-063](HU-063-solicitar-cancelamento-reembolso.md)) e corrigir os dados do participante ([HU-061](HU-061-editar-dados-do-participante.md)). No ingresso, a participante lê "Comprado por João. Para cancelar ou trocar, fale com quem comprou."
- **Privacidade:** a participante vê só o primeiro nome do comprador. Não vê valor pago, meio de pagamento, cupom, número do pedido nem os outros ingressos do mesmo pedido.
- **Sem repetição:** se o comprador é também o participante, o ingresso aparece uma vez, na compra dele.
- **E-mail corrigido:** quando o comprador corrige o e-mail do participante ([HU-061](HU-061-editar-dados-do-participante.md)), o ingresso sai da conta do e-mail antigo e passa para a do novo na mesma hora. O QR Code não muda.
- **E-mail do ingresso** ([HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)): para participante que não é o comprador, o e-mail traz "Crie sua conta com este e-mail para ver o ingresso no site", com o cadastro já preenchido com o e-mail. Se a conta já existe, o texto vira "Entre na sua conta para ver o ingresso".
- **Fora desta HU:** cupons de kit (o titular é sempre quem comprou o kit, [HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)) e transferência para outra pessoa ([HU-062](HU-062-transferir-ingresso.md)).
- **Portaria:** nada muda; o QR Code é o mesmo do e-mail e do PDF.
