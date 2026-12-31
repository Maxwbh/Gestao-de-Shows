# Rodada de validação com pessoas

Roteiro para observar pessoas reais usando o sistema, antes da produção. A [homologação](homologacao.md) confere se o sistema **funciona** (banco, e-mail, celular). Esta rodada confere se as pessoas **conseguem usar** sem ajuda: se entendem o próximo passo, onde travam e o que interpretam errado. Até hoje, tudo foi verificado só por testes automáticos e no navegador, com dados fictícios ([plano de UX](plano-ux-cadastros.md#validação-com-pessoas)).

**Pronta quando:** cada perfil passou por pelo menos 3 pessoas (2 na Portaria e na Bilheteria), os problemas foram classificados e os de gravidade **Alta** têm correção ou decisão registrada.

## 1. Quem participa

| Grupo | Quantas pessoas | Perfil de quem participa |
|---|---|---|
| Produtores | 3 a 5 | Quem monta eventos e kits na escola (ou papel parecido em outra produtora) |
| Administrador | 1 a 2 | Quem cuida da equipe e das configurações |
| Financeiro | 1 a 2 | Quem confere pagamentos e reembolsos |
| Compradores | 3 a 5 | Pais e alunos; pelo menos 2 só pelo celular e 1 com pouca familiaridade com compras on-line |
| Portaria e Bilheteria | 2 a 3 | Quem trabalha na entrada no dia do espetáculo |

Ninguém da equipe de desenvolvimento participa como usuário. Uma pessoa conduz (facilitador) e outra anota (observador); se for uma só, ela anota depois de cada tarefa.

## 2. Ambiente e cuidados

- **Onde:** no servidor de homologação ([seção 2 da homologação](homologacao.md#2-montar-o-ambiente)), com `base_homologacao` e o **sandbox** do banco. Sem homologação pronta, serve o ambiente de desenvolvimento com `dados_demo`, avisando que pagamento e e-mail são simulados.
- **Dados:** só fictícios. Cada participante recebe um e-mail de teste e um CPF fictício preparados pelo facilitador; ninguém usa dados próprios. Os participantes são identificados como P1, P2… (sem nome nas anotações).
- **Gravação:** só com autorização da pessoa, e da tela, não do rosto. A gravação fica com a Expressar e é apagada depois do relatório.
- **Aparelhos:** o comprador usa o próprio celular se quiser (com o e-mail de teste); a Portaria usa o celular da entrada; os demais, o computador de trabalho.
- **Pessoas e espetáculos das tarefas:** as tarefas usam os nomes fictícios do `dados_demo` (Marina, Bruno, Caio, Eva, Paulo, Fabiana; Festival e Mostra). Na homologação, que tem um usuário por perfil e só o Festival, o facilitador cria antes um segundo espetáculo publicado (a "Mostra") e essas pessoas em Usuários: Bruno e Eva na Portaria da Mostra, Caio na Portaria e na Bilheteria da Mostra, Paulo como Produtor e Fabiana como Financeiro. A Marina **não** é criada antes: ela é a tarefa AD1.
- **Antes de cada sessão (desenvolvimento):** um comando recria a base e deixa o estado que as tarefas do perfil pedem. Ele imprime com quem entrar e, para o comprador, o e-mail e o CPF fictícios do participante:

  ```bash
  python manage.py preparar_validacao --sessao administrador --recriar --participante P1
  python manage.py preparar_validacao --sessao produtor --recriar --participante P2
  python manage.py preparar_validacao --sessao financeiro --recriar --participante P3
  python manage.py preparar_validacao --sessao comprador --recriar --participante P4
  python manage.py preparar_validacao --sessao portaria --recriar --participante P5 --saida validacao/
  ```

  | Sessão | Entra com | O que o comando deixa pronto |
  |---|---|---|
  | Todas | — | Festival publicado com o Kit Expressar e as vendas de kits e ingressos abertas; dois pedidos pagos da Maria; Bruno e Eva na Portaria só da Mostra; Caio na Portaria e na Bilheteria só da Mostra |
  | administrador | Ana | Sem a Marina (ela é a AD1) |
  | produtor | Paulo | Venda de ingressos do Festival fechada, para caber o desconto a definir da PR3; o Kit Expressar já vendido para a Maria (PR7) |
  | financeiro | Marina (Financeiro + Portaria da Mostra) | Base comum (FI4 usa a Portaria da Marina) |
  | comprador | Cadastro novo | E-mail `p4@validacao.test` e um CPF fictício válido; o link de confirmação sai no terminal do servidor |
  | portaria | Bruno; Caio na Bilheteria | Pedido da Joana na 1ª sessão da Mostra (válido, meia, um já usado há 12 min e um para buscar pelo nome) e `cartoes-portaria.html` com os QR para imprimir e o gabarito do facilitador |

  `--recriar` apaga **todo** o banco; o comando só roda com `DEBUG=True` (pagamento e e-mail simulados). Na homologação, recrie a base com `base_homologacao` e siga o parágrafo acima.
- **Material de campo:** cartões das tarefas, ficha do observador, termo de gravação, planilha de resultados e o cartaz fictício da PR1 estão em [validacao/](validacao/README.md).

## 3. Como conduzir cada sessão (30 a 45 min)

1. **Abertura (3 min).** "Estamos testando o sistema, não você. Não existe resposta errada. Pense em voz alta: diga o que está procurando e o que espera que aconteça. Eu não vou ajudar durante a tarefa, só no fim."
2. **Tarefas (20 a 35 min).** Leia a tarefa como está na tabela, entregue por escrito e não mostre o caminho. Se a pessoa travar por 2 minutos, pergunte "o que você esperava encontrar?"; se continuar travada, ajude e marque **Com ajuda**.
3. **Depois de cada tarefa.** "De 1 (muito difícil) a 7 (muito fácil), quão fácil foi?" Anote a nota e o motivo.
4. **Fechamento (5 min).** "O que foi mais confuso?", "O que você esperava que tivesse e não tinha?", "Usaria isso no dia do espetáculo?".

**Não fale** os nomes dos botões nem dos menus ao ler a tarefa (por exemplo, diga "dar acesso à entrada de um espetáculo", e não "Liberar espetáculo").

## 4. Tarefas por perfil

Os números do tipo [HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md) levam às histórias. "Observar" é o que o observador anota além de concluir ou não.

### Administrador

| # | Tarefa (como ler para a pessoa) | Conclui quando | Observar |
|---|---|---|---|
| AD1 | "A Marina Alves vai cuidar do financeiro e também trabalhar na entrada da Mostra. Cadastre-a." ([HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), perfis somados) | Marina salva com Financeiro e Portaria só na Mostra | Se entende que os perfis somam; se acha a tabela de espetáculos; se marca a coluna certa |
| AD2 | "O Bruno, da entrada, também vai trabalhar no Festival. Dê esse acesso a ele sem tirar o que ele já tem." | Bruno com Festival e Mostra | Se usa o menu da lista ou a edição; se teme apagar o acesso antigo; se escolhe o Festival publicado e não o rascunho de 2027, que também aparece na lista |
| AD3 | "A Fabiana saiu da escola. Ela não pode mais entrar no painel." | Fabiana inativa (depois da confirmação) | Se procura "excluir"; se lê a confirmação; se entende que o histórico fica |
| AD4 | "A Bilheteria do Caio acabou. Ele continua só na entrada da Mostra." | Caio sem Bilheteria e com Portaria na Mostra | Se entende o aviso "1 permissão revogada" |
| AD5 | "O Paulo esqueceu a senha. Resolva." | Link enviado ao Paulo | Onde procura; se estranha a mensagem "Link para criar a senha enviado" (o Paulo já tinha senha) |
| AD6 | "Confira se a escola já pode receber os pagamentos e teste a ligação com o banco." (MS-UX03) | Teste feito e a situação **Conectada**, com a data de hoje | Se lê o resumo antes de abrir as seções; se acha o teste no alto; se abre alguma seção sem precisar |
| AD7 | "Os compradores dizem que o tempo para pagar o Pix é curto. Dobre esse tempo." (MS-UX05) | Prazo de pagamento salvo com 30 min | Se acha o campo pelo rótulo com a unidade; se abre o ⓘ; se confunde com a reserva do carrinho |
| AD8 | "Troque a sua senha pela nova que está neste cartão: Palco-Novo-2027." Faça por último. (MS-UX13) | Senha trocada | Onde procura (menu da conta, Usuários, Configurações); se entende que precisa da senha atual |
| AD9 | No celular deitado: "Libere o Recital Infantil para o Caio, na entrada e na bilheteria." (4ª revisão) | Caio com Portaria e Bilheteria no Recital | Se acha Usuários em **Produtora e equipe**; se o botão da janela fica à vista sem rolar a página |
| AD10 | "Sem usar o mouse, abra o menu com o seu nome, diga quais são as suas funções e feche o menu sem escolher nada." (4ª revisão) | Funções lidas e menu fechado | Se usa Escape; para onde vai o foco ao fechar |

### Produtor

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| PR1 | "Crie o espetáculo de fim de ano, com duas sessões no UNIFEMM e ingressos Inteira e Meia, e deixe pronto para publicar." Entregue o [cartaz fictício](validacao/cartaz-ficticio.png) no aparelho. | Em "Para publicar a página", tudo Feito (kit e descrição longa são opcionais) | Se acha o local pela pesquisa; o que faz com cada pendência; se procura onde pôr a imagem |
| PR2 | "Pare no meio, saia e depois continue de onde parou." | Rascunho retomado sem perder dados | Se encontra **Continuar rascunho** em Meus eventos |
| PR3 | "No Festival, crie um kit família com 4 ingressos cujo desconto ainda não foi decidido. Depois defina 20% e abra a venda de ingressos." ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)) | Venda de ingressos do Festival aberta | Se entende por que a venda estava bloqueada ("Não pode abrir: … desconto a definir"); se acha **Resolver pendência** |
| PR4 | "Crie um cupom de 15% para alunos e depois encontre só os cupons da Mostra." | Cupom salvo; lista filtrada pela Mostra | Uso da pesquisa de evento no filtro |
| PR5 | "Coloque a Eva para trabalhar também na entrada do Festival." | Eva na equipe de entrada do Festival | Se espera fazer isso no evento (aba Equipe e entradas) ou em Usuários |
| PR6 | "Na Mostra, crie o Kit Janeiro: R$ 100,00, 20 kits, um cupom de 50% para 4 ingressos, vendido só de 01/01/2027 a 31/01/2027." (MS-UX11; se a rodada for depois de janeiro de 2027, troque pelo mês seguinte, antes da Mostra) | Kit salvo e a mensagem "Venda do kit: 01/01/2027 00:00 a 31/01/2027 23:59" | Se acha **Datas próprias** e as datas que aparecem; se o rótulo "Desconto (%)" basta; se lê o resumo antes de revisar |
| PR7 | "O Kit Expressar do Festival já foi vendido. Mude o preço dele para R$ 120,00." (MS-UX11) | Diz que o preço não muda e usa Duplicar ou cria outro kit (ou desiste sabendo por quê) | Se lê o aviso de kit com vendas; se procura campos desabilitados; se acha Duplicar |
| PR8 | "Crie um cupom para famílias: R$ 30,00 de desconto em cada pedido, que valha até 31/01/2027." (MS-UX11) | Cupom R$ por pedido, válido até 31/01/2027 | Se o rótulo do desconto muda e ajuda; se acha a validade em Mais opções; se abre as faixas sem precisar |
| PR9 | "Na Mostra, programe um e-mail de lembrete para 1 dia antes da sessão." (4ª revisão) | Lembrete de 1 dia criado | Se vai direto a **Configurar evento** ou procura em Mais ações |

### Financeiro

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| FI1 | "Quanto entrou de dinheiro com o Festival?" | Diz o **Valor pago**, e não a Receita bruta (que inclui os ingressos do incentivo) | Uso do filtro de evento; qual cartão lê primeiro |
| FI2a | "Uma compradora pediu o dinheiro de volta de um Pix, fora do prazo. Resolva." | Pedido da Paula aprovado | Se lê o motivo "fora do prazo" antes de aprovar |
| FI2b | "Um pedido no cartão precisa ser devolvido no banco. Encontre e conclua." | Reembolso do Igor marcado como feito no banco | Se acha a aba **Fazer no banco**; se entende que o estorno é feito fora do sistema |
| FI3 | "Confira se os pagamentos de ontem batem com o banco." | Conciliação aberta e lida | Se entende divergência |
| FI4 | (Só para quem soma Financeiro e Portaria, como a Marina) "Agora vá ajudar na entrada da Mostra." | Portaria da Mostra aberta, com a sessão confirmada | Se acha **Trocar área** no menu da conta (nome no topo); se procura "trocar de perfil" ou sai e entra de novo |
| FI5 | No celular: "A Maria Souza ligou perguntando dos pedidos dela. Encontre." (4ª revisão) | Ficha da Maria aberta | Se acha **Clientes e pedidos** no menu sem grupo |

### Comprador (de preferência no celular)

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| CO1 | "Compre o kit do Festival e pague com Pix." Entregue o e-mail e o CPF fictícios que o comando imprimiu. | Kit pago e cupons visíveis em Meus kits | Cadastro e confirmação do e-mail (o facilitador abre o link do terminal no aparelho); se volta ao kit sozinho |
| CO2 | "Compre 3 ingressos Inteira, use o cupom do kit em 2 deles e pague o terceiro inteiro." ([HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)) | Total com 2 de 3 com desconto | Se entende "um cupom por ingresso"; se acha onde tirar o desconto de um |
| CO3 | "Informe quem vai usar cada ingresso." | Participantes salvos | Campos, erros, CPF |
| CO4 | "Deixe pronto o ingresso que você vai mostrar na entrada, para o caso de ficar sem internet." | PDF baixado (ou ingresso aberto antes do modo avião) | Se acha Meus ingressos; se lê "Baixe o PDF para abrir sem internet" |
| CO5 | "Você não vai mais poder ir. Cancele um dos ingressos." | Pedido de cancelamento enviado | Se entende prazo e valor de volta. O Festival é amanhã nos dados fictícios, então o pedido vai para a análise da produtora (menos de 48 h); diga isso só no fim |
| CO6 | "Use o cupom em só um dos ingressos e confira o total." (experimento UX-017 da [revisão de 28/12/2026](revisao-ux.md#revisão-de-ux-e-ui--28122026), já na tela) | Total certo, sem gastar cupom por engano | Se usa `Escolher os ingressos` ou o cupom de cada ingresso; se lê "N de M ingressos com desconto · total" |
| CO7 | Com 3 ou mais ingressos: "Use o cupom só no 1º e no último ingresso. Digite o código com uma letra trocada e depois corrija." (5ª revisão de UX) | Desconto só nos ingressos escolhidos | Se percebe que a escolha voltou marcada; se lê o botão "Aplicar a 2 ingressos" antes de tocar |

### Portaria e Bilheteria

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| PO1 | "Confira a entrada destes três ingressos." Entregue os cartões A, B e C, um por vez. | A liberado; B liberado depois de conferir o documento; C recusado (já utilizado) | Se confirma a sessão; se lê a mensagem antes de liberar; se pede o documento na Meia |
| PO2 | "A Helena Prates esqueceu o celular. Encontre o ingresso dela." | Ingresso encontrado e entrada confirmada | Se acha **Buscar**; o que digita |
| PO3 | "Leia o cartão A pela câmera do celular. Depois, digite o código do cartão C." (experimento UX-014 da revisão de 28/12/2026, já na tela; só no celular de verdade, iOS e Android; use antes de PO1 ou recrie a base) | A liberado pela câmera; C recusado (já utilizado) depois de digitar | Se acha os modos Câmera e Leitor ou digitar; se o teclado cobre a câmera; se acha `Digitar o código`; com a câmera negada, se continua sem ajuda |
| BI1 | (Com o Caio) "Venda 2 ingressos Inteira em dinheiro para quem chegou na porta; a pessoa pagou com R$ 200." | Venda registrada e troco de R$ 100,00 | Se clica duas vezes; se usa o campo do troco |

**Acessibilidade:** repita AD1 e CO2 com uma pessoa usando só o teclado, e CO1 com o celular com fonte grande.

## 5. O que anotar

| Medida | Como |
|---|---|
| Conclusão | **Sozinho**, **Com ajuda** ou **Não concluiu** |
| Tempo | Do fim da leitura até concluir ou desistir |
| Erros | Cada caminho errado, voltar sem querer, mensagem de erro vista |
| Facilidade | Nota de 1 a 7 depois de cada tarefa |
| Frases | O que a pessoa disse ao travar, palavra por palavra (sem dados pessoais) |
| Ajuda ⓘ | Se abriu algum ⓘ, qual, e se a resposta bastou; se procurou uma explicação que não estava lá |
| Menu | Em que grupo do menu procurou primeiro; se abriu **Mais ações** quando o item estava em **Configurar evento** |

**Gravidade de cada problema**

| Gravidade | Quando |
|---|---|
| **Alta** | Impede concluir, faz perder dinheiro ou acesso, ou leva a uma ação errada sem a pessoa perceber |
| **Média** | Conclui, mas com ajuda, demora ou erro corrigido pela própria pessoa |
| **Baixa** | Incômodo, texto pouco claro, sem efeito no resultado |

## 6. Resultados

Uma linha por pessoa e tarefa, na [planilha de resultados](validacao/resultados-validacao.xlsx) (ela calcula a taxa de conclusão, a nota média e os problemas por gravidade). Guarde com a data, a versão (`VERSAO` no `.env`) e o ambiente.

| Participante | Grupo | Tarefa | Conclusão | Tempo | Nota (1 a 7) | Problema observado | Gravidade |
|---|---|---|---|---|---|---|---|
| P1 | | | | | | | |

**Depois da rodada**
- Junte os problemas iguais e conte em quantas pessoas apareceram.
- Cada problema **Alto**, ou **Médio** visto em 2 pessoas ou mais, vira uma issue: tarefa, o que a pessoa esperava, o que aconteceu, gravidade e quantas pessoas (sem dados pessoais).
- Se o problema mexe em preço, elegibilidade, prazo, acesso ou política comercial, registre como decisão pendente em vez de corrigir direto.
- Atualize a seção [Validação com pessoas](plano-ux-cadastros.md#validação-com-pessoas) do plano de UX com o resumo: participantes, taxa de conclusão por perfil, nota média e problemas por gravidade.

## 7. Ensaio piloto (28 e 29/12/2026)

Antes da rodada, cada tarefa foi feita no navegador, na versão atual e com o estado do `preparar_validacao`, para conferir que dá para concluir e onde o roteiro ou a tela podem confundir. Não substitui as pessoas: só tira do caminho o que travaria por erro do roteiro ou do sistema.

| Tarefa | Conclui? | O que o piloto mostrou | O que mudou |
|---|---|---|---|
| AD1 a AD4 | Sim | Ao incluir a Mostra, a Portaria já vem marcada; Desativar pede confirmação; a AD4 avisa "1 permissão revogada" | AD2 e AD3 com o que observar sobre a lista e a confirmação |
| AD5 | Sim | A mensagem diz "Link para criar a senha enviado" para quem já tinha senha | Anotado como Baixa (texto) |
| PR1 | Sim | Sem imagem, "Para publicar" não fica Feito; o kit e a descrição longa são opcionais | Cartaz fictício no kit de campo; "Conclui quando" reescrito |
| PR1 | Sim | O checklist dizia "cadastro de kits: próxima entrega", mas o cadastro já existe | **Corrigido:** "Sem kit, só a venda de kits fica fechada; cadastre o kit na aba Kits e cupons do evento" |
| PR2 | Sim | O rascunho aparece como **Continuar rascunho** em Meus eventos | — |
| PR3 | Sim | "A definir" é recusado quando a venda de ingressos do evento já está aberta | O comando fecha a venda de ingressos do Festival na sessão do Produtor; tarefa no Festival |
| PR4 | Sim | O filtro de evento dos cupons é a pesquisa (combobox) | — |
| PR5 | Sim | Rascunho não tem a aba Equipe e entradas | Tarefa no Festival, que está publicado |
| FI1 | Sim | O primeiro cartão é a Receita bruta (R$ 2.600, com o incentivo); o dinheiro que entrou é o Valor pago | Resposta certa explícita; observar qual cartão a pessoa lê |
| FI2 | Sim | Pix fora do prazo fica em Pendentes; cartão fica em **Fazer no banco** | Dividida em FI2a e FI2b |
| FI3, FI4 | Sim | **Trocar área** › Portaria abre a confirmação da sessão | — |
| CO1 | Sim | Depois de confirmar o e-mail, a pessoa caía no carrinho vazio, longe do kit | **Corrigido:** no mesmo navegador, a confirmação volta para o kit (ou para a compra) de onde ela saiu |
| CO1 a CO6 | Sim | A 360–390 px o nome do produto ficava por baixo dos links do topo | **Corrigido:** no celular, a marca fica na 1ª linha e os links na 2ª; o menu da conta vira "Conta" |
| CO2 | Sim | No celular, o toque em "Cupom neste ingresso" não abria o campo (o elemento em volta ficava por cima) | **Corrigido:** o bloco do cupom ocupa a linha toda e o toque abre o campo |
| CO4 | Sim | Não há modo sem internet na página: o caminho é **Baixar PDF** | Tarefa e "Conclui quando" reescritos |
| CO5 | Sim | Com o Festival a menos de 48 h, o cancelamento vai para a análise | Avisar só no fim; observar se entende o prazo |
| PO1, PO2 | Sim | A: liberado; B: pede o documento; C: "Já utilizado" com a hora e o leitor; a busca acha a Helena pelo nome | Cartões e gabarito gerados pelo comando |
| PO3 | Parcial | A câmera só aparece em celular com câmera; o navegador automático não tem. Com câmera simulada: modos, leitura, `Ler próximo QR Code`, recarga no modo Câmera, `Digitar o código` e câmera negada funcionam | Experimento UX-014 feito; tarefa reescrita; confirmar em iOS e Android |
| CO6 | Sim | Com `Escolher os ingressos`, o botão diz "Aplicar em 2 ingressos" e o resultado "Agora 2 de 3 ingressos com desconto · total R$ 130,00", no carrinho e no Pagamento | Experimento UX-017 feito |
| BI1 | Sim | Total R$ 100,00 e troco R$ 100,00 com R$ 200 recebidos | — |
| AD6 (MS-UX) | Sim | Com a conta conectada, as seções vêm fechadas com uma linha de resumo e o teste fica logo abaixo do resumo; o teste muda **Último teste** para agora | — |
| AD7 (MS-UX) | Sim | O rótulo "Prazo de pagamento (min)" basta para achar o campo; ao salvar, a mensagem repetia o aviso fixo da tela ("Valem para os pedidos novos") | **Corrigido:** a mensagem diz só "Regras de venda salvas." |
| AD8 (MS-UX) | Sim | A senha do primeiro cartão ("Expressar-2027") é recusada por ser parecida com o e-mail da Ana | Cartão com outra senha (Palco-Novo-2027); a recusa aparece junto ao campo |
| PR6 (MS-UX) | Sim | Sem o prefixo, o kit não salva, e o rótulo não tinha asterisco (nem o preço e a quantidade). Depois de salvar com datas próprias, a mensagem dizia "A venda segue a venda de kits do evento" | **Corrigido:** asterisco nos três campos; a mensagem e o resumo dizem o período escolhido. Tarefa movida para a Mostra (março de 2027): no Festival, que é amanhã, o sistema aceitou um kit vendido em janeiro, depois das sessões (ver a decisão abaixo) |
| PR7 (MS-UX) | Sim | A lista chama o botão do kit vendido de **Ver vendas e nome**; a tela não tem campo de preço e o aviso aponta Duplicar | O `preparar_validacao` emite o Kit Expressar para a Maria na sessão do Produtor |
| PR8 (MS-UX) | Sim | O rótulo muda para "Desconto (R$ por pedido)"; a validade está em Mais opções. O código sugerido é "CUPOM10-…", com o 10 do valor de exemplo, mesmo num cupom de R$ 30 | Observar se a pessoa troca o código; texto do código sugerido como Baixa |
| AD9 (R4) | Sim | Em 740×360, o grupo **Produtora e equipe** vem fechado a partir de Meus eventos: é preciso abri-lo para achar Usuários. A janela mostra Portaria e Bilheteria e o botão fica à vista; a mensagem diz "Recital Infantil Expressar 2026 liberado para Caio Nunes na Portaria e Bilheteria" | Observar se a pessoa procura Usuários no grupo novo |
| AD10 (R4) | Sim | 4 toques de Tab até o nome no topo; Enter abre; **Minhas funções** é texto, não link; Escape fecha e o foco volta ao nome | — |
| PR9 (R4) | Sim | O topo mostra Ver página, **Configurar evento** e Mais ações; E-mails automáticos está em Configurar evento. A base já tem lembretes de 2 dias e de 3 horas; o novo, "1 dia antes da sessão", é salvo | Observar se a pessoa abre Mais ações primeiro |
| FI5 (R4) | Sim | No celular, o menu da Marina tem Operação, Financeiro e **Clientes e pedidos** direto; a busca "Maria" acha 1 cliente, com e-mail e CPF mascarados | — |
| CO7 (R5) | Sim | Com 3 Inteiras da Mostra no carrinho, o botão começa em "Aplicar aos 3 ingressos" e, com o 1º e o último, diz "Aplicar a 2 ingressos". Com "MOSTRA2O", aparece "Cupom não encontrado." e a escolha volta marcada e aberta, com "A sua escolha foi mantida". Corrigido para MOSTRA20: "Cupom MOSTRA20 aplicado a 2 ingressos. Agora 2 de 3 ingressos com desconto · total R$ 130,00." | — |

**Decisão (29/12/2026):** depois do ensaio, o usuário decidiu limitar a venda do kit à última sessão do evento. O sistema agora recusa início ou fim de venda do kit depois da última sessão, com a mensagem "A venda do kit não pode passar da última sessão (data)". Kit já vendido não é barrado, porque só o nome muda.

