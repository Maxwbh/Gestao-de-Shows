# HU-004 — Equipe: convite e usuários · M · SY

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** administrador, **quero** convidar pessoas da equipe por e-mail e gerenciar seus acessos, **para** dividir o trabalho com segurança.

<!-- telas -->
**Tela no protótipo:** S06 Equipe

<a href="../../../imagens/prototipo/S06.png"><img src="../../../imagens/prototipo/S06.png" alt="S06 · Equipe" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S06 Equipe e convites

<a href="../../../imagens/prototipo-administracao/S06.png"><img src="../../../imagens/prototipo-administracao/S06.png" alt="S06 · Equipe e convites (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Convite: nome, e-mail, perfil ([HU-005](HU-005-perfis-de-acesso.md)) e, se quiser, eventos permitidos. Expira em 7 dias e pode ser reenviado ou cancelado.
- Situações: Convidado · Ativo · Suspenso. Suspender corta o acesso na hora, sem apagar o histórico.
- Usuário que já agiu no sistema não é excluído, só suspenso ([HU-177](../EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)); quem não aceitou o convite pode ser excluído.
- Deve sempre existir pelo menos um Administrador ativo: o sistema não deixa suspender ou rebaixar o último.
- Lista com filtro por perfil e situação, último acesso e eventos permitidos.
