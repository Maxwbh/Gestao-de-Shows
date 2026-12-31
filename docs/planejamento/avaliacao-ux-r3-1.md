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

## Melhorias recomendadas

Estas mudanças vão além de corrigir defeitos e mudam regra ou fluxo. O usuário aprovou as seis (31/12/2026), com os critérios na seção "Decisões e andamento" abaixo.

1. **Carrinho: escolher quais ingressos recebem o desconto.** A tela de pagamento já permite marcar os ingressos antes de aplicar um código. A proposta de "Remover deste ingresso" e "Escolher ingressos com desconto" no carrinho mexe na regra de aplicação do cupom.
2. **Participantes: cartões com anterior e próximo** por evento e sessão, com "Faltam 2 nesta sessão".
3. **Meus kits:** trocar "0 de 5 usados" por "5 usos disponíveis", com o histórico em segundo plano.
4. **Sessão:** área de toque de 44 px no "+" e categoria (Meia, PCD, 60+) sempre por texto.
5. **Ingressos:** acesso rápido ao QR, com PDF, agenda e reenvio agrupados como ações secundárias.
6. **Movimento:** transições de 120 a 180 ms, desligadas quando o sistema pede movimento reduzido.

### Decisões e andamento

| Melhoria | Decisão do usuário | Situação |
|---|---|---|
| 1. Carrinho | Aplicação automática, permitindo alterar individualmente os ingressos beneficiados: desmarcar e passar o benefício a outro ingresso elegível, total e saldo atualizados na hora, códigos diferentes no mesmo pedido, nunca dois descontos no mesmo ingresso, escolha mantida no pagamento. | Atendida pelo fluxo atual ("Aplicar" vale para todos os elegíveis; ⓧ por ingresso; "Usar CÓDIGO neste ingresso" nos demais). O exemplo do usuário (6 Inteiras de R$ 80,00 e 5 gratuidades → total R$ 80,00) virou teste: `MelhoriaDoCarrinho31`. |
| 2. Participantes | Carrossel manual por evento e sessão, com progresso; sem carrossel com uma sessão; sem avanço automático. | Feito: uma página por evento e sessão, abas com data, evento e progresso ("0/1" ou ✓), "Sessão 2 de 3" e "Falta 1 nesta sessão". Com uma sessão só, os ingressos ficam numa lista. Preencher não muda de página; só setas, abas, teclado, deslizar ou o botão "Ir à próxima sessão". |
| 3. Meus kits | Priorizar o saldo disponível e manter o histórico recolhido. | Feito: "4 usos disponíveis" em destaque e "2 de 6 usados" em texto secundário. |
| 4. Sessão | Área de toque mínima de 44 × 44 px; identificação discreta com texto e ícone (Meia, 60+ sem ícone, ♿ PCD). | Feito: "+" e "−" com 44 × 44 px; etiqueta do cadastro (texto e, quando há, ícone) acima do nome. A tabela de etiquetas da aprovação trazia Estudante como "Meia"; o usuário decidiu manter "Estudante" (31/12/2026), para a portaria saber qual documento pedir. |
| 5. Ingressos | Priorizar o QR Code e agrupar ações secundárias. | Feito: na página do ingresso, o QR vem antes de tudo e "Baixar PDF" deixou de ser o botão principal; PDF, agenda e carteira ficam num grupo logo abaixo. Em Meus ingressos, "Abrir ingresso" (com ícone de QR) vem logo após o cabeçalho da sessão e a agenda passou para o fim da lista. |
| 6. Movimento | Transições de 120 a 180 ms, respeitando o movimento reduzido. | Feito: tokens de 120 ms (rápida) e 180 ms (média); transições fixas de 300 e 400 ms passaram aos tokens. A regra global de movimento reduzido segue desligando todas. Ficam fora os indicadores contínuos (carregando, ao vivo) e o cronômetro da galeria, que não são transições. |

A recomendação do revisor de manter o Django com HTML, CSS e JS próprios segue a arquitetura atual.

## Verificação

Navegador a 375 × 812 px, com o banco de demonstração:
- **Kit:** a barra aparece na primeira tela; sem o aceite, a página leva às regras; com o aceite, segue para o Pix.
- **Cópia do Pix com sucesso:** o conteúdo copiado confere com o código, e o "Código copiado" continua na tela depois de 6 s.
- **Cópia do Pix com falha nos dois caminhos:** o botão não confirma, o aviso aparece e o código fica selecionado.
- **Reserva vencida e nova reserva:** a nova reserva oferece o rascunho sem preencher nada; ao pedir, preenche as 3 fichas.
- **Rascunho de outra conta na mesma aba:** não aparece e é apagado.
