# HU-002 — Login e recuperação de senha · M · SY

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** usuário, **quero** entrar com e-mail/senha e recuperar a senha por e-mail, **para** acessar minha conta com segurança.

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Entrar pelo e-mail; após 5 senhas erradas a conta fica bloqueada por 15 minutos. `Esqueci minha senha` envia um link de 1 hora e uso único. Desde 17/12/2026, ao entrar a partir do carrinho, a tela diz **Entre para continuar a compra** com o evento, a sessão e a quantidade; o cupom digitado fica guardado e é aplicado ao voltar, e recuperar a senha no mesmo navegador também volta à compra.

<a href="../../../imagens/aplicacao/APP-01-entrar.png"><img src="../../../imagens/aplicacao/APP-01-entrar.png" alt="Entrar" width="720"></a>
<a href="../../../imagens/aplicacao/APP-62-esqueci-minha-senha.png"><img src="../../../imagens/aplicacao/APP-62-esqueci-minha-senha.png" alt="Esqueci minha senha" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Bloqueio temporário após 5 tentativas inválidas.
- Link de redefinição expira em 1 hora e é de uso único.
