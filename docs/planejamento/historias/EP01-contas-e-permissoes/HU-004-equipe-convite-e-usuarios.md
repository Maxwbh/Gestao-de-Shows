# HU-004 — Equipe: convite e usuários · M · SY

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** administrador, **quero** convidar pessoas da equipe por e-mail e gerenciar seus acessos, **para** dividir o trabalho com segurança.

<!-- telas -->
**Tela no protótipo:** S06 Equipe

<a href="../../../imagens/prototipo/S06.png"><img src="../../../imagens/prototipo/S06.png" alt="S06 · Equipe" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Configurações › Equipe`, só para o Administrador. Lista com quem está na equipe e os convites pendentes (Convidado, Convite expirado, Ativo, Suspenso), perfil, eventos permitidos e último acesso, com busca e filtros de perfil e situação. `Convidar pessoa` envia o e-mail com link de uso único válido por 7 dias (o banco guarda só o hash); `Reenviar` gera link e prazo novos e `Cancelar convite` desativa o link. Pelo link, a pessoa cria a senha ou entra com a conta que já tem. `Editar` muda perfil e eventos e tem `Suspender acesso` e `Reativar acesso`; ninguém é excluído. O último Administrador ativo não pode ser suspenso nem rebaixado. Tudo vai para a auditoria.

<a href="../../../imagens/aplicacao/APP-73-equipe.png"><img src="../../../imagens/aplicacao/APP-73-equipe.png" alt="Equipe" width="720"></a>

<a href="../../../imagens/aplicacao/APP-74-convidar.png"><img src="../../../imagens/aplicacao/APP-74-convidar.png" alt="Convidar pessoa" width="720"></a>

<a href="../../../imagens/aplicacao/APP-76-aceitar-convite.png"><img src="../../../imagens/aplicacao/APP-76-aceitar-convite.png" alt="Aceitar o convite" width="720"></a>
<!-- /app -->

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
