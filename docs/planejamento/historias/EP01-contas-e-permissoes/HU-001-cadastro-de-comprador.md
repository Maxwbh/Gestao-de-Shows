# HU-001 — Cadastro de comprador · M · SY

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** comprador, **quero** criar uma conta com e-mail/senha ou login social (Google), **para** comprar ingressos e acessá-los depois.

<!-- telas -->
**Tela no protótipo:** K06 Compra de ingressos

<a href="../../../imagens/prototipo/K06-visitante.png"><img src="../../../imagens/prototipo/K06-visitante.png" alt="K06 · Carrinho do visitante: cupom e continuar pedem login" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Criar conta com nome, e-mail, CPF (dígitos verificadores, único, guardado só com os dígitos), celular, senha de 8+ e aceite dos Termos e da Privacidade (registrado com data e hora; novidades por e-mail é opcional). Entra na hora e recebe o link de confirmação (3 dias); sem e-mail confirmado, o carrinho não continua. O carrinho do visitante passa para a conta ao entrar. Desde 17/12/2026, quando o cadastro começa no carrinho, a tela mostra o evento, a sessão e a quantidade e o botão é **Criar conta e voltar à compra**; o CPF é explicado junto ao campo, a senha tem Mostrar senha e os requisitos ao lado, e novidades por e-mail aparece como opcional, separada do aceite obrigatório. Falta o login social.

<a href="../../../imagens/aplicacao/APP-30-criar-conta.png"><img src="../../../imagens/aplicacao/APP-30-criar-conta.png" alt="Criar conta" width="720"></a>
<a href="../../../imagens/aplicacao/APP-22-entrar-para-usar-cupom.png"><img src="../../../imagens/aplicacao/APP-22-entrar-para-usar-cupom.png" alt="Entrar para usar cupom" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Campos obrigatórios: nome, e-mail, CPF, celular, senha (mín. 8 caracteres).
- CPF validado (dígito verificador) e único na plataforma.
- E-mail de confirmação enviado; conta só compra após confirmar e-mail ou concluir login social.
- Aceite de Termos de Uso e Política de Privacidade registrado com data/hora.
- **Compra só com conta (usuário, 04/12/2026):** para comprar kit ou ingresso, o comprador precisa estar logado. Não existe compra como convidado. Os dados do titular (nome, CPF, e-mail) vêm da conta.
- **Carrinho do visitante** (usuário, 04/12/2026): sem login, o visitante navega e adiciona ingressos ao carrinho. O login é pedido ao aplicar cupom ou continuar a compra; depois de entrar, volta ao carrinho como estava. O carrinho fica gravado.
- **Finalidade do CPF** (usuário, 04/12/2026): o CPF fica na conta do comprador e vem dela em toda compra (kit, ingresso, kit emitido sem cobrança, cupom de cortesia). Nenhuma tela de compra pede CPF digitado. A portaria e o atendimento buscam por ele, mascarado na tela. A listagem do Financeiro mostra o CPF completo ([HU-081](../EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md)).
- **Guardado plano** (usuário, 09/12/2026): CPF, CNPJ e celular ficam no banco sem cifra, como digitados (só os dígitos).
