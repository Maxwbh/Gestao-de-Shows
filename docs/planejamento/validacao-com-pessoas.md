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
- **Antes de cada sessão:** recriar a base (ou conferir que as tarefas anteriores não deixaram o estado diferente) e ter à mão os acessos do perfil do participante.

## 3. Como conduzir cada sessão (30 a 45 min)

1. **Abertura (3 min).** "Estamos testando o sistema, não você. Não existe resposta errada. Pense em voz alta: diga o que está procurando e o que espera que aconteça. Eu não vou ajudar durante a tarefa, só no fim."
2. **Tarefas (20 a 35 min).** Leia a tarefa como está na tabela, entregue por escrito e não mostre o caminho. Se a pessoa travar por 2 minutos, pergunte "o que você esperava encontrar?"; se continuar travada, ajude e marque **Com ajuda**.
3. **Depois de cada tarefa.** "De 1 (muito difícil) a 7 (muito fácil), quão fácil foi?" Anote a nota e o motivo.
4. **Fechamento (5 min).** "O que foi mais confuso?", "O que você esperava que tivesse e não tinha?", "Usaria isso no dia do espetáculo?".

**Não fale** os nomes dos botões nem dos menus ao ler a tarefa (por exemplo, diga "dar acesso à entrada de um espetáculo", e não "Liberar espetáculo").

## 4. Tarefas por perfil

Os números do tipo HU-004 levam às histórias. "Observar" é o que o observador anota além de concluir ou não.

### Administrador

| # | Tarefa (como ler para a pessoa) | Conclui quando | Observar |
|---|---|---|---|
| AD1 | "A Marina Alves vai cuidar do financeiro e também trabalhar na entrada da Mostra. Cadastre-a." ([HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), perfis somados) | Marina salva com Financeiro e Portaria só na Mostra | Se entende que os perfis somam; se acha a tabela de espetáculos; se marca a coluna certa |
| AD2 | "O Bruno, da entrada, também vai trabalhar no Festival. Dê esse acesso a ele sem tirar o que ele já tem." | Bruno com mais um espetáculo, sem perder o anterior | Se usa o menu da lista ou a edição; se teme apagar o acesso antigo |
| AD3 | "A Fabiana saiu da escola. Ela não pode mais entrar no painel." | Fabiana inativa | Se procura "excluir"; se entende que o histórico fica |
| AD4 | "A Bilheteria do Caio acabou. Ele continua só na entrada da Mostra." | Caio sem Bilheteria e com Portaria na Mostra | Se entende o aviso das permissões revogadas |
| AD5 | "O Paulo esqueceu a senha. Resolva." | Link de redefinição enviado | Onde procura |

### Produtor

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| PR1 | "Crie o espetáculo de fim de ano, com duas sessões no UNIFEMM e ingressos Inteira e Meia, e deixe pronto para publicar." | Checklist sem pendências | Se acha o local pela pesquisa; o que faz com cada pendência |
| PR2 | "Pare no meio, saia e depois continue de onde parou." | Rascunho retomado sem perder dados | Se encontra o rascunho |
| PR3 | "Crie um kit cujo desconto ainda não foi decidido e depois defina o desconto para liberar a venda dos ingressos." ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)) | Venda de ingressos liberada | Se entende por que a venda estava bloqueada |
| PR4 | "Crie um cupom de 15% para alunos e depois encontre só os cupons da Mostra." | Cupom salvo; lista filtrada | Uso da pesquisa de evento no filtro |
| PR5 | "Coloque a Eva para trabalhar na entrada do seu espetáculo." | Eva na equipe da portaria | Se espera fazer isso no evento ou em Usuários |

### Financeiro

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| FI1 | "Quanto entrou de dinheiro com o Festival?" | Valor encontrado em Recebimentos | Uso do filtro de evento |
| FI2 | "Um comprador pediu o dinheiro de volta. Resolva." | Reembolso concluído ou encaminhado | Se entende **Fazer no banco** no cartão |
| FI3 | "Confira se os pagamentos de ontem batem com o banco." | Conciliação aberta e lida | Se entende divergência |
| FI4 | (Só para quem soma Financeiro e Portaria, como a Marina) "Agora vá ajudar na entrada da Mostra." | Abre a Portaria sem sair do painel | Se procura "trocar de perfil" |

