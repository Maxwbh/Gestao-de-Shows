# HU-134 — Link com cupom aplicado · M · SY

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** marketing, **quero** um link do evento que já aplica o cupom, **para** que o comprador não precise digitar o código.

<!-- telas -->
**Tela no protótipo:** C04 Cupom criado

<a href="../../../imagens/prototipo/C04.png"><img src="../../../imagens/prototipo/C04.png" alt="C04 · Cupom criado" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): o cupom salvo mostra `Copiar código` e `Copiar link` (`/e/<slug>/?cupom=CÓDIGO`, só com o evento publicado); o link preenche o cupom no carrinho.

<a href="../../../imagens/aplicacao/APP-70-cupom-salvo.png"><img src="../../../imagens/aplicacao/APP-70-cupom-salvo.png" alt="Cupom salvo com o link para divulgar" width="720"></a>
<!-- /app -->

**Critérios de aceite**
```gherkin
Dado o cupom "VIP20" ativo para o evento
Quando o comprador abre o link do evento com o cupom
Então ele vê os preços já com desconto e a etiqueta "Cupom VIP20 aplicado"
E pode remover o cupom no checkout
```
- Botões "Copiar link" e QR Code do link na tela do cupom.
- Se o cupom estiver inválido, a página abre normalmente com aviso discreto.
