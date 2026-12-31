# Avaliação de UX — 3ª rodada (31/12/2026): triagem

A terceira rodada reteste a branch `planejamento` no commit `c7a8ff9`, com 100 contas simuladas. Os seis problemas da [2ª rodada](avaliacao-ux-r2.md) foram aprovados nos cenários avaliados, e a rodada recomenda continuar a homologação. Ela também apontou três problemas novos. Todos os dados de teste são fictícios.

| # | Problema | Situação | O que mudou |
|---|----------|----------|-------------|
| R3-01 | Reserva vencida no celular: o topo dizia "prazo encerrado", mas a barra mantinha a hora antiga e "Ir para pagamento" | Feito | Quando o contador local chega a zero, e sempre que a pessoa volta de outra aba, a tela consulta o servidor (`/pedido/N/reserva/`). Só o servidor decide se a reserva venceu, porque o relógio do celular pode estar errado. Vencida, o topo, a barra e os botões mudam juntos para "Reserva expirada" e "Verificar disponibilidade", e o envio do formulário passa a levar à tela de reserva expirada. Lá, "Pôr os ingressos de novo no carrinho" reconfirma preço e lugares. As fichas ficam guardadas na aba e voltam na reserva seguinte, na mesma ordem, se nada foi editado. |
| R3-02 | Portaria acima de 200 resultados: "Ver mais" repetia os mesmos 200 | Feito | No teto, o botão sai, e a tela mostra "Há mais de 200 resultados. Refine pelo nome, código do ingresso ou número do pedido." Testes cobrem os casos equivalentes a 199, 200 e 201 resultados. |
| R3-03 | `ana..lima@example.test` ficava verde no navegador e era recusado pelo servidor | Feito | O navegador segue as regras do `validate_email` do Django: parte local sem ponto no início, no fim ou repetido; domínio com rótulos válidos e terminação de pelo menos 2 letras. Comparação em 22 endereços: os dois concordam em 21. A exceção é o e-mail com IP entre colchetes (`ana@[127.0.0.1]`), que o navegador recusa e o servidor aceita. A validação definitiva continua no servidor. |

## Decisões de produto

- **Novo evento.** O revisor recomendou manter a capa visível, mas a versão avaliada (`c7a8ff9`) ainda não tinha a seção recolhida. O usuário decidiu recolher a capa (31/12/2026), e a decisão foi mantida. A sugestão de texto foi adotada.
  - Topo do cadastro: "Salve o rascunho só com o nome. A revisão mostra o que falta para publicar."
  - Resumo da capa segue a regra real de publicação:
    - com sessão: "obrigatória para publicar";
    - sem sessão (data e local a definir): "necessária para vender ingressos", porque o evento só idealizado pode ser publicado sem imagem.
- **Novo kit.** Aprovado como está.
- **Participantes.** O prazo continua no topo e na barra, agora sincronizados no vencimento (R3-01).

## Verificação

- Testes automáticos novos:
  - consulta da reserva (válida, vencida e de outro comprador);
  - busca no teto e abaixo dele;
  - textos do Novo evento;
  - presença das regras de e-mail e do vencimento no script.
- No navegador, a 375 px, com o banco de demonstração:
  - três fichas preenchidas e página rolada até o fim;
  - reserva vencida no servidor e consulta feita na volta à aba;
  - topo, barra e botões mudaram juntos;
  - "Verificar disponibilidade", "Pôr os ingressos de novo no carrinho" e nova reserva com as três fichas de volta e o aviso para conferir.