### Comprador (de preferência no celular)

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| CO1 | "Compre o kit do Festival e pague com Pix." | Kit pago e cupons visíveis em Meus kits | Cadastro e confirmação do e-mail |
| CO2 | "Compre 3 ingressos Inteira, use o cupom do kit em 2 deles e pague o terceiro inteiro." ([HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)) | Total com 2 de 3 com desconto | Se entende "um cupom por ingresso"; se acha onde tirar o desconto de um |
| CO3 | "Informe quem vai usar cada ingresso." | Participantes salvos | Campos, erros, CPF |
| CO4 | "Mostre o ingresso que você vai apresentar na entrada, sem internet." | Ingresso aberto com o modo avião | Se acha Meus ingressos |
| CO5 | "Você não vai mais poder ir. Cancele um ingresso." | Cancelamento pedido | Se entende prazo e valor de volta |
| CO6 | "Use o cupom em só um dos ingressos e confira o total." (experimento UX-017 da [revisão de 28/12/2026](revisao-ux.md#revisão-de-ux-e-ui--28122026)) | Total certo, sem gastar cupom por engano | Se percebe quais ingressos o desconto cobre |

### Portaria e Bilheteria

| # | Tarefa | Conclui quando | Observar |
|---|---|---|---|
| PO1 | "Confira a entrada destes três ingressos." (válido, Meia, já usado) | Os três com a resposta certa | Se lê a mensagem antes de liberar; se pede o documento na Meia |
| PO2 | "A pessoa esqueceu o celular. Encontre o ingresso pelo nome." | Ingresso encontrado | Busca |
| PO3 | "Digite o código de um ingresso com a câmera ligada." (experimento UX-014 da revisão de 28/12/2026) | Código lido sem fechar a câmera | Se o teclado cobre a câmera; se o leitor físico continua com foco |
| BI1 | "Venda 2 ingressos em dinheiro para quem chegou na porta; a pessoa pagou com R$ 200." | Venda registrada e troco certo | Se clica duas vezes; se confere o troco |

**Acessibilidade:** repita AD1 e CO2 com uma pessoa usando só o teclado, e CO1 com o celular com fonte grande.

## 5. O que anotar

| Medida | Como |
|---|---|
| Conclusão | **Sozinho**, **Com ajuda** ou **Não concluiu** |
| Tempo | Do fim da leitura até concluir ou desistir |
| Erros | Cada caminho errado, voltar sem querer, mensagem de erro vista |
| Facilidade | Nota de 1 a 7 depois de cada tarefa |
| Frases | O que a pessoa disse ao travar, palavra por palavra (sem dados pessoais) |

**Gravidade de cada problema**

| Gravidade | Quando |
|---|---|
| **Alta** | Impede concluir, faz perder dinheiro ou acesso, ou leva a uma ação errada sem a pessoa perceber |
| **Média** | Conclui, mas com ajuda, demora ou erro corrigido pela própria pessoa |
| **Baixa** | Incômodo, texto pouco claro, sem efeito no resultado |

## 6. Resultados

Uma linha por pessoa e tarefa. Guarde com a data, a versão (`VERSAO` no `.env`) e o ambiente.

| Participante | Grupo | Tarefa | Conclusão | Tempo | Nota (1 a 7) | Problema observado | Gravidade |
|---|---|---|---|---|---|---|---|
| P1 | | | | | | | |

**Depois da rodada**
- Junte os problemas iguais e conte em quantas pessoas apareceram.
- Cada problema **Alto**, ou **Médio** visto em 2 pessoas ou mais, vira uma issue: tarefa, o que a pessoa esperava, o que aconteceu, gravidade e quantas pessoas (sem dados pessoais).
- Se o problema mexe em preço, elegibilidade, prazo, acesso ou política comercial, registre como decisão pendente em vez de corrigir direto.
- Atualize a seção [Validação com pessoas](plano-ux-cadastros.md#validação-com-pessoas) do plano de UX com o resumo: participantes, taxa de conclusão por perfil, nota média e problemas por gravidade.
