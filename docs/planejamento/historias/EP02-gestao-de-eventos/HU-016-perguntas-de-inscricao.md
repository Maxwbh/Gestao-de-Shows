# HU-016 — Perguntas de inscrição · S · OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

> Fora do MVP (usuário, 09/12/2026): Release 2.

**Como** produtor, **quero** configurar perguntas personalizadas (texto, múltipla escolha, sim/não) por participante ou por pedido, **para** coletar informações necessárias (tamanho de camiseta, restrição alimentar etc.).

<!-- telas -->
**Tela no protótipo:** E04 Perguntas de inscrição

<a href="../../../assets/telas/E04.png"><img src="../../../assets/telas/E04.png" alt="E04 · Perguntas de inscrição" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): E04 Perguntas de inscrição

<a href="../../../assets/telas/adm/E04.png"><img src="../../../assets/telas/adm/E04.png" alt="E04 · Perguntas de inscrição (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Pergunta pode ser obrigatória ou opcional.
- Pergunta pode ser vinculada a tipos de entrada específicos.
- Respostas aparecem na lista de participantes e na exportação.
- Depois da primeira venda, a pergunta não pode mudar de tipo nem ser excluída, só desativada (as respostas já dadas ficam).
- Cada pergunta é feita **uma vez por pedido** ou **uma vez por participante** (referência: Odoo Eventos).
- Perguntas padrão ficam salvas e podem ser reaproveitadas em outros eventos.
- Resumo das respostas por pergunta (contagem por opção) no painel do evento.
