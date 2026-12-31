# HU-034 — Ingresso oculto / com código · S · SY

[Índice das HUs](../README.md) · [EP04 — Ingressos](README.md)

**Como** produtor, **quero** criar ingressos visíveis apenas com código ou link específico, **para** vendas exclusivas (fã-clube, pré-venda de clientes).

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): No ingresso (etapa 3), `Oculto (só com código ou link)` com o `Código de acesso` (gerado quando fica em branco, único no evento). A lista mostra o código e o link `?acesso=CÓDIGO`. Na página do evento, `Tenho um código de acesso` libera o ingresso para aquela visita (selo Exclusivo); sem o código ele não aparece e a compra é recusada.

<a href="../../../imagens/aplicacao/APP-132-ingresso-com-codigo-de-acesso.png"><img src="../../../imagens/aplicacao/APP-132-ingresso-com-codigo-de-acesso.png" alt="Ingresso exclusivo liberado pelo código" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Ingresso oculto não aparece na página nem na vitrine; tem um código de acesso de 4 a 40 letras, números ou hífen, único no evento (em branco, o sistema gera um de 8 caracteres).
- Quem digita o código na página, ou abre o link com `?acesso=CÓDIGO`, vê e compra o ingresso naquela visita; código errado mostra o motivo sem dizer quais existem.
- A compra sem o código é recusada ("Ingresso indisponível"); o ingresso que já está no carrinho continua valendo.
- Duplicar o evento gera um código novo, para o da edição anterior não abrir a nova.
