# HU-056 — Confirmação do pedido e envio do ingresso · M · SY/OD

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** receber e-mail de confirmação com os ingressos (PDF e link) contendo QR Code único, **para** apresentar na entrada.

<!-- telas -->
**Tela no protótipo:** B09 Ingresso para entrada

<a href="../../../assets/telas/B09.png"><img src="../../../assets/telas/B09.png" alt="B09 · Ingresso para entrada (1 de 3)" width="720"></a>

<a href="../../../assets/telas/B09-meia.png"><img src="../../../assets/telas/B09-meia.png" alt="B09 · Ingresso de Meia com aviso do documento" width="720"></a>

<a href="../../../assets/telas/B09-usado.png"><img src="../../../assets/telas/B09-usado.png" alt="B09 · Ingresso usado" width="720"></a>

<a href="../../../assets/telas/B09-cancelado.png"><img src="../../../assets/telas/B09-cancelado.png" alt="B09 · Ingresso cancelado, sem QR Code" width="720"></a>

<a href="../../../assets/telas/B09-offline.png"><img src="../../../assets/telas/B09-offline.png" alt="B09 · Ingresso para entrada sem internet (salvo no aparelho)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- QR Code assinado (não adivinhável), um por ingresso.
- Cada participante recebe seu próprio ingresso no e-mail informado.
- **Ingresso para entrada** (Abrir ingresso, em "Meus ingressos" ou pelo link do e-mail): tela própria para o celular, com o QR Code grande e centralizado, nome do participante, evento, sessão (data, hora e abertura dos portões), local, tipo (Inteira ou Meia) e código curto do ingresso para a busca manual ([HU-071](../EP08-check-in-e-credenciamento/HU-071-check-in-manual.md)). Com Meia, o aviso "Leve o documento que comprova a meia-entrada".
- A tela mostra a situação em texto: "Válido para a entrada", "Usado em DD/MM às HH:MM" ou "Cancelado". Ingresso cancelado não mostra o QR Code.
- Com vários ingressos no pedido, o comprador passa de um para outro na mesma tela, com a indicação "1 de 3".
- **Baixar PDF** fica disponível assim que o ingresso é emitido, antes do dia do evento, com a dica "Baixe o PDF para abrir sem internet". O PDF tem o mesmo conteúdo, para imprimir ou abrir sem conexão.
- **Ingresso salvo no aparelho (sem internet)** (usuário, 04/12/2026): os dados da tela "Ingresso para entrada" (QR Code assinado, participante, evento, sessão, local, tipo, código curto e situação) ficam gravados localmente no celular do comprador, para abrir na portaria mesmo sem conexão.
  - A gravação acontece quando o comprador abre "Meus ingressos" ou o ingresso com internet, depois da emissão; não é preciso fazer nada além disso.
  - Sem conexão, "Meus ingressos" e "Ingresso para entrada" abrem com os ingressos salvos e a linha "Salvo neste aparelho · atualizado em DD/MM às HH:MM".
  - A situação mostrada offline é a da última atualização. A validação vale na portaria, pelo QR assinado ([HU-070](../EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md)): ingresso cancelado ou já usado depois da gravação é recusado na leitura.
  - Ao voltar a conexão, a tela atualiza a situação e os dados salvos. Ao sair da conta (Sair), os ingressos salvos no aparelho são apagados.
  - Só os ingressos ficam salvos. O Comprovante de pagamento, os pedidos aguardando pagamento e os pedidos anteriores precisam de conexão (usuário, 04/12/2026).
  - Ingresso nunca aberto naquele aparelho com internet não está salvo: o e-mail e "Meus ingressos" recomendam abrir o ingresso antes de ir ao evento.
- O **Comprovante de pagamento** é separado do ingresso e não serve para entrar.
- Ingresso transferido ([HU-062](../EP07-area-do-participante/HU-062-transferir-ingresso.md)): no aparelho de quem transferiu, ao atualizar, o ingresso salvo passa a "Transferido" e o QR Code some; offline, o QR antigo é recusado na portaria (revisão do comprador, 09/12/2026).
