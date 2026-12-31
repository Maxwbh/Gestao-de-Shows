# HU-004 — Equipe: cadastro de usuários · M · SY

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** administrador, **quero** cadastrar as pessoas da equipe e gerenciar seus acessos, **para** dividir o trabalho com segurança.

<!-- telas -->
**Tela no protótipo:** S06 Equipe

<a href="../../../imagens/prototipo/S06.png"><img src="../../../imagens/prototipo/S06.png" alt="S06 · Equipe" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (22/12/2026, plano de UX A1/A2, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Configurações › Usuários`, só para o Administrador, com **cadastro direto**: nome, e-mail e perfil (e os espetáculos, para Portaria e Bilheteria) são gravados numa transação, sem convite nem aceite. Quem é novo recebe um link para criar a senha (7 dias); conta de comprador é associada só com confirmação e mantém senha, compras e dados. Lista com Nome e e-mail, Perfil, Acesso (Sistema ou os espetáculos), Situação e Editar; busca e filtros de perfil e situação. `Suspender acesso` e `Reativar acesso` em área própria; ninguém é excluído; o último Administrador ativo não pode ser suspenso nem rebaixado. Links de convite antigos não dão acesso. Tudo vai para a auditoria. Antes (18/12/2026), o acesso era por convite com link de 7 dias.

**Perfis somados (22/12/2026, nova regra aprovada):** o cadastro tem Dados pessoais (nome, e-mail, telefone opcional de contato interno, Situação em switch), Perfis de acesso em combobox múltiplo e Permissões por espetáculo (tabela Espetáculo / Portaria / Bilheteria, com `＋ Adicionar` e lixeira) quando há Portaria ou Bilheteria. A lista mostra Usuário, Perfis (`Financeiro · Portaria`), Espetáculos autorizados e o menu ⋮ (Editar usuário, Gerenciar acessos, Liberar espetáculo em janela compacta, Redefinir senha, Desativar usuário, Consultar histórico). Validação no servidor, vínculo sem duplicidade, concessões e revogações na auditoria, migração que preserva os acessos (testes [`test_equipe.py`](../../../../app/tests/test_equipe.py), [`test_equipe_acesso.py`](../../../../app/tests/test_equipe_acesso.py)).

<a href="../../../imagens/aplicacao/APP-73-equipe.png"><img src="../../../imagens/aplicacao/APP-73-equipe.png" alt="Usuários" width="720"></a>

<a href="../../../imagens/aplicacao/APP-74-novo-usuario.png"><img src="../../../imagens/aplicacao/APP-74-novo-usuario.png" alt="Novo usuário" width="720"></a>

<a href="../../../imagens/aplicacao/APP-75-membro-equipe.png"><img src="../../../imagens/aplicacao/APP-75-membro-equipe.png" alt="Ficha do usuário" width="720"></a>

<a href="../../../imagens/aplicacao/APP-76-liberar-espetaculo.png"><img src="../../../imagens/aplicacao/APP-76-liberar-espetaculo.png" alt="Liberar espetáculo" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S06 Equipe e convites

<a href="../../../imagens/prototipo-administracao/S06.png"><img src="../../../imagens/prototipo-administracao/S06.png" alt="S06 · Equipe e convites (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Cadastro direto** (regra aprovada em 21/12/2026, plano de UX A1; prevalece sobre o convite): o Administrador informa nome, e-mail e perfil ([HU-005](HU-005-perfis-de-acesso.md)); para Portaria e Bilheteria, também os espetáculos permitidos (pelo menos um). Salvar grava conta, perfil e vínculos numa transação e mostra "Usuário cadastrado"; não depende do envio de e-mail nem de aceite.
- Primeiro acesso e recuperação de senha pelo mecanismo seguro de redefinição de senha: quem é novo recebe o link para criar a senha. Conta que já existe mantém a senha.
- E-mail de alguém da equipe abre a ficha para edição. E-mail só de comprador pede a confirmação da associação, preservando compras e dados pessoais; sem duplicidade nem mudança silenciosa de perfil.
- Situações: Ativo · Suspenso. Suspender corta o acesso na hora, sem apagar o histórico. Reativar Portaria ou Bilheteria exige espetáculo válido.
- Usuário que já agiu no sistema não é excluído, só suspenso ([HU-177](../EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)).
- Links de convite anteriores à mudança não concedem acesso; convites pendentes são encerrados na revisão dos cadastros.
- Deve sempre existir pelo menos um Administrador ativo: o sistema não deixa suspender ou rebaixar o último.
- Lista com Nome e e-mail, Perfil, Acesso (Sistema, o espetáculo ou "N espetáculos · Ver espetáculos"), Situação e Editar; busca por nome ou e-mail e filtros de perfil e situação; último acesso e histórico sob demanda na ficha.
