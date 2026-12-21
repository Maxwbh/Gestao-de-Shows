# HU-122 — Recuperar falhas de emissão e entrega · M · NV

[Índice das HUs](../README.md) · [EP13 — Confirmação, emissão e entrega](README.md)

**Como** comprador, **quero** acessar meu ingresso mesmo quando o envio por e-mail falhar, **para** conseguir apresentá-lo na entrada.

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Falha na emissão e falha no e-mail ficam registradas em separado, com o motivo e o número de tentativas (visíveis em `/suporte/`, com a ação Reprocessar emissão e e-mail). A cada 5 minutos o worker retoma emissões paradas há mais de 2 minutos e reenvia e-mails que falharam, sem trocar o código nem o QR e sem mandar o mesmo e-mail duas vezes. Com o e-mail falho, Meus ingressos avisa "Não conseguimos enviar o e-mail. Seu ingresso está aqui." e o ingresso abre normalmente.

<a href="../../../imagens/aplicacao/APP-28-meus-ingressos.png"><img src="../../../imagens/aplicacao/APP-28-meus-ingressos.png" alt="Meus ingressos com Abrir ingresso e Baixar PDF" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Um pedido confirmado exibe o estado da emissão. Assim que o ingresso é emitido, o comprador autorizado pode baixá-lo em Meus ingressos ([HU-060](../EP07-area-do-participante/HU-060-meus-ingressos.md)).
- Falhas de geração e envio ficam registradas separadamente e podem ser reprocessadas. A nova tentativa preserva o identificador e o QR Code de qualquer ingresso já emitido.
- Se o e-mail falhar em definitivo, o comprador ainda pode baixar o ingresso emitido e a equipe autorizada consegue identificar o motivo do erro.
