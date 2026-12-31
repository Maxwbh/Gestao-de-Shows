# Perguntas frequentes

Respostas curtas, agrupadas por perfil. O passo a passo completo está no [manual de cada perfil](README.md).

- [Geral](#geral)
- [Administrador](#administrador)
- [Produtor](#produtor)
- [Financeiro](#financeiro)
- [Portaria](#portaria)
- [Bilheteria](#bilheteria)
- [Cliente](#cliente)

## Geral

**Esqueci a senha. O que faço?**
Na tela de entrar, `Esqueci minha senha`. O link chega por e-mail e vale por 1 hora, uma vez só.

**Errei a senha várias vezes e não consigo entrar.**
Depois de 5 erros, o login fica bloqueado por 15 minutos. Espere ou use `Esqueci minha senha`.

**Apareceu "Acesso negado". Por quê?**
O seu perfil não abre aquela tela, ou o seu acesso está inativo. Peça ao Administrador para conferir os seus perfis e os espetáculos liberados. A mudança vale no próximo clique.

**Estou no site e quero voltar ao painel.**
Clique no seu nome, no cabeçalho, e em **Trocar área › Painel da produtora** (aparece para quem é da equipe).

**Tenho mais de uma função. Como passo de uma área para outra?**
O seu nome, no topo, abre **Minhas funções**, que diz o que você pode fazer e em quais espetáculos, e **Trocar área**, com o painel, a Portaria ou a Bilheteria que você pode abrir.

**Por quanto tempo fico logado?**
8 horas. Depois, entre de novo.

**O sistema cobra taxa de conveniência?**
Não. O cliente paga o preço do ingresso e o dinheiro cai direto na conta da produtora.

**Como as datas aparecem?**
Sempre como dd/mm/aaaa hh:mm, em 24 horas, no fuso do local do evento.

## Administrador

**A pessoa não recebeu o e-mail para criar a senha.**
O cadastro já vale. Na ficha, use `Enviar link de primeiro acesso` (vale 7 dias), ou peça para a pessoa usar `Esqueci minha senha` na tela de entrada.

**Um link de convite antigo ainda funciona?**
Não. O acesso agora é cadastrado direto pelo Administrador em `Usuários`; o link antigo só explica isso.

**Preciso escolher eventos para um Produtor ou Financeiro?**
Não. Administrador, Produtor e Financeiro atuam em todos os espetáculos. Só Portaria e Bilheteria têm permissões por espetáculo.

**Uma pessoa pode ter mais de um perfil?**
Sim. Os perfis somam: por exemplo, Financeiro no sistema e Portaria em 2 espetáculos. Não há troca de perfil; o menu mostra tudo o que a pessoa pode fazer.

**Uma pessoa saiu da equipe. Posso excluí-la?**
Não há exclusão. `Desativar usuário` (ou a Situação Inativo) corta o acesso na hora e mantém o histórico.

**Não consigo inativar o Administrador.**
O sistema sempre mantém um Administrador ativo. Some o perfil Administrador a outra pessoa antes.

**A conta de recebimento voltou para "Não testada".**
Algum dado do banco mudou (banco, agência, conta, chave ou ambiente). Clique em `Testar conexão`.

**Mudei as regras de venda. Vale para quem já comprou?**
Não. Vale para os pedidos novos. Quem já comprou mantém o prazo de arrependimento, o limite de cancelamento e as correções de participante que valiam na data da compra.

**Posso apagar uma versão antiga dos termos?**
Não. As versões ficam no histórico, porque cada cliente aceitou uma delas.

**Como limitar uma pessoa a um evento?**
Só Portaria e Bilheteria têm permissões por espetáculo. Em `Usuários`, menu ⋮ › `Liberar espetáculo` (ou `Editar usuário` › Permissões por espetáculo), adicione o espetáculo e marque a coluna. Cada perfil operacional precisa de pelo menos um espetáculo: sem nenhum, a tela mostra **Marque pelo menos um espetáculo na coluna Portaria** (ou Bilheteria). Administrador, Produtor e Financeiro atuam em todos os espetáculos.

**A lista diz que a pessoa alterada não aparece com os filtros.**
Depois de salvar, a tela volta para a busca que você fez. Se a mudança tirou a pessoa desse filtro (por exemplo, outro perfil), um aviso mostra a situação nova e o link **Ver a lista completa**.

## Produtor

**Publiquei, mas ninguém consegue comprar.**
Veja a aba **Sessões e ingressos**: a venda de ingressos pode estar fechada ou com uma pendência (conta de recebimento, ingresso, kit com desconto a definir). A revisão mostra o motivo em **O que falta**.

**Posso vender kits sem ter data e local?**
Pode. Na etapa Data e local, `Definir depois`. A venda de ingressos só abre depois de cadastrar a sessão.

**Mudei o preço de um ingresso. Quem já comprou paga a diferença?**
Não. A mudança vale para as próximas compras.

**Não consigo remover uma sessão.**
Sessão com vendas não é removida. Para mudar a data, use `Adiar evento`.

**Como mostrar a página só para algumas pessoas?**
Publique como **Só por link**: a página fica fora da vitrine e só abre com o link.

**Um cupom de kit vazou nas redes. E agora?**
Aba **Kits › Buscar cupom de kit › Regerar**. O código antigo deixa de valer e o titular recebe um novo com os usos que restavam.

**O kit tem um cupom "a definir" e a venda de ingressos não abre.**
Clique em `Resolver pendência` no kit e escolha o desconto. Os titulares recebem um e-mail.

**Cortesia reserva lugar?**
Não. O convidado escolhe a sessão ao usar o cupom, enquanto houver lugar.

**Fechei a venda por engano. As compras pagas somem?**
Não. Fechar só impede novas compras. Abra de novo na aba **Sessões e ingressos**.

**A portaria liberou alguém por engano.**
Aba **Portaria › Desfazer entrada**, com o motivo. O ingresso volta a valer.

**Posso reaproveitar o evento do ano passado?**
`Mais ações › Duplicar evento`. A nova edição nasce em rascunho, sem datas nem vendas.

## Financeiro

**Onde vejo quanto entrou?**
`Recebimentos`, escolhendo o evento. O **valor pago** é o que os clientes pagaram menos os reembolsos.

**Por que o valor não bate com o extrato?**
O sistema mostra o que o cliente pagou. As taxas do Pix e do cartão ficam no extrato do banco.

**O cliente pediu reembolso no cartão. O sistema devolve?**
Ainda não. O pedido vai para **Fazer no banco**: estorne no portal do C6 e anexe o comprovante.

**O cliente pediu reembolso por WhatsApp.**
`Reembolsos › Reembolso manual`, com o nº do pedido e o motivo.

**Recebi o e-mail de divergência da conciliação.**
Abra `Conciliação`, veja o tipo da divergência e `Resolver` com o que foi feito. A que voltar a bater fecha sozinha.

**O banco avisou um chargeback.**
`Chargebacks`, registre o pedido, o valor e a data. Quando o banco decidir, registre se foi ganha ou perdida.

**Por que aparece o CPF completo nos recebimentos?**
Para a prestação de contas das leis de incentivo. Em outras telas, o CPF aparece mascarado.

**Como chego ao borderô?**
Em `Recebimentos`, escolha o evento e clique em **Borderô**.

## Portaria

**Não aparece nenhum evento para mim.**
O Produtor ainda não incluiu você na portaria do evento, ou o acesso venceu (24 h depois da última sessão).

**A câmera não abre.**
Permita o uso da câmera no navegador. Se não der, digite o código curto embaixo do QR ou use `Buscar`.

**Apareceu "Outra sessão".**
O ingresso é de outro dia ou horário. Oriente a pessoa a voltar na sessão do ingresso.

**A internet caiu no meio da leitura.**
Quando voltar, toque em `Consultar resultado` antes de ler o ingresso de novo.

**A pessoa diz que não entrou, mas aparece "Já utilizado".**
A tela mostra o leitor, a hora e quem leu. Chame o Produtor; se foi engano, ele desfaz a entrada.

**Quem comprou na bilheteria precisa passar pelo leitor?**
Não. O ingresso da bilheteria já sai com a entrada feita.

## Bilheteria

**A sessão não aparece na lista.**
A venda na porta vai até o fim da sessão (ou 3 horas depois do início). Sessão encerrada não aparece.

**Registrei a venda errada.**
`Desfazer venda` em até 15 minutos, com o motivo. Depois disso, chame o Produtor.

**O sistema recebe o pagamento?**
Não. Você recebe em dinheiro ou na maquininha; o sistema só registra a venda.

**O cliente não tem e-mail.**
Não precisa. Nome e e-mail são opcionais; a entrada já sai feita.

## Cliente

**Não recebi o ingresso por e-mail.**
Veja a caixa de spam. O ingresso também está em `Meus ingressos`, com `Abrir ingresso` e `Baixar PDF`. Na tela do pedido, `Reenviar ingresso`.

**Paguei o Pix, mas a tela não mudou.**
A confirmação costuma levar alguns segundos. Se o prazo vencer sem confirmação, fale com a produtora pelo WhatsApp da página do evento.

**A reserva expirou.**
Os lugares voltaram à venda. Monte o carrinho de novo.

**O cupom não foi aceito.**
A mensagem diz o motivo: vencido, esgotado, só na Inteira, mínimo de ingressos ou outro evento.

**Comprei para outras pessoas. Elas recebem o ingresso?**
Sim. Cada participante recebe o seu ingresso no e-mail informado.

**Posso cancelar?**
Até 7 dias depois da compra e até 48 h antes da sessão, o cancelamento é na hora. Fora disso, o pedido vai para análise da produtora.

**Comprei meia-entrada. Preciso levar documento?**
Sim. A portaria confere o documento na entrada.

**O kit garante lugar?**
Não. O kit dá cupons de desconto; o lugar é escolhido quando a venda de ingressos abrir.

**Uma parcela do Pix Automático atrasou.**
Os cupons ficam suspensos até o pagamento. Em `Meus kits`, `Pagar parcela com Pix`.

**O evento foi adiado. E o meu ingresso?**
Continua valendo para a nova data. Se não puder ir, cancele dentro do prazo informado no e-mail e receba o valor integral.
