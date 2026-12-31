# HU-173 — Modelos de e-mail · M · OD

[Índice das HUs](../README.md) · [EP15 — Cadastros da administração](README.md)

**Como** produtor, **quero** editar os modelos de e-mail enviados pelo sistema, **para** usar a linguagem da produtora.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Cadastros › Modelos de e-mail` com todos os modelos do sistema e personalizados; variáveis de cada tipo na tela, desconhecidas recusadas ao salvar; prévia com dados de exemplo; Enviar teste para mim (só para quem está logado, fora do log); Restaurar texto padrão; sistema não exclui. Log de envios por destinatário com filtros. O convite da equipe usa o modelo. Aguardando pagamento (ao gerar o Pix ou o link do cartão), Pix expirado (pedido com Pix que expira) e lembrete de usos do kit (7 e 1 dia antes do fim das vendas) são enviados uma vez cada; o boleto é da Release 2.

<a href="../../../imagens/aplicacao/APP-100-modelos-de-email.png"><img src="../../../imagens/aplicacao/APP-100-modelos-de-email.png" alt="Modelos de e-mail" width="720"></a>
<a href="../../../imagens/aplicacao/APP-101-editar-modelo-de-email.png"><img src="../../../imagens/aplicacao/APP-101-editar-modelo-de-email.png" alt="Editar modelo com prévia" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** S05 Modelos de e-mail

<a href="../../../imagens/prototipo/S05.png"><img src="../../../imagens/prototipo/S05.png" alt="S05 · Modelos de e-mail" width="720"></a>

<a href="../../../imagens/prototipo/S05-data-local.png"><img src="../../../imagens/prototipo/S05-data-local.png" alt="S05 · Modelo "Data e local definidos (titulares de kit)"" width="720"></a>
<a href="../../../imagens/prototipo/S05-kit-aberta.png"><img src="../../../imagens/prototipo/S05-kit-aberta.png" alt="S05 · Modelo "Venda de ingressos aberta (titulares de kit)"" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S05 Modelos de e-mail

<a href="../../../imagens/prototipo-administracao/S05.png"><img src="../../../imagens/prototipo-administracao/S05.png" alt="S05 · Modelos de e-mail (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Modelos de exemplo: confirmação do pedido com ingresso, aguardando pagamento, Pix expirado, boleto emitido (Release 2), lembrete antes do evento, evento adiado, evento cancelado, reembolso concluído, cupons do kit, desconto de kit definido, venda de ingressos aberta (titulares de kit, [HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)), lembrete de usos restantes do kit (7 e 1 dia antes do fim das vendas, [HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)), cortesia, convite da equipe.
- Variáveis entre chaves, com lista de apoio na tela: `{nome}`, `{evento}`, `{data}`, `{local}`, `{link_ingresso}`, `{codigo_pedido}`, `{cupons}`, `{cupons_restantes}`, `{fim_vendas}`, `{linha_digitavel}`.
- Pré-visualização com dados de exemplo e "Enviar teste para mim".
- Modelos de sistema podem ser editados, mas não excluídos; "Restaurar texto padrão".
- Log de envio por destinatário ([HU-091](../EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md)).
- O preview valida variáveis do tipo de mensagem e identifica as desconhecidas. O envio de teste vai ao endereço do usuário autenticado e não altera os envios programados.
