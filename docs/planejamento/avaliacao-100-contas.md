# Avaliação com 100 contas simuladas (30/12/2026)

Avaliação externa feita na branch `planejamento` (commit `f5d18e8`): 50 contas da equipe, em 10 funções e 5 níveis de familiaridade, e 50 compradores, cada um com um kit e um pedido de ingressos.
- Resultado da compra: valores, cupons e emissões conferiram com o banco.
- Os pontos abaixo foram conferidos na branch do PR, que tem 91 commits a mais, medindo as mesmas telas a 360 × 740 px com os dados de demonstração.

| # | Achado | Situação na branch do PR |
|---|---|---|
| 1 | Meus kits com rolagem lateral no celular; "Usar cupom" fora da tela | **Corrigido.** A causa era o topo do comprador logado: com o link Kits, a linha passava de 360 px em todas as telas, chegando a 388 px. Até 420 px, o Carrinho vira ícone com contador (o nome continua para leitor de tela) e a linha pode quebrar. Sem rolagem lateral de 320 a 768 px. O conteúdo de Meus kits já cabia. |
| 2 | Menu da administração ocupa a primeira tela | **Já atendido** (menu recolhido no celular): o título fica a cerca de 220 px do topo em todas as telas medidas. |
| 3 | Portaria depende de uma segunda liberação | **Já atendido** pela regra de 22/12/2026: a permissão da Portaria acompanha a equipe da portaria do evento nos dois sentidos, e a lista de usuários tem `Liberar espetáculo`. |
| 4 | Convite, um perfil por pessoa, abrangência | **Já atendido** pela regra de 22/12/2026: cadastro direto, perfis somados, Administrador, Produtor e Financeiro no sistema todo, Portaria e Bilheteria por espetáculo. |
| 5a | Compra do kit: "2 cupons por kit · 1 kit = 2 cupons" | **Corrigido:** "Você recebe 2 cupons · restam N kits"; com mais de um kit, "Você recebe 6 cupons (2 por kit)". |
| 5b | Aceite do kit: "uso dos cupons a venda de ingressos já está aberta" | **Corrigido:** "uso dos cupons até o fim das vendas (a venda de ingressos já está aberta)". As regras de uso e de reembolso não mudaram. |
| 5c | Participantes com 6 ingressos | **Corrigido.** O ingresso preenchido recolhe numa linha "Nome · e-mail · Editar" quando o foco sai dele; com erro do servidor, fica aberto e com os dados mantidos. A barra fixa do celular mostra "2 de 6 preenchidos · Reserva até HH:MM", com o total e a ação. A 375 px, de 3.089 para 2.146 px com todos preenchidos. |
| 5d | Carrinho com 6 ingressos | **Corrigido.** No celular, barra fixa com quantidade, total e Continuar (só CSS); o botão do resumo some para não repetir. O carrinho já media 1.869 px, e não 2.759 px. |
| 5e | Meus ingressos | **Já atendido:** abas Próximos, Histórico e Cancelados, sessões agrupadas com só a primeira aberta, agenda uma vez por sessão e PDF e cancelamento no ingresso. |
| 5f | "Comprar kit" junto de "Escolher ingressos" na página do evento | **Divergência, não aplicada:** por decisão anterior do usuário, o kit tem venda própria em `/VendaKit`, separada do evento (link Kits no topo). |
| 6 | Telas longas da administração | Aberto. Alturas medidas a 360 px na branch do PR: Kits do evento 4.705, Recebimentos 4.892, Produtora 2.847 (Salvar a 2.612), Novo kit 3.256, Lote de cupons 2.385, Cupom avulso 2.040 e Usuários 3.034. A avaliação tinha medido 5.957 em Usuários. |

Limites da avaliação, segundo o próprio relatório: roteiros simulados, sem pessoas reais. Ela não mede compreensão, abandono nem tempo de uso.
