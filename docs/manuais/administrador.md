# Manual do Administrador

Use **Cadastros** para atender compradores, manter locais e entidades e preparar e-mails. Em **Configurações**, defina os dados da produtora, os recebimentos, os acessos e as regras de venda.

| O que você precisa fazer? | Onde começar |
|---|---|
| Preparar o primeiro evento | [Roteiro de implantação](#2-fluxo-da-implantação) |
| Reenviar um ingresso ou corrigir um nome | [Clientes e pedidos](#clientes-e-pedidos) |
| Conferir endereço e capacidade | [Locais](#locais) |
| Cadastrar uma escola ou instituição | [Entidades](#entidades) |
| Alterar uma mensagem automática | [Modelos de e-mail](#modelos-de-e-mail) |
| Cadastrar um usuário, somar perfis ou inativar o acesso | [Usuários](#5-usuários) |
| Resolver uma pendência de recebimento | [Conta de recebimento](#4-conta-de-recebimento) |

Para montar um evento, consulte o [manual do Produtor](produtor.md). Para conferir recebimentos e reembolsos, veja o [manual do Financeiro](financeiro.md).

## Sumário

1. [Primeiro acesso](#1-primeiro-acesso)
2. [Fluxo da implantação](#2-fluxo-da-implantação)
3. [Produtora](#3-produtora)
4. [Conta de recebimento](#4-conta-de-recebimento)
5. [Usuários](#5-usuários)
6. [Regras de venda](#6-regras-de-venda)
7. [Políticas e textos](#7-políticas-e-textos)
8. [Regras de incentivo](#8-regras-de-incentivo)
9. [Carteira digital](#9-carteira-digital)
10. [Boas práticas](#10-boas-práticas)
11. [Cadastros](#11-cadastros)

## 1. Primeiro acesso

Entre em `/entrar/` com o e-mail e a senha. A sessão dura 8 horas. Depois de 5 senhas erradas, o login fica bloqueado por 15 minutos; use `Esqueci minha senha`, que manda um link válido por 1 hora.

![Entrar](../imagens/aplicacao/APP-01-entrar.png)

O painel abre em **Meus eventos**. O menu lateral tem os grupos **Eventos**, **Operação** (Portaria e Bilheteria), **Financeiro**, o acesso direto a **Clientes e pedidos**, **Cadastros** e, só para o Administrador, o que vale para todos os eventos em dois grupos: **Produtora e equipe** (Usuários, Produtora, Políticas e textos) e **Vendas e recebimento** (Conta de recebimento, Regras de venda, Regras de incentivo, Carteira digital). Nas telas de um evento, o alto do menu mostra o **Evento atual**, que leva ao painel dele; o que vale só para aquele evento fica no botão **Configurar evento**, no topo do evento. Cada grupo abre e fecha pelo título; o da tela atual já vem aberto. **Recolher menu**, no alto do menu, deixa só os ícones. O nome no canto superior direito abre o menu da conta: **Minhas funções** (o que você pode fazer e em quais espetáculos), **Trocar área** (quando você atua em mais de uma), **Perfil e segurança** (seu nome e sua senha) e **Sair**. Da página pública, volte por **Trocar área › Painel da produtora**.

![Meus eventos do Administrador](../imagens/aplicacao/APP-02-meus-eventos.png)

## 2. Fluxo da implantação

Antes de abrir uma venda paga, confirme que a conta de recebimento está **Conectada**.

| Etapa | O que conferir antes de continuar |
|---|---|
| 1. Produtora | Nome e contato que o comprador verá na página do evento. |
| 2. Conta de recebimento | Ambiente, banco, meios de pagamento e resultado do teste de conexão. |
| 3. Regras de venda | Tempo de reserva, prazo para pagar e limite por pedido. |
| 4. Políticas e textos | Versão publicada de cada documento e prévia do texto do evento. |
| 5. Cadastros | Pesquise os locais existentes e confira os modelos de e-mail. |
| 6. Usuários | Confira o perfil e o acesso de cada pessoa: Sistema ou os espetáculos da Portaria e da Bilheteria. |

Abra **Meus eventos** para iniciar o cadastro. Na revisão, confira separadamente a publicação da página e a abertura de cada venda.

## 3. Produtora

`Configurações › Produtora` guarda os dados que aparecem na página do evento, no borderô e no rodapé dos e-mails.

1. Digite o CNPJ e clique em **Buscar CNPJ**. Confira a razão social e o endereço. Se a consulta estiver indisponível, preencha os campos manualmente.
2. Confira o nome fantasia, o e-mail de contato e o **Telefone/WhatsApp**. Com um número válido (DDD + número), a página do evento mostra `Fale com a produtora pelo WhatsApp`.
3. Clique em `Salvar`. Cada gravação fica na auditoria.

A tela separa **Identificação** (CNPJ, razão social, inscrição municipal: só para documentos), **Contato com o público**, **Endereço** e **Na internet**. O selo **Público** marca o que aparece na página do evento, e o quadro **Como aparece na página do evento** mostra a prévia com o que está no formulário. Use um e-mail de atendimento, não um pessoal.

Exemplo: CNPJ `12.345.678/0001-95`, nome fantasia "Expressar Sete Lagoas", telefone "(31) 99999-0000".

![Dados da produtora](../imagens/aplicacao/APP-40-produtora.png)

> Se a Receita disser que a situação não é ATIVA, a tela avisa. Confira com a contabilidade antes de seguir.

## 4. Conta de recebimento

`Configurações › Conta de recebimento` liga o banco que recebe o Pix e o cartão, direto na conta da produtora. Não há repasse nem taxa de conveniência.

A tela tem seções: **Dados bancários**, **Credenciais**, **Meios de pagamento**, **Cartão de crédito** e **Configurações avançadas**. No primeiro cadastro, elas vêm abertas. Com a conta **Conectada**, cada uma vem fechada e mostra em uma linha o que está salvo; clique no título para abrir e alterar. Em qualquer campo, o **ⓘ** ao lado do nome explica o campo; abre com clique, toque ou Enter e fecha com Esc.

1. Escolha o ambiente (**Sandbox** para testes, **Produção** para valer) e o banco (cartão só no C6).
2. Preencha agência, conta, convênio e chave Pix.
3. Informe as credenciais do banco: client ID, client secret e o certificado (`.crt` + `.key`, ou `.pfx` + senha). Elas vão uma única vez ao serviço de cobrança; depois, os campos ficam em branco.
4. Escolha os meios para **kits** e para **ingressos** (pelo menos um em cada). No cartão, defina as parcelas e o "sem juros até".
5. Confira os dados, informe sua senha e clique em **Salvar**.
6. Em **Testar conexão** (logo abaixo do resumo), clique no botão: o sistema cria e cancela um Pix de R$ 0,01 com os dados **salvos**. A situação deve ficar **Conectada**. Se houver mudanças não salvas no formulário, o primeiro clique avisa.

O topo da tela resume o que está salvo: **ambiente** (Sandbox não recebe dinheiro de verdade), banco, situação, validade do certificado e data do último teste. A linha **Próximo passo** diz o que fazer, por exemplo conferir credenciais depois de uma recusa ou repetir o teste quando o último tiver mais de 30 dias.

![Conta de recebimento conectada](../imagens/aplicacao/APP-41-conta-de-recebimento.png)

Para habilitar **Pix Automático** no C6, escolha de 2 a 6 parcelas na venda de kits.

| Situação | Como proceder |
|---|---|
| Não testada | Clique em **Testar conexão**. Repita o teste ao mudar banco, agência, conta, convênio, chave Pix ou ambiente. |
| Com erro | Leia o motivo, corrija os dados indicados, salve e repita o teste. |
| Conectada | Confira se os meios desejados estão habilitados em cada venda. Se houver aviso de vencimento do certificado, programe a renovação. |

O aviso aparece a partir de 30 dias antes do vencimento do certificado.

## 5. Usuários

Só o Administrador cadastra usuários. O cadastro vale assim que você salva: não há convite nem aceite.

Em **Configurações › Usuários**, a lista mostra **Nome e e-mail**, **Perfil**, **Acesso**, **Situação** e **Editar**. Em **Acesso**:

- **Sistema** aparece para Administrador, Produtor e Financeiro.
- Para Portaria e Bilheteria aparece o nome do espetáculo, ou a contagem com **Ver espetáculos**.

Busque por nome ou e-mail e filtre por perfil e situação. Depois de salvar, a tela volta para a mesma busca e destaca a pessoa alterada.

### Quais perfis escolher?

| Se a pessoa precisa… | Escolha | Abrangência | Tela inicial |
|---|---|---|---|
| Configurar o sistema e gerenciar usuários e recebimentos | **Administrador** | Sistema | Meus eventos |
| Gerenciar eventos, ingressos, kits e cupons | **Produtor** | Sistema | Meus eventos |
| Conferir pedidos, pagamentos e reembolsos | **Financeiro** | Sistema | Recebimentos |
| Validar ingressos e registrar entradas | **Portaria** | Espetáculos vinculados | Check-in |
| Registrar vendas presenciais | **Bilheteria** | Espetáculos vinculados | Bilheteria |

Os perfis **somam**: escolha quantos a pessoa precisar. Exemplo: **Financeiro** no sistema e **Portaria** em 2 espetáculos. Não há troca de perfil: o menu mostra tudo o que os perfis somados permitem.

Com abrangência **Sistema**, a pessoa atua em todos os espetáculos, dentro das funções do perfil. A escolha de um evento num relatório é só um filtro. **Portaria** e **Bilheteria** só veem e operam os espetáculos autorizados em **Permissões por espetáculo**, inclusive quando abrem um endereço direto. O comprador não aparece aqui: quem compra cria a conta no site.

### Cadastrar um usuário

1. Clique em **Novo usuário**. Em **Dados pessoais**, informe nome completo e e-mail. O telefone é opcional: é um contato interno, só o Administrador vê. Deixe **Situação** em **Ativo**.
2. Em **Acesso ao sistema**, abra **Perfis de acesso** e escolha um ou mais perfis. Cada um vira uma etiqueta; o **×** tira o perfil.
3. Com **Portaria** ou **Bilheteria**, aparece **Permissões por espetáculo**. Pesquise o espetáculo, clique em **＋ Adicionar** e marque as colunas (só aparecem as dos perfis escolhidos). A lixeira tira a linha.
4. Com Administrador, Produtor ou Financeiro, a tela avisa "Este usuário terá acesso a todos os espetáculos da produtora.". Confira **Acesso que será salvo** (por exemplo, `Marina Alves · Financeiro (todos os espetáculos) · Portaria em Mostra de Dança`) e clique em **Salvar usuário**.

Cada perfil operacional precisa de pelo menos um espetáculo marcado na sua coluna: sem isso, a tela mostra **Marque pelo menos um espetáculo na coluna Portaria** (ou Bilheteria) e nada é salvo. Se algo faltar, um resumo no topo lista os campos com erro, com link para cada um, e o que já foi preenchido continua no formulário.

Quem ainda não tem conta recebe um e-mail com o link para **criar a senha**, válido por 7 dias. O cadastro não depende desse e-mail. Se ele não sair, a tela avisa; use **Enviar link de primeiro acesso** na ficha, ou peça para a pessoa usar **Esqueci minha senha** na tela de entrada.

Se o e-mail já for de alguém da equipe, a mensagem leva à ficha dessa pessoa. Se for de um comprador do site, a tela pede para confirmar em **Associar acessos à conta**. A pessoa continua entrando com a senha que já usa, e compras, ingressos e dados pessoais ficam como estão.

![Novo usuário com Financeiro e Bilheteria e um espetáculo autorizado](../imagens/manuais/ADM-74-novo-usuario.png)

### Alterar, liberar, inativar ou reativar

Na lista, o menu **⋮** de cada pessoa tem **Editar usuário**, **Gerenciar acessos**, **Liberar espetáculo**, **Redefinir senha**, **Desativar usuário** (ou **Reativar usuário**) e **Consultar histórico**.

| O que fazer | Como |
|---|---|
| Somar ou tirar perfis, mudar permissões | **Editar usuário**, ajuste e **Salvar alterações**. Vale no próximo clique. Somar um perfil não mexe nas permissões que já existem. |
| Tirar Portaria ou Bilheteria | A tela avisa quantas permissões por espetáculo foram revogadas. |
| Liberar mais um espetáculo, sem abrir a ficha | **Liberar espetáculo**: escolha o espetáculo e marque a função neste espetáculo numa janela compacta. Quem tem Portaria e Bilheteria pode receber as duas de uma vez. |
| Inativar | Desligue **Situação** na ficha ou use **Desativar usuário**, que pede confirmação mostrando o nome e o acesso de hoje. O histórico fica preservado. |
| Reativar | Ligue **Situação** ou use **Reativar usuário**. Quem tem Portaria ou Bilheteria só volta com pelo menos um espetáculo válido. |
| Senha | **Redefinir senha** manda o link por e-mail; quem nunca entrou recebe o link de primeiro acesso. |

O **Histórico** da ficha mostra cada concessão e revogação, com quem fez e quando, e o último acesso. Uma permissão com espetáculo cancelado aparece como aviso e sai ao salvar. Se faltar espetáculo válido, a lista mostra **Nenhum espetáculo na Portaria** (ou Bilheteria) e a pessoa fica sem essa operação até você regularizar.

A Portaria também aparece na **equipe da portaria** de cada evento. Ao marcar um espetáculo na coluna Portaria, a pessoa entra nessa equipe e pode trabalhar até 24 h depois da última sessão. Se o Produtor revogar a pessoa na aba Portaria do evento, a permissão também sai. Veja o [manual do Produtor](produtor.md#10-portaria-do-evento).

Mantenha pelo menos um Administrador ativo: o último não pode ser inativado nem perder o perfil Administrador, mas pode somar outros.

**Links de convite antigos** não dão mais acesso: a tela explica que o acesso agora é cadastrado pelo administrador.

![Ficha do usuário com acesso salvo e situação](../imagens/manuais/ADM-75-membro-equipe.png)

![Usuários no celular: lista e botão Menu](../imagens/manuais/ADM-76-equipe-celular.png)

## 6. Regras de venda

Em **Configurações › Regras de venda**, confira os padrões aplicados a novos pedidos.

| Regra | Opções | Padrão |
|---|---|---|
| Reserva do carrinho (min) | 5, 10, 15 ou 30 | 5 |
| Prazo de pagamento (min), do Pix e do link do cartão | 10, 15 ou 30 | 15 |
| Ingressos por pedido | 1 a 20 | 6 |
| Prazo de arrependimento (dias) | no mínimo 7 | 7 |
| Reembolso automático (horas antes da sessão) | número | 48 |
| Correções por ingresso e Correção até (horas antes da sessão) | vezes e prazo | 1 vez, até 24 h antes |

O **ⓘ** ao lado de cada regra explica o que ela faz.

A reserva cobre o preenchimento dos dados. O prazo para pagar começa quando o sistema gera o Pix ou o link do cartão. Pedidos que já aguardam pagamento mantêm o prazo anterior. Pedidos pagos mantêm o arrependimento, o reembolso automático e a correção de dados que valiam na data da compra: mudar aqui só vale para as próximas compras.

![Regras de venda](../imagens/aplicacao/APP-94-regras-de-venda.png)

## 7. Políticas e textos

`Configurações › Políticas e textos` tem os Termos de Uso, a Política de Privacidade e a política padrão dos eventos, cada um com versões.

1. `Criar rascunho a partir da vigente`.
2. Edite e clique em `Pré-visualizar` para ler como o comprador vai ler.
3. `Publicar` pede a confirmação de substituir a versão vigente. A anterior fica no histórico.

A política precisa manter o arrependimento de 7 dias. O pedido guarda a versão aceita pelo comprador.

![Políticas e textos](../imagens/aplicacao/APP-95-politicas-e-textos.png)

![Publicar substitui a versão vigente](../imagens/aplicacao/APP-97-publicar-politica.png)

## 8. Regras de incentivo

`Configurações › Regras de incentivo` guarda as leis de incentivo à cultura. A **Lei Rouanet** vem pré-carregada: confira os valores com o texto oficial e envie as imagens das marcas obrigatórias. O evento incentivado guarda uma cópia da regra, então mudar a regra depois não muda o evento. No fim da tela, o **Histórico da regra** mostra quem criou, salvou rascunho, publicou, ativou ou inativou e quais campos mudaram.

Para mudar uma regra que já existe:

1. Edite os campos, as cotas ou as marcas e clique em **Salvar rascunho**. A versão publicada continua valendo.
2. Confira a **Prévia do rascunho**, no alto da tela. Cada linha mostra o valor publicado e o novo, e um aviso diz quantos eventos já marcados ficam como estão.
3. Clique em **Publicar versão N**. A nova versão vale para os eventos marcados daí em diante. Para desistir, use **Descartar rascunho**.

Na tela do evento incentivado aparece a versão da regra que ele segue. Se a regra já tiver uma versão mais nova, a tela avisa e mantém o evento na versão em que ele foi marcado.

![Regra da Lei Rouanet](../imagens/aplicacao/APP-134-regra-lei-rouanet.png)

## 9. Carteira digital

`Configurações › Carteira digital` liga os botões `Adicionar à Carteira do Google` e `Adicionar à Apple Wallet` no ingresso. Informe as credenciais do Google (Issuer ID e JSON da conta de serviço) e da Apple (Pass Type ID, Team ID, certificado, chave e WWDR). As chaves ficam cifradas e não voltam para a tela. Sem credenciais, nada muda para o comprador. Se o certificado da Apple vencer, a tela mostra **Certificado vencido** e o botão da Apple Wallet some do ingresso até você enviar um certificado novo.

![Carteira digital](../imagens/aplicacao/APP-119-carteira-digital.png)

## 10. Boas práticas

- Dê a cada pessoa o perfil mínimo para o trabalho dela. A Portaria não precisa ver o Financeiro.
- Quando alguém sai da equipe, inative o acesso no mesmo dia.
- Teste a conta de recebimento depois de qualquer mudança no banco.
- Leia a política na prévia antes de publicar: o comprador aceita exatamente aquele texto.
- Dúvidas comuns: [FAQ](faq.md#administrador).

## 11. Cadastros

Antes de criar um registro, pesquise os existentes. Em **Locais** e **Entidades**, a lista começa pelos ativos. Se faltar um registro, selecione **Todos** ou **Todas** e clique em **Buscar**. Use **Limpar filtros** para voltar à lista inicial.

### Clientes e pedidos

1. Abra **Cadastros › Clientes e pedidos**. Busque pelo número do pedido, pelo CPF do comprador ou pelo nome ou e-mail do comprador ou participante.
2. Abra a ficha pelo nome do comprador. Se pesquisou um participante, o resultado mostra quem fez a compra.
3. Confira o evento, a sessão e o pedido antes de agir. **Reenviar** e **Reenviar cupons** primeiro mostram o pedido, a sessão e o e-mail de destino (mascarado); o envio só sai em **Reenviar agora**. A ficha também mostra a versão da política que o comprador aceitou. O link **Clientes e pedidos (sua pesquisa)** volta para a lista com a mesma busca. A busca ignora acentos ("conceicao" acha "Conceição"). Use **Revelar contato** apenas quando precisar conferir os dados completos. A consulta fica registrada na auditoria.

| Solicitação | Ação na ficha |
|---|---|
| O participante perdeu o ingresso | Confira o participante e use **Reenviar** no ingresso correspondente. |
| O titular perdeu os cupons | Localize o kit pago e use **Reenviar cupons**. |
| O nome está incorreto | Antes do check-in, use **Corrigir nome**, informe o nome correto e o motivo e clique em **Salvar nome**. |
| O comprador pediu cancelamento | Confira o pedido e siga o [procedimento de reembolso](financeiro.md#4-reembolsos). |

![Ficha com contato, pedidos e ações por ingresso](../imagens/aplicacao/APP-105-ficha-do-cliente.png)

### Locais

1. Em **Cadastros › Locais**, busque pelo nome ou pela cidade. Se o local já existir, use **Editar**. Se aparecer **complete o CEP**, conclua o cadastro rápido nessa mesma ficha.
2. Para incluir um espaço, clique em **Novo local**. Informe o nome e o CEP, clique em **Buscar endereço** e confira número, bairro, cidade e UF. Se a busca falhar, preencha o endereço à mão.
3. Confira o fuso e a **capacidade máxima do local**. Complete as informações de acessibilidade, estacionamento e orientações ao público. Clique em **Salvar local**.

**Exemplo.** Se o espaço comporta 600 pessoas e uma produção vai vender 520 lugares por sessão, cadastre **600** no local. Em **Data e local** do evento, defina o limite de venda de **520**.

Se o local tem sessões futuras e você muda o endereço, a cidade, o CEP ou o **fuso**, o sistema lista as sessões afetadas antes de salvar; confirme em **Salvar mesmo assim**. Com fuso novo, o horário mostrado das sessões muda: confira cada uma. Os compradores não recebem aviso automático. Local de cadastro rápido mostra, na ficha, que faltam o CEP e o endereço.

Se o sistema recusar uma redução de capacidade, confira os eventos que usam o local e os respectivos limites. **Inativar local** retira o espaço das novas escolhas e preserva os vínculos existentes. Para voltar a usá-lo, filtre por **Inativos**, abra **Editar** e clique em **Reativar local**.

![Consulta de CEP e dados do local](../imagens/aplicacao/APP-39-local-pelo-cep.png)

### Entidades

Use este cadastro para escolas e instituições que recebem cortesias ou participam de ações formativas.

1. Em **Cadastros › Entidades**, pesquise pelo nome, responsável ou CNPJ completo. Se encontrar a entidade inativa, clique em **Editar** e depois em **Ativar entidade**.
2. Clique em **Nova entidade**. O CNPJ é opcional. **Buscar CNPJ** preenche nome, e-mail e telefone quando esses campos estão vazios.
3. Confira **Nome** e **Tipo**, informe o responsável e os contatos disponíveis e clique em **Salvar entidade**.

Se o sistema indicar nome ou CNPJ duplicado, a mensagem diz qual entidade já tem o dado: abra aquela (pesquise com a situação **Todas**). Inativar tira a entidade das novas escolhas e preserva lotes e relatórios já feitos; ativar e inativar ficam na auditoria. Para distribuir cortesias, abra o evento correspondente e selecione a entidade cadastrada.

### Modelos de e-mail

1. Em **Cadastros › Modelos de e-mail**, pesquise pelo nome ou assunto. Confira a coluna **Quando é enviado** para identificar a mensagem correta.
2. Clique em **Editar**. Para uma comunicação personalizada, use **Novo modelo**. Preserve as variáveis entre chaves, como `{nome}`.
3. Clique em **Pré-visualizar** e depois em **Enviar teste para mim**. Confira assunto, destinatário de teste, links e substituição das variáveis. Clique em **Salvar**.
4. Para investigar uma mensagem que não chegou, use **Ver o log de envios** na lista de modelos. Para recuperar o conteúdo original de um modelo do sistema, use **Restaurar texto padrão**. **Restaurar** e **Excluir modelo** pedem confirmação e dizem o que se perde; o texto que você digitou continua na tela até confirmar. O selo ao lado do nome diz se o modelo está no **Padrão** ou **Editado**.

Variável errada (por exemplo `{Nome}` ou `{ evento }`) é apontada com o lugar: "no assunto" ou "no texto, linha 2". Use as variáveis da lista, em minúsculas e sem espaços. Se o servidor de e-mail não responder no **Enviar teste para mim**, a tela avisa e o texto continua lá.

![Edição do modelo, variáveis e prévia](../imagens/aplicacao/APP-101-editar-modelo-de-email.png)
