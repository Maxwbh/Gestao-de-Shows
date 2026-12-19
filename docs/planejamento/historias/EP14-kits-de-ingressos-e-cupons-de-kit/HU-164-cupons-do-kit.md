# HU-164 — Cupons do kit · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** titular de um kit, **quero** receber um cupom para cada item do kit, com a quantidade de usos, **para** comprar os ingressos ou passar o código às pessoas que vão ao evento.

<!-- telas -->
**Tela no protótipo:** K05 Meus kits

<a href="../../../imagens/prototipo/K05.png"><img src="../../../imagens/prototipo/K05.png" alt="K05 · Meus kits: um cartão por cupom, com saldo de usos e quem usou" width="720"></a>

<a href="../../../imagens/prototipo/K05-antes-abertura.png"><img src="../../../imagens/prototipo/K05-antes-abertura.png" alt="K05 · Antes da abertura da venda de ingressos" width="720"></a>

<a href="../../../imagens/prototipo/K05-regerado.png"><img src="../../../imagens/prototipo/K05-regerado.png" alt="K05 · Código antigo Finalizado e novo código com 3 usos" width="720"></a>

<a href="../../../imagens/prototipo/S05-kit-aberta.png"><img src="../../../imagens/prototipo/S05-kit-aberta.png" alt="S05 · E-mail "Venda de ingressos aberta" para titulares de kit" width="720"></a>

<a href="../../../imagens/prototipo/K05-aguardando.png"><img src="../../../imagens/prototipo/K05-aguardando.png" alt="K05 · Pedido de kit aguardando pagamento, com Pagar agora" width="720"></a>

<a href="../../../imagens/prototipo/K05-expirado.png"><img src="../../../imagens/prototipo/K05-expirado.png" alt="K05 · Pedido de kit com pagamento expirado" width="720"></a>

<a href="../../../imagens/prototipo/K05-idealizado.png"><img src="../../../imagens/prototipo/K05-idealizado.png" alt="K05 · Meus kits aguardando a abertura da venda de ingressos, com data e local a definir" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (11/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): só o e-mail "Venda de ingressos aberta", na 1ª abertura da venda de ingressos, a cada titular com usos restantes: códigos Disponíveis, usos restantes e o link da página do evento com o cupom, que fica preenchido no carrinho. Envio que falha é retomado pelo worker a cada 5 minutos, até 5 tentativas. Desde 17/12/2026, os cupons são gerados na confirmação do pagamento ou na emissão sem cobrança: 1 por item, com o prefixo do kit (ex.: `MOSTRA-Z2N2J`), os usos do item, só na Inteira, com o titular; o item a definir gera o cupom em "Desconto a definir", que não pode ser usado. O titular recebe o e-mail "Cupons do kit" com os códigos. **Meus kits** (17/12/2026) lista os kits pagos ou emitidos sem cobrança com os cupons, desconto, usos e situação (Disponível, Desconto a definir, Esgotado…); com a venda de ingressos aberta, `Usar cupom` abre a página do evento com o código preenchido.

