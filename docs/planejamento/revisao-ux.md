# Revisão de UX — Gestão de Shows

A revisão reúne a avaliação inicial de HUs, fluxos e protótipos de 04/12/2026 e duas rodadas de análise das telas da aplicação Django.

## Revisão das telas da aplicação Django

As duas rodadas cobrem 15 capturas da [galeria da aplicação](../aplicacao/README.md). Os itens abaixo são propostas de UX. A interação em desktop e celular ainda precisa ser validada.

### Administração

O painel da produtora deve ter navegação própria, com menu lateral por função e acesso à vitrine pela ação **Ver página do evento**. Dentro do evento, manter nome, status e sessão selecionada visíveis. Usar cabeçalhos compactos, valores alinhados à direita e estados identificados por texto.

| Prioridade | Tela | Achado | Mudança proposta |
|---|---|---|---|
| P1 | Meus eventos · APP-02 | Várias sessões alongam a linha e afastam a ação do nome do evento. | Mostrar próxima sessão, quantidade de sessões, local e status. Acrescentar filtros de situação e período. Preservar busca e filtros ao voltar. |
| P1 | Painel do evento · APP-43 | Filtros, ações, abas e cartões se acumulam no topo. No print, um valor monetário quebra em duas linhas. | Compactar cabeçalho. Destacar vendidos, disponíveis, aguardando pagamento e valor pago. Reunir os controles de venda em **Vendas** e descrever o efeito de abrir ou fechar. |
| P1 | Data e local · APP-04 | Sessões repetem formulários altos. O nome do local é cortado e a captura usa datas e horários em formato americano. | Resumir sessões prontas em linhas editáveis. Priorizar data, início e local. Exibir datas em DD/MM/AAAA e horas em 24h. Ao editar o limite do local, indicar as sessões afetadas. |
| P1 | Cadastro de ingressos · APP-07 | Modelos, ingresso salvo e resumo têm peso semelhante. Editar, duplicar e excluir competem entre si. | Mostrar modelos ao criar, priorizar o ingresso salvo na edição e agrupar ações secundárias. Distinguir capacidade da sessão, limite do ingresso e limite de meia-entrada. |
| P1 | Novo kit e lista de kits · APP-53 e APP-54 | A revisão e o resumo lateral repetem dados. A pendência fica longe da ação e o filtro **Todas · /** aparece incompleto. | Organizar em **Dados do kit → Cupons → Validade**, com um resumo e uma ação principal por etapa. Na lista, destacar estado, preço, vendidos e pendência. Colocar **Resolver pendência** junto à causa e verificar a contagem do filtro. |
| P0 | Revisar e publicar · APP-33 | **Abrir ao publicar** aparece com selo **Fechada** e campos de agendamento. O botão final menciona apenas a publicação. | Mostrar **Agora: fechada** e **Ao publicar: aberta**. Exibir datas quando **Agendar venda** estiver selecionado. Usar **Publicar e abrir venda de ingressos** quando a ação fizer ambos. |
| P1 | Participantes · APP-44 | O CPF do comprador aparece na célula identificada pelo nome do participante. | Distinguir comprador e participantes no detalhe do pedido. Exibir filtros ativos, indicar o alcance do CSV e confirmar o destinatário antes de reenviar. |
| P1 | Portaria · APP-46 | **Abrir a tela de check-in** aparece depois de equipe, indicadores e ocorrências. | Colocar **Abrir check-in** e **Copiar link da portaria** no topo. Exibir sessão, presentes, faltantes e recusas. Reunir concessão e revogação em **Equipe e acessos**. No celular, priorizar **Ler QR Code** e **Buscar participante**. |

### Comprador

| Prioridade | Tela | Achado | Mudança proposta |
|---|---|---|---|
| P1 | Vitrine · APP-20 | Os cartões mostram nome e data, com pouca indicação do local e da situação da venda. | Incluir busca e padronizar capa, título, data, local e situação. Mostrar **Ver evento** e usar uma capa neutra quando faltar imagem. |
| P1 | Página do evento · APP-21 | A capa ocupa boa parte da tela e o botão vem depois da lista de quantidades. | Trazer título, data, local e **Escolher ingressos** para o início. No celular, mostrar quantidade, total e **Continuar** após selecionar. Agrupar as opções de meia-entrada com acesso aos critérios de elegibilidade. |
| P1 | Carrinho · APP-23 | O desconto aparece por ingresso, mas o campo de cupom fica distante do total. | Colocar **Tenho um cupom** junto ao resumo. Informar quantos ingressos receberam desconto e por que algum ficou de fora. Preservar código, sessão e seleção ao voltar ou entrar na conta. |
| P1 | Pix · APP-26 | **Copiar código Pix** fica abaixo do QR e do código longo. **Atualizar** disputa atenção com a ação principal. | No celular, mostrar valor, vencimento e **Copiar código Pix** primeiro. Orientar o uso do Pix Copia e Cola após a cópia. Manter QR para pagamento em outro aparelho, recolher os detalhes do pedido e usar **Verificar pagamento** na consulta manual. |
| P0 | Compra confirmada · APP-27 | A mensagem diz que os ingressos estão sendo emitidos, enquanto os itens já aparecem disponíveis. | Gerar a mensagem a partir dos estados reais de emissão. Informar quantos ingressos podem ser abertos, destacar **Ver meus ingressos** e agrupar os participantes por sessão. |
| P1 | Meus ingressos · APP-28 | O pedido é o título principal e o evento se repete por ingresso. | Agrupar por evento e sessão, com os próximos primeiro. Evidenciar **Abrir QR Code** e manter PDF e número do pedido como informações secundárias. Dar acesso a **Meus kits** pela área da conta. |

### Referências para as propostas

- **Shopify Admin** usa busca, filtros e visualizações reutilizáveis em listas operacionais. [Busca e filtros da Shopify](https://help.shopify.com/pt-BR/manual/products/searching-filtering)
- **Odoo Eventos** mantém data, local e participantes no contexto do evento. O balcão de registro oferece leitura e seleção manual. [Eventos](https://www.odoo.com/documentation/20.0/pt_BR/applications/marketing/events/event_setup/create_events.html) · [Balcão de registro](https://www.odoo.com/documentation/20.0/pt_BR/applications/marketing/events/registration_desk.html)
- **GOV.UK Design System** oferece um padrão de revisão antes da confirmação, com acesso aos dados que precisam de correção. [Check answers](https://design-system.service.gov.uk/patterns/check-answers/)
- **Sympla** coloca a aplicação do cupom no quadro de ingressos. **Sympla e Eventbrite** dão acesso ao ingresso pelo e-mail e pela conta. [Cupom na Sympla](https://ajuda.sympla.com.br/hc/pt-br/articles/204767825-Como-posso-utilizar-c%C3%B3digos-promocionais) · [Ingressos na Sympla](https://ajuda.sympla.com.br/hc/pt-br/articles/115005427246-Como-acessar-meus-ingressos) · [Ingressos na Eventbrite](https://www.eventbrite.com/help/en-us/articles/319355/where-are-my-tickets/)

### Validação das melhorias

1. Antes de publicar, pedir ao produtor que explique onde a página ficará visível e quais vendas abrirão. Conferir os modos manual e agendado.
2. Pedir que o produtor encontre um evento, retome o cadastro, ajuste uma sessão e resolva uma pendência de kit. Ao voltar, conferir os filtros da lista.
3. No celular, encontrar um evento, aplicar um cupom parcialmente elegível, copiar o Pix e retornar à compra. Conferir o estado quando o Pix expira e quando apenas parte dos ingressos foi emitida.
4. Localizar um ingresso e abrir seu QR Code pelo celular. Na portaria, iniciar o check-in e identificar a sessão correta antes da primeira leitura.

## Avaliação inicial dos protótipos — 04/12/2026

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
2. Administrador cadastra um kit com desconto a definir, vê a venda de ingressos bloqueada e define o desconto para liberá-la.
3. Comprador compra o kit e, depois, um ingresso com o cupom.
4. Portaria testa ingresso válido, meia-entrada e QR já usado.

Em cada percurso, observar conclusão sem ajuda, retornos indevidos, erros e se a pessoa entende o próximo passo. Repetir no celular e pelo teclado.
