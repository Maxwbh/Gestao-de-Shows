# Revisão de UX — Gestão de Shows

Situação em 04/12/2026. Os achados vêm da leitura das HUs, dos fluxos e do código dos protótipos; a validação com usuários é a próxima etapa.

## Prioridades por jornada

| Prioridade | Jornada e HUs | Componente e critério | Situação |
|---|---|---|---|
| P0 | Criar e publicar evento · [HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) a 145, 181 | Indicador de rascunho ("Salvo às …", "Falha ao salvar" com nova tentativa) e checklist acionável: cada pendência abre a etapa com o campo marcado e volta à revisão | **Feito no protótipo** (T01, T02–T05, E01) |
| P0 | Cadastro de kit · [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a 162, 167 | Evento selecionado, composição e resumo lado a lado, períodos de venda e de uso separados, revisão antes de salvar, "Definir desconto" com prévia, filtros na lista | **Feito no protótipo** (K01–K03) |
| P0 | Cadastros e atendimento · [HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md), 177, 180 | Tabela com filtros preservados ao voltar e ficha do registro; mostrar pedido, evento e destinatário mascarado antes de reenviar; diferenciar lista vazia, sem resultado e erro | **Pendente** (A04 tem busca e situação; falta a ficha contextual) |
| P0 | Check-in · [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), 071, 074, 176 | Leitura com campo manual e cartão de resultado (válido, usado, inválido por texto e ícone); alerta de meia pede conferência do documento; foco volta à leitura | **Feito no protótipo** (P01–P03) |
| P0 | Compra e emissão · [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) a 057, 120 a 122 | Resumo do pedido com desconto, taxa quando configurada, total e prazo da reserva; confirmar preço alterado; distinguir pagamento pendente, confirmado e ingresso disponível | **Só wireframe** (fluxo de telas B05–B07); kits e compra com cupom no protótipo (K04–K07) |
| P1 | Cupons · [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), 134 | Prévia do desconto e total previsto; "Copiar código" com retorno; link com cupom | **Feito no protótipo** (C01–C04) |
| P1 | Ações sensíveis · [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), 018, 082, 177 | Diálogo com o que é afetado, motivo quando exigido e verbo específico ("Cancelar evento"); foco volta ao botão de origem | **Feito no protótipo** (E05) |

## Não alterar (decisões do usuário)

- Comprar kit ou ingresso exige conta de comprador; não há compra como convidado ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)).
- Cupom de kit vale só na Inteira; com outro cupom ou na Meia, a mensagem é "Cupom não disponível para esta compra" ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
- Não há troca de cupom por ingresso: o ingresso é sempre comprado, com o cupom na tela de compra.
- Mudança depois de vendas mostra aviso; capacidade menor que os ingressos comprados mostra aviso importante ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
- Kit com desconto a definir bloqueia a venda de ingressos; o comprador nunca vê cupom a definir na compra ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)).
- "Ingresso para entrada" fica salvo no aparelho e abre sem internet ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).
- Cortesia é feita via cupom de 100% ou via kit emitido sem cobrança ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md)); kit sem cobrança conta como vendido; cupom de cortesia aparece como "Enviado" até a compra e todos ficam em Cupons.

## Componentes reutilizáveis em Django

| Componente | Uso inicial |
|---|---|
| Campo com mensagem e resumo de erros | Assistente, cadastros, cupom e checkout. Manter dados, associar a mensagem ao campo e levar ao primeiro erro |
| Tabela com filtros e estados da lista | Eventos, cadastros, pedidos, cupons e kits. Filtros na URL e paginação quando o volume pedir |
| Diálogo e painel lateral | Formulários curtos e confirmações. Teclado, foco visível, Escape quando seguro e foco restaurado |
| Indicador de situação | Rascunho, vendas (Agendada, Aberta, Fechada), pagamento, emissão e check-in. Sempre texto + cor |
| Barra de ações e resumo | Publicação e checkout. Uma ação principal; total, prazo e próximo passo visíveis no celular |

Primeiras versões com templates Django, HTML semântico, tokens da M&S e HTMX onde houver atualização parcial. JavaScript específico só para leitura de QR e interação local.

## Próximos testes com usuários

1. Produtor cria evento, corrige uma pendência pelo checklist e retoma o rascunho.
2. Administrador cadastra o Kit Expressar com X a definir, vê a venda de ingressos bloqueada e define o desconto para liberá-la.
3. Comprador compra o kit e, depois, um ingresso com o cupom.
4. Portaria testa ingresso válido, meia-entrada e QR já usado.

Em cada percurso, observar conclusão sem ajuda, retornos indevidos, erros e se a pessoa entende o próximo passo. Repetir no celular e pelo teclado.
