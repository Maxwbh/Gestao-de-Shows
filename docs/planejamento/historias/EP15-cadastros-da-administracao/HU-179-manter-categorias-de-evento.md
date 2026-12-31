# HU-179 — Manter categorias de evento · S · NV

[Índice das HUs](../README.md) · [EP15 — Cadastros da administração](README.md)

> **Versão futura, sem previsão de lançamento** (decisão de 21/12/2026): não é essencial para o funcionamento do sistema. Veja o [roadmap](../../roadmap.md#versão-futura-sem-previsão-de-lançamento).

> Fora do MVP (usuário, 09/12/2026): Release 2, junto com a busca ([HU-041](../EP05-vitrine-e-descoberta/HU-041-busca-e-filtros.md)).

**Como** produtor, **quero** manter a lista de categorias usada no assistente e na vitrine, **para** classificar meus eventos de modo consistente.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A07 Categorias de evento

<a href="../../../imagens/prototipo-administracao/A07.png"><img src="../../../imagens/prototipo-administracao/A07.png" alt="A07 · Categorias de evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **No MVP** (usuário, 09/12/2026): a instalação cria a categoria **Base**, que o assistente traz escolhida; publicar exige categoria ([HU-012](../EP02-gestao-de-eventos/HU-012-publicar-evento.md)). Esta tela, para criar outras, é da Release 2.
- Criar, editar, inativar e reativar categorias de evento seguindo [HU-177](HU-177-regras-gerais-dos-cadastros.md). O formulário pede nome e aceita descrição opcional.
- O assistente lista categorias ativas. Alterar ou inativar uma categoria preserva os vínculos e o histórico dos eventos existentes.
