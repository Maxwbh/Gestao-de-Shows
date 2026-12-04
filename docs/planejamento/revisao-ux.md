# Revisão de UX — Gestão de Shows

> Atualizado em 03/12/2026: mapa, setores e lugares numerados saíram do MVP (1 ingresso, em qualquer lugar). A linha "Assentos e mapa" foi retirada; o material está na branch `release-3-mapa-setores`.

> Atualizado em 04/12/2026: não existe resgate de cupom de kit. O cupom de kit dá desconto (R$ ou %, até 100%) na compra de 1 ingresso, na tela de compra normal, sem complemento nem período de resgate. As menções a "cartão de resgate", "período de resgate" e "resgate" abaixo valem para o cupom de kit nessa compra. No percurso 3, o comprador escolhe a sessão e Inteira ou Meia, não o lugar.

## Prioridades por jornada

| Prioridade | Jornada e HUs | Observação no material atual | Componente recomendado e critério de aceite |
|---|---|---|---|
| P0 | Criar e publicar evento · HU-140 a HU-144 | O assistente tem etapas e checklist. A gravação local ignora falhas e a publicação pendente depende de localizar a ação de correção. | **Indicador de rascunho + checklist acionável.** Exibir “Salvando”, “Salvo” ou “Falha ao salvar” com nova tentativa. Cada pendência abre e foca o campo correspondente. Voltar mantém os dados já preenchidos. |
| P0 | Cadastros e atendimento · HU-175, HU-177, HU-180 | A administração usa o mesmo formulário e a mesma tabela para operações de naturezas diferentes. Busca e situação existem, mas falta contexto para ações sobre um pedido. | **Tabela responsiva + ficha contextual.** Manter busca e filtros ao voltar. Mostrar ações no registro selecionado. Exibir pedido, evento e destinatário mascarado antes de reenviar. Diferenciar lista vazia, ausência de resultados e erro de carregamento. |
| P0 | Check-in · HU-070, HU-071, HU-074, HU-176 | A versão autônoma usa prompt para digitar o código e confirm para meia-entrada. | **Tela de leitura com campo manual e cartão de resultado.** Exibir evento e operador, distinguir válido, usado e inválido por texto e ícone, e solicitar conferência de documento antes de registrar a presença. Após fechar o resultado, retornar o foco à leitura ou ao campo manual. |
| P0 | Compra e emissão · HU-050, HU-052 a HU-057, HU-120 a HU-122 | O HTML do assistente simula preço e cupom. O checkout completo está descrito nos fluxos. | **Resumo persistente de pedido + status de pagamento.** Exibir itens, desconto, taxa quando aplicável, total e prazo da reserva na mesma tela. Confirmar preço alterado antes de cobrar. Distinguir pagamento pendente, confirmado e ingresso disponível. Na expiração, indicar como escolher novamente. |
| P1 | Cupons e kits · HU-130, HU-134, HU-160 a HU-168, HU-181 | O cupom rápido e os kits têm fluxos próprios. Os controles devem comunicar efeitos diferentes para evitar aplicação indevida. | **Prévia de desconto + cartão de resgate.** Cupom promocional exibe elegibilidade e total previsto. Cupom de kit exibe direito, período de resgate e eventual complemento. Confirmação oferece “Copiar código” com feedback e link quando disponível conforme HU-134. |
| P1 | Ações sensíveis · HU-017, HU-018, HU-082, HU-177 | Confirmações genéricas do protótipo deixam de indicar quais registros e compradores serão afetados. | **Diálogo contextual.** Exibir entidade, consequência e motivo quando exigido. Usar verbos específicos como “Inativar local” e “Cancelar evento”. Ao cancelar o diálogo, devolver o foco ao botão de origem. |

> Atualizado em 04/12/2026: alterações depois de vendas (local, capacidade, data) mostram aviso ao salvar; se a capacidade ficar menor que os ingressos comprados, o aviso é importante e diz quantos excedem. O administrador trata os casos fora do sistema (HU-015). Cupom de kit com outro cupom ou na Meia mostra "Cupom não disponível para esta compra" (HU-164, HU-165). Comprar kit ou ingresso exige login de comprador; não há checkout como convidado (HU-001).

## Componentes reutilizáveis em Django

| Componente | Uso inicial |
|---|---|
| Campo com mensagem e resumo de erros | Assistente, cadastro, cupom e checkout. Manter dados, associar mensagem ao campo e levar ao primeiro erro após envio. |
| Tabela com filtros e estados da lista | Eventos, cadastros, pedidos, cupons e kits. Usar paginação quando o volume pedir e manter os parâmetros de busca e filtro na URL. |
| Diálogo e painel lateral | Formulários curtos e confirmações. Usar títulos claros, navegação por teclado, foco visível, fechar com Escape quando seguro e restaurar foco. |
| Indicador de situação | Rascunho, pagamento, emissão, check-in e resgate. Combinar texto e cor. Usar mensagens anunciáveis para mudança relevante, sem anunciar cada segundo da reserva. |
| Barra de ações e resumo | Publicação e checkout. Priorizar uma ação principal e manter total, prazo e próxima ação visíveis no celular. |

Implementar as primeiras versões com templates Django, HTML semântico, tokens atuais da M&S e HTMX onde houver atualização parcial. Reservar JavaScript específico para leitura de QR e interação local. Usar a mesma apresentação de erros quando a resposta for uma página completa ou um fragmento.

## Ordem sugerida para o próximo protótipo

1. Produtor cria evento, corrige uma pendência pelo checklist e retoma o rascunho.
2. Atendimento encontra um pedido e confirma o reenvio a partir da ficha.
3. Comprador escolhe lugar, aplica desconto e acompanha pagamento ou expiração.
4. Portaria testa ingresso válido, meia-entrada e QR já utilizado.

Em cada percurso, observar conclusão sem ajuda, retornos indevidos, erros e se a pessoa entende o próximo passo. Repetir no celular e por teclado. Os achados desta revisão vêm da leitura das HUs, dos fluxos e do código dos protótipos. A validação com usuários é a próxima etapa.

## Material revisado

- [Histórias de usuário](historias-de-usuario.md)
- [Fluxo de telas](fluxo-de-telas.md)
- [Protótipo de administração](../../prototipo/administracao.html)
- [Protótipo de criação de eventos](../../prototipo/gestao-de-shows-prototipo.html)
