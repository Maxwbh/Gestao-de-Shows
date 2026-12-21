# HU-113 — Trilha de auditoria · M · NV

[Índice das HUs](../README.md) · [EP12 — Administração do sistema e LGPD](README.md)

> **Versão futura, sem previsão de lançamento** (decisão de 21/12/2026): o lote de LGPD fica para o futuro, sem montar agora. Veja o [roadmap](../../roadmap.md#versão-futura-sem-previsão-de-lançamento).

**Como** administrador, **quero** registrar quem fez o quê, **para** rastreabilidade.

<!-- telas -->
**Tela no protótipo:** S08 Auditoria e LGPD

<a href="../../../imagens/prototipo/S08.png"><img src="../../../imagens/prototipo/S08.png" alt="S08 · Auditoria e LGPD" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S08 Auditoria e privacidade

<a href="../../../imagens/prototipo-administracao/S08.png"><img src="../../../imagens/prototipo-administracao/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Registra: data/hora, usuário, ação, objeto (evento, ingresso, cupom, kit, conta de recebimento, usuário…), valor antes e depois, IP.
- Ações obrigatórias: mudança de preço, publicação, adiamento e cancelamento, cortesias, reembolsos, check-in desfeito, conta de recebimento, parâmetros de venda, perfis e equipe, exportação de dados pessoais.
- Ninguém edita nem apaga registros; tela com filtros por período, usuário, ação e evento; exportação CSV.
- Guardado por pelo menos 5 anos.
