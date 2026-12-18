# HU-133 — Geração de cupons em massa · S · SY

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** marketing, **quero** gerar centenas de códigos únicos de uso único de uma vez, **para** distribuir em sorteios, ações ou listas de clientes.

<!-- app -->
**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Painel › Cupons › Gerar em massa` pede eventos, prefixo, quantidade (até 10.000) e as regras (desconto, Aplicar a, validade, mínimo e máximo de ingressos, tipos). Cada código, como `SORTEIO-K7P2QX`, vale 1 uso. O lote aparece numa linha da lista; a tela do lote tem os totais, `Baixar CSV` (Código, Situação, Pedido, Data de uso), `Pausar lote`, `Retomar lote` e os códigos com busca e filtro. Tudo vai para a auditoria.

<a href="../../../imagens/aplicacao/APP-71-lote-novo.png"><img src="../../../imagens/aplicacao/APP-71-lote-novo.png" alt="Gerar cupons em massa" width="720"></a>

<a href="../../../imagens/aplicacao/APP-72-lote.png"><img src="../../../imagens/aplicacao/APP-72-lote.png" alt="Lote com os códigos e o CSV" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Informo prefixo, quantidade (até 10.000) e regras; o sistema gera os códigos com as mesmas regras.
- Exportação em CSV dos códigos com status (disponível/usado, pedido, data de uso).