<a href="../../../imagens/aplicacao/APP-61-meus-kits.png"><img src="../../../imagens/aplicacao/APP-61-meus-kits.png" alt="Meus kits" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- **Um cupom por item do kit, com usos** (usuário, 04/12/2026): código único por kit vendido, com a quantidade de usos do item ou ilimitado (o Kit Expressar gera 2: 100% com 5 usos e X% com 10 usos). Cada uso vale **um** ingresso Inteira. Os usos podem ser gastos no mesmo pedido (vários ingressos com o mesmo código) ou em várias compras, até acabarem. Outro comprador do mesmo kit recebe outros códigos.
- Antes de abrir a venda de ingressos, mostrar **Aguardando abertura da venda de ingressos** em Meus kits. Se ainda não houver sessão, informar **Data e local a definir**. O titular pode consultar e compartilhar o código nesse período, e o uso fica disponível quando a venda de ingressos abrir.
- **Quem usa:** qualquer pessoa com o código, com a própria conta de comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)), até acabarem os usos. Pedido não pago ou expirado devolve os usos.
- **Último uso disputado** (usuário, 04/12/2026): dois pedidos confirmados ao mesmo tempo com o último uso — o servidor aceita só o primeiro, de forma atômica. O outro comprador vê "O último uso deste cupom acabou de ser usado em outro pedido. Seu pedido não foi feito; o ingresso continua no carrinho sem o cupom", com o resumo atualizado e as opções "Continuar sem o cupom" ou "Remover ingresso". Nada é cobrado.
- Cada cupom carrega a regra do item: desconto e validade. O cupom vale só na Inteira; na Meia, a tela mostra "Cupom não disponível para esta compra".
- **Um cupom por ingresso** (usuário, 09/12/2026): no mesmo ingresso, o cupom de kit não acumula com outro cupom ("Cupom não disponível para esta compra"). No mesmo pedido, ingressos diferentes podem ter cupons diferentes, de kit ou promocionais; o mesmo código pode ir em vários ingressos até acabar o saldo.
- Usos não gastos até o fim das vendas expiram (status Expirado), sem reembolso nem crédito, inclusive os de 100% (usuário, 04/12/2026).
- Em "Meus kits", os cupons **Disponíveis** ficam em destaque, no topo, com **Usar cupom** como ação principal; usados, expirados e cancelados ficam abaixo. "Usar cupom" abre a compra normal com o código preenchido. Se a venda de ingressos ainda estiver fechada, o botão dá lugar a "A venda de ingressos abre em dd/mm/aaaa hh:mm", quando a data é conhecida (matriz de UX do comprador, 04/12/2026). O titular também pode enviar o código a outras pessoas. Quem recebe precisa ter a própria conta de comprador para usar ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)).
- Em "Meus kits" o titular vê cada cupom com o saldo de usos (ex.: "2 de 5 usados · restam 3"), a situação (Disponível, Desconto a definir — só antes da abertura da venda de ingressos, Esgotado, Expirado, Cancelado, Finalizado — substituído por outro código, [HU-183](HU-183-regerar-cupom-de-kit-vazado.md)) e a lista de usos (data, quem usou, sessão e pedido), pode copiar o código ou o link de compra com o cupom aplicado ([HU-134](../EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md)), enviar por e-mail/WhatsApp e baixar a lista em CSV/PDF.
- **Cupom vazado ou com problema:** o comprador não cancela nem troca cupom. "Meus kits" mostra "Problema com um cupom? Fale com a organização", com o contato da produtora. O administrador resolve com **Regerar** ([HU-183](HU-183-regerar-cupom-de-kit-vazado.md)): o código antigo fica **Finalizado** e um novo código com os usos restantes vai para a conta do titular (usuário, 04/12/2026).
- **Lembrete de usos restantes** (usuário, 04/12/2026): e-mail automático ao titular **7 dias e 1 dia antes do fim das vendas** de ingressos, com cada código Disponível, os usos restantes e o link de compra com o cupom aplicado. Não envia se não houver usos restantes. O modelo do e-mail fica em Configurações ([HU-173](../EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md)).
- O código usa o prefixo definido no cadastro do kit (ex.: `EXPR26-G4T7K`), sem permitir adivinhar outros códigos.
- **Aviso de abertura da venda de ingressos** (usuário, 09/12/2026): quando a venda de ingressos abre (manual ou agendada, [HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md)), cada titular de kit recebe e-mail com os códigos Disponíveis, os usos restantes e o link de compra com o cupom aplicado.
- **Pedido de kit aguardando pagamento** (revisão do comprador, 09/12/2026): aparece no topo de "Meus kits" com o prazo e "Pagar agora"; expirado, mostra "Pagamento expirado · Comprar de novo". Os cupons só aparecem depois da confirmação.
