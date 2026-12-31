# Avaliação de UX — rodada 3.1 (31/12/2026): compra de kits e ingressos

Esta rodada testou o commit `27bf4ff` de `planejamento` com 50 compradores simulados:
- 100 pedidos confirmados, 145 ingressos e 100 cupons;
- 138 telas renderizadas;
- 977 testes automatizados aprovados.

A rodada também classificou 1.485 itens de três referências de interface (Taste Skill, Transitions e React Bits). Os pagamentos foram simulados e os dados são fictícios.

## Problemas corrigidos

| Prioridade | Problema | O que mudou |
|---|---|---|
| Crítica | Pix dizia "Código copiado" mesmo quando a cópia falhava | `compra.js` só confirma uma cópia que deu certo, pela área de transferência ou pelo `execCommand`. Na falha, o código fica selecionado e o aviso diz "Não foi possível copiar. Toque e segure o código para copiar." O resultado é anunciado com `role=status`. A consulta de 5 em 5 s não redesenha mais o bloco do Pix, porque isso apagava o "Código copiado" e a seleção. |
| Crítica | Fichas de uma reserva vencida podiam preencher outro pedido na mesma aba | O rascunho guarda a conta e a assinatura de cada ingresso (sessão, tipo de entrada e tipo de ingresso). Ele só é oferecido numa reserva da mesma conta, com os mesmos ingressos na mesma ordem, em até 30 minutos. Nada é preenchido sem a pessoa tocar em "Usar participantes anteriores". Fichas já editadas ficam como estão. O rascunho é apagado ao usar, ao descartar, ao enviar a página ou quando não serve. |
| Alta | Texto do cupom pedia uma ação que o sistema já faz | O link de Meus kits agora diz: "escolha os ingressos. Vamos verificar seu cupom no carrinho." Quando a pessoa aplica à mão o mesmo código do link, a aplicação automática não se repete. Antes saíam "aplicado" e "não aplicado" juntos. |
| Alta | Botão de copiar o Pix exigia rolagem (12 de 18 telas) | No celular, a seção do Pix vem antes do resumo, na ordem valor, prazo, copiar e QR. No computador, código e QR ficam lado a lado. A 375 × 812 px, o botão começa em 623 px no ingresso (antes 981) e em 493 px no kit (antes 851). |
| Alta | "Continuar" do kit muito abaixo da primeira tela | No celular, a barra com o valor e "Continuar" fica presa embaixo da tela. Sem o aceite, o botão leva às regras e avisa "Marque o aceite das regras do kit para continuar." Sem JS, o servidor continua recusando. |

Um achado extra apareceu nesta revisão. Um comentário `{# … #}` de várias linhas aparecia como texto na tela do Pix. Ele foi corrigido, e um teste passou a barrar esse erro em todos os modelos.

## Melhorias recomendadas que dependem de decisão

Estas mudanças vão além de corrigir defeitos e mudam regra ou fluxo. Ficaram para decisão:

1. **Carrinho: escolher quais ingressos recebem o desconto.** A tela de pagamento já permite marcar os ingressos antes de aplicar um código. A proposta de "Remover deste ingresso" e "Escolher ingressos com desconto" no carrinho mexe na regra de aplicação do cupom.
2. **Participantes: cartões com anterior e próximo** por evento e sessão, com "Faltam 2 nesta sessão".
3. **Meus kits:** trocar "0 de 5 usados" por "5 usos disponíveis", com o histórico em segundo plano.
4. **Sessão:** área de toque de 44 px no "+" e categoria (Meia, PCD, 60+) sempre por texto.
5. **Ingressos:** acesso rápido ao QR, com PDF, agenda e reenvio agrupados como ações secundárias.
6. **Movimento:** transições de 120 a 180 ms, desligadas quando o sistema pede movimento reduzido.

A recomendação do revisor de manter o Django com HTML, CSS e JS próprios segue a arquitetura atual.

## Verificação

Navegador a 375 × 812 px, com o banco de demonstração:
- **Kit:** a barra aparece na primeira tela; sem o aceite, a página leva às regras; com o aceite, segue para o Pix.
- **Cópia do Pix com sucesso:** o conteúdo copiado confere com o código, e o "Código copiado" continua na tela depois de 6 s.
- **Cópia do Pix com falha nos dois caminhos:** o botão não confirma, o aviso aparece e o código fica selecionado.
- **Reserva vencida e nova reserva:** a nova reserva oferece o rascunho sem preencher nada; ao pedir, preenche as 3 fichas.
- **Rascunho de outra conta na mesma aba:** não aparece e é apagado.
