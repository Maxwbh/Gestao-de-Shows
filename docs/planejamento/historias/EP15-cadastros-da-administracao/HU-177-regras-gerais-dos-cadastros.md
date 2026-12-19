# HU-177 — Regras gerais dos cadastros · M · NV

[Índice das HUs](../README.md) · [EP15 — Cadastros da administração](README.md)

**Como** administrador, **quero** que todos os cadastros sigam as mesmas regras, **para** não perder histórico nem quebrar eventos já vendidos.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Cadastros › Locais segue as regras: situação Ativo/Inativo, local em uso (por evento) só é inativado, nunca excluído; reativar revalida; nome único sem diferenciar maiúsculas e acentos (o mesmo vale para tipos de entrada e categorias); lista com busca e filtro por situação; criação, alteração, inativação e exclusão na auditoria; só Administrador e Produtor. Datas e horas em dd/mm/aaaa hh:mm em todas as telas, com máscara nos campos. Ainda não há o formulário em painel lateral: o cadastro abre numa página própria.

<a href="../../../imagens/aplicacao/APP-37-locais.png"><img src="../../../imagens/aplicacao/APP-37-locais.png" alt="Cadastros › Locais" width="720"></a>

<a href="../../../imagens/aplicacao/APP-38-local-em-uso.png"><img src="../../../imagens/aplicacao/APP-38-local-em-uso.png" alt="Local em uso só pode ser inativado" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A01 Locais · A02 Tipos de entrada · A01 (editar) Formulário de novo cadastro

<a href="../../../imagens/prototipo-administracao/A01.png"><img src="../../../imagens/prototipo-administracao/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/A02.png"><img src="../../../imagens/prototipo-administracao/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/A01-editar.png"><img src="../../../imagens/prototipo-administracao/A01-editar.png" alt="A01-editar · Formulário de novo cadastro (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Situação Ativo / Inativo. Registro em uso (por evento, pedido, cupom ou kit) **não é excluído**, só inativado; inativo não aparece para novas escolhas, mas continua nos históricos.
- Data e hora sempre em **dd/mm/aaaa hh:mm** (24 h), em campo de texto com máscara; só data em dd/mm/aaaa e só hora em hh:mm ([requisitos não funcionais](../../requisitos-nao-funcionais.md), usuário, 17/12/2026).
- Nome único por cadastro (sem diferenciar maiúsculas e acentos).
- Lista com busca, filtro por situação e ordenação; formulário em painel lateral; "Salvar" só habilitado com os obrigatórios preenchidos; mensagem de erro junto ao campo.
- Criação, alteração e inativação registradas na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
- Permissão de cada cadastro conforme a matriz de perfis ([HU-005](../EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)).
- Aplicar a unicidade normalizada aos catálogos com chave de nome, no escopo da produtora ou do cadastro pai. Clientes, pedidos e versões usam identificadores próprios. Disputas por duplicidade mantêm os campos preenchidos e mostram o erro no formulário. Inativar exige confirmação com indicação dos vínculos. Reativar revalida as regras atuais.
