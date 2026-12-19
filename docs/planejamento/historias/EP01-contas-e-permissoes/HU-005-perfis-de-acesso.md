# HU-005 — Perfis de acesso · M · SY/OD

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** administrador, **quero** atribuir perfis à equipe, **para** limitar o que cada pessoa vê e faz.

<!-- telas -->
**Tela no protótipo:** S07 Perfis de acesso

<a href="../../../imagens/prototipo/S07.png"><img src="../../../imagens/prototipo/S07.png" alt="S07 · Perfis de acesso" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Perfis do painel: Administrador e Produtor criam e editam eventos; Financeiro, Portaria, membros suspensos e compradores recebem acesso negado; o membro só vê os eventos permitidos. A gestão da equipe está em `Configurações › Equipe` ([HU-004](HU-004-equipe-convite-e-usuarios.md), 18/12/2026): perfil e eventos por pessoa, mudança vale no próximo clique e vai para a auditoria. Acesso negado mostra a página do sistema (17/12/2026), com o e-mail de quem entrou e a orientação de pedir ao administrador da equipe.

<a href="../../../imagens/aplicacao/APP-65-acesso-negado.png"><img src="../../../imagens/aplicacao/APP-65-acesso-negado.png" alt="Acesso negado para o perfil Portaria no painel de eventos" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S07 Perfis de acesso

<a href="../../../imagens/prototipo-administracao/S07.png"><img src="../../../imagens/prototipo-administracao/S07.png" alt="S07 · Perfis de acesso (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Perfis fixos no MVP (perfis personalizados ficam para depois):

| Pode… | Administrador | Produtor | Financeiro | Portaria |
|---|:-:|:-:|:-:|:-:|
| Configurações, conta de recebimento, equipe | ✓ | | | |
| Cadastros (locais, tipos de entrada, políticas, modelos) | ✓ | ✓ | | |
| Criar, editar, publicar, adiar e cancelar evento | ✓ | ✓ | | |
| Cupons e kits | ✓ | ✓ | | |
| Participantes e cortesias | ✓ | ✓ | ver | |
| Financeiro, reembolsos e conciliação | ✓ | ver | ✓ | |
| Relatórios e exportação de dados pessoais | ✓ | ✓ | ✓ | |
| Check-in | ✓ | ✓ | | ✓ |
| Auditoria | ✓ | | ver | |

- O perfil **Marketing** sai do MVP (usuário, 04/12/2026): cupons e kits ficam com o Administrador e o Produtor. As HUs escritas "como marketing" valem para quem tem esses perfis; um perfil Marketing próprio fica para depois.

- Qualquer perfil pode ser restrito a eventos específicos; Portaria vê só os eventos atribuídos e só o check-in.
- **Responsável pela portaria:** é o Administrador ou o Produtor do evento; não há perfil próprio de supervisor no MVP (usuário, 04/12/2026). No check-in, o menu dele tem **Visão geral**, **Equipe**, **Ocorrências** e o atalho **Testar leitor**; o do operador (perfil Portaria) tem só **Ler QR** e **Buscar ingresso**.
- Mudança de perfil vale no próximo clique (sem precisar sair) e fica na auditoria.
