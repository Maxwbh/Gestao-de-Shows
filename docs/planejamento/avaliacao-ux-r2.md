# Avaliação de UX — 2ª rodada (31/12/2026): triagem

A segunda rodada aprovou o sistema para homologação e apontou 5 problemas, além de orientações menores.
Todos os dados de teste são fictícios.

| # | Problema | Situação | O que mudou |
|---|----------|----------|-------------|
| 1 | Participantes: "3/3 preenchidos" com e-mail inválido e botão "Ir para pagamento" | Feito | Progresso conta só fichas válidas ("2 de 3 válidos"); as abas mostram "x de n válidos"; o botão principal vira "Corrigir ingresso 3" e leva ao campo com erro. Sem JavaScript, o servidor mostra o mesmo atalho. A numeração do erro passou a seguir a ordem das fichas, e não a do pedido. |
| 2 | Portaria: busca cortada em 20 sem aviso | Feito | Busca 1 a mais para saber se há outros; mostra "Mostrando os primeiros 20. Refine a busca ou veja mais." e "Ver mais resultados" (de 20 em 20, até 200). A lista mostra nome, categoria, situação e código; e-mail e CPF (mascarados) ficam no detalhe. Abrir e voltar mantém o termo, a quantidade e a posição (âncora no item). |
| 3 | Kit: "Economize até R$ 560,00" sugere economia líquida | Feito | "Até R$ 560,00 em descontos nos ingressos". Nos detalhes: "O preço do kit não está descontado desse valor." |
| 4 | /VendaKit: galeria passa da tela em 320–330 px | Feito | Até 640 px a galeria fica dentro do cartão (sem margem negativa). Conferido de 320 a 1.280 px. |
| 5 | Recebimentos abre em evento sem vendas (R$ 0,00) | Feito | Abre no evento com o pagamento mais recente; mostra "Totais de *evento*"; lembra o último evento escolhido; "Todos os eventos" soma o valor pago de cada evento no mesmo período, com link para cada um. |
| 6 | Bilheteria: "Ingresso do espetáculo" repetido e botão de registrar a 1.414 px (360 px) | Feito | Produto aparece uma vez (título); cada categoria tem valor e − quantidade +; total e "Registrar venda" ficam fixos no rodapé do celular. A confirmação continua explícita no botão. A tabela de vendas da sessão rola na horizontal, e o cabeçalho deixou de sobrepor marca e conta em 320 px. |

## Orientações menores

- **Novo kit (recolher validade personalizada):** já atendido. As datas próprias só aparecem ao escolher "Datas próprias" ou "Definir início e/ou fim".
- **Novo evento (recolher a seção de capa):** feito por decisão do usuário (31/12/2026). A seção de imagens começa recolhida, e o resumo mostra o estado: "Nenhuma imagem · obrigatória para publicar" com "Adicionar", ou a miniatura da capa e "N de 10 imagens" com "Ver e editar". Ela abre sozinha quando há erro de imagem (também ao vir da revisão), imagem recusada ou logo após enviar, reordenar, excluir ou trocar a capa.
- **Participantes (prazo repetido no topo e na barra):** não alterado nesta rodada. A barra fica fixa no celular e é o único lugar visível ao rolar; o topo é a primeira leitura. Fica registrado para decisão do produto.

## Verificação

- Testes automáticos novos para cada item (busca com 25 resultados, texto do kit, atalho de correção, abertura de Recebimentos e consolidado, Bilheteria com produto único).
- Navegador: participantes com e sem JavaScript (375 px), Bilheteria de 320 a 1.280 px, /VendaKit em 11 larguras e varredura de 260 telas (administração e compradora, computador e celular) sem achados.
