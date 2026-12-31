# HU-071 — Check-in manual · M · SY

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** operador, **quero** buscar o participante por nome, CPF ou nº do pedido e confirmar a entrada, **para** quando o QR Code não puder ser lido.

<!-- telas -->
**Tela no protótipo:** P03 Portaria: busca manual

<a href="../../../imagens/prototipo/P03.png"><img src="../../../imagens/prototipo/P03.png" alt="P03 · Portaria: busca manual" width="720"></a>

<a href="../../../imagens/prototipo/P03-confirmar.png"><img src="../../../imagens/prototipo/P03-confirmar.png" alt="P03-confirmar · Busca manual: confirmar entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): P01 Check-in

<a href="../../../imagens/prototipo-administracao/P01.png"><img src="../../../imagens/prototipo-administracao/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): aba `Buscar` da tela de check-in: nome, CPF ou nº do pedido, só na sessão confirmada, com o CPF mascarado e a situação (Apto, Apto · conferir documento, Já entrou às hh:mm, Cancelado). `Confirmar entrada` grava com origem busca manual, com as mesmas regras do QR. O código curto digitado na leitura também conta como busca manual. O CPF mostrado é o do comprador (o participante não tem CPF próprio no MVP).

<a href="../../../imagens/aplicacao/APP-51-checkin-busca.png"><img src="../../../imagens/aplicacao/APP-51-checkin-busca.png" alt="Busca manual" width="260"></a>
<!-- /app -->

**Critérios de aceite**
- Busca por nome, CPF ou nº do pedido, só na sessão confirmada; o CPF aparece mascarado nos resultados.
- Antes de confirmar, a tela mostra nome do participante, sessão, tipo (Inteira ou Meia) e situação; a entrada só é registrada no botão **Confirmar entrada** (revisão da portaria, 04/12/2026).
- Mesmas regras da leitura por QR ([HU-070](HU-070-check-in-por-qr-code.md)): outra sessão, cancelado e já utilizado são recusados; QR e busca no mesmo ingresso geram uma única entrada.
- Com Meia, a conferência do documento ([HU-074](HU-074-alerta-de-meia-entrada.md)) vem antes do registro.
- O registro guarda operador, hora e origem "Busca manual", sem anexar documento.
