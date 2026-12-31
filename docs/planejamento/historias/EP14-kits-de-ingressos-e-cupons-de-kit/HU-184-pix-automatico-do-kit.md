# HU-184 — Pix Automático do kit · G · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** comprador de kit, **quero** pagar o kit em parcelas mensais pelo Pix Automático do Banco Central, **para** dividir o valor sem cartão de crédito.

> Decisões do usuário (21/12/2026): "Pix Automático do BC"; só na venda de **kits**; a 1ª parcela é paga no QR que também autoriza a recorrência (Jornada 3 do BACEN); os cupons saem **depois da 1ª parcela**; **até 6x**, mensal, configurável na conta de recebimento, e a última parcela vence pelo menos 7 dias antes da 1ª sessão.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Pix Automático` na Conta de recebimento (C6, 2 a 6 parcelas) e no pagamento do kit, com as parcelas que cabem antes da 1ª sessão; QR da 1ª parcela que autoriza as próximas; cupons após a 1ª; beat que agenda cada parcela no banco 3 dias antes; parcela em atraso suspende os cupons, manda e-mail e mostra `Pagar parcela com Pix` em Meus kits; reembolso limitado ao pago e recorrência cancelada.

<a href="../../../imagens/aplicacao/APP-121-kit-pix-automatico.png"><img src="../../../imagens/aplicacao/APP-121-kit-pix-automatico.png" alt="Pagamento do kit com Pix Automático em 3x" width="720"></a>
<a href="../../../imagens/aplicacao/APP-122-kit-pix-automatico-qr.png"><img src="../../../imagens/aplicacao/APP-122-kit-pix-automatico-qr.png" alt="QR da 1ª parcela, que autoriza as próximas" width="720"></a>
<a href="../../../imagens/aplicacao/APP-123-kit-pix-automatico-pago.png"><img src="../../../imagens/aplicacao/APP-123-kit-pix-automatico-pago.png" alt="1ª parcela paga e cupons do kit" width="720"></a>
<a href="../../../imagens/aplicacao/APP-124-meus-kits-parcela-em-atraso.png"><img src="../../../imagens/aplicacao/APP-124-meus-kits-parcela-em-atraso.png" alt="Meus kits: parcela em atraso e cupom suspenso" width="720"></a>
<a href="../../../imagens/aplicacao/APP-125-pagar-parcela-com-pix.png"><img src="../../../imagens/aplicacao/APP-125-pagar-parcela-com-pix.png" alt="Pagar parcela com Pix" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- **Configuração** ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)): "Pix Automático" na venda de kits, com "Parcelas no máximo" de 2 a 6. Só no C6, o único banco em que a Cobranca-API validou o Pix Automático; nos outros bancos a opção fica desativada com o motivo.
- **Na compra do kit** (K04, [HU-163](HU-163-vender-ou-emitir-o-kit.md)): o meio "Pix Automático · em até Nx" aparece ao lado do Pix e do cartão quando a conta permite e o pedido cabe em pelo menos 2 parcelas. As parcelas oferecidas param no máximo configurado e na regra da 1ª sessão: a última vence pelo menos 7 dias antes dela. Evento sem sessão com data: vale só o máximo.
- **Valores:** parcelas iguais em centavos; o ajuste dos centavos fica na 1ª parcela. A tela mostra "1ª parcela agora de R$ X + N−1 parcelas mensais de R$ Y, de dd/mm/aaaa a dd/mm/aaaa".
- **Adesão (Jornada 3):** o QR é um só: paga a 1ª parcela e autoriza as próximas no app do banco do comprador. Sem pagar no prazo para pagar, o pedido expira como o Pix comum e a recorrência é cancelada no banco.
- **Cupons após a 1ª parcela:** paga a 1ª parcela, o pedido é confirmado e os cupons são gerados e enviados como no Pix à vista ([HU-164](HU-164-cupons-do-kit.md)).
- **Próximas parcelas:** a aplicação agenda cada cobrança no banco 3 dias antes do vencimento (o BACEN pede pelo menos 2). O banco debita no vencimento e tenta de novo até 3 vezes em 7 dias.
- **Parcela não paga:** depois das tentativas do banco, os cupons do kit ainda sem uso ficam **Suspensos** (não valem na compra de ingressos) e o comprador recebe e-mail com "Pagar parcela com Pix". Paga a parcela, os cupons voltam a Disponível. Ingressos já emitidos com os cupons continuam válidos.
- **Meus kits** ([HU-164](HU-164-cupons-do-kit.md)): mostra "Pix Automático · parcela 2 de 4 paga · próxima em dd/mm/aaaa" e a parcela em atraso com o botão de pagar.
- **Cancelamento:** cancelar o kit ([HU-063](../EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)) ou o evento cancela a recorrência no banco e as parcelas ainda não cobradas.
- **Avisos do banco:** os eventos `pix_automatico.recorrencia` e `pix_automatico.cobranca` da Cobranca-API chegam assinados (HMAC) no mesmo endereço do Pix e são idempotentes.

**Limites conhecidos**
- Na homologação do C6 a Jornada 3 respondeu 2xx, mas o QR composto (pagamento + autorização) não foi comprovado: a resposta trouxe `tipoJornada: AGUARDANDO_DEFINICAO`. Sem o QR composto o banco recusa e o comprador vê "Não foi possível gerar o Pix Automático", com o Pix à vista disponível.
- Sicoob, Inter e Itaú não estão validados para o Pix Automático na Cobranca-API.

```gherkin
Cenário: Kit em 4 parcelas pelo Pix Automático
  Dado o kit "Família Expressar" de R$ 400,00 e a 1ª sessão em 20/05/2027
  E a conta de recebimento no C6 com Pix Automático até 6x
  Quando a compradora compra em 21/12/2026 e escolhe "Pix Automático em 4x"
  Então vê "1ª parcela agora de R$ 100,00 + 3 parcelas mensais de R$ 100,00, de 21/01/2027 a 21/03/2027"
  E paga a 1ª parcela no QR, que autoriza as próximas
  E recebe os cupons do kit
  Quando a parcela de 21/02/2027 não é paga depois das tentativas do banco
  Então os cupons sem uso ficam Suspensos e ela recebe "Pagar parcela com Pix"
  Quando paga a parcela
  Então os cupons voltam a Disponível
```
