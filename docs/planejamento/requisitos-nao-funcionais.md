# Requisitos não funcionais

Criado em 09/12/2026 a partir da [revisão das HUs](revisao-historias.md). Os números são **propostas para validar** com a produtora e com a hospedagem (decisão em aberto nº 1 do [roadmap](roadmap.md)). Valem para o MVP (Release 1).

Base de dimensionamento (Festival Expressar): 2 sessões de 600 lugares, cerca de 150 a 180 titulares de kit e o pico na abertura da venda de ingressos, quando os titulares compram com os cupons.

| Tema | Requisito | Como verificar |
|---|---|---|
| Carga na abertura da venda | Atender **300 usuários simultâneos** na página do evento e na compra, com resposta em até **2 s** (p95) e sem vender acima da capacidade da sessão. | Teste de carga antes de cada abertura de venda. |
| Estoque | Nenhuma venda acima da capacidade da sessão e nenhum uso de cupom além do saldo, mesmo com pedidos simultâneos (baixa atômica, [arquitetura](arquitetura.md)). | Teste de concorrência automatizado. |
| Disponibilidade | **99,5%** no mês; **99,9%** nas janelas críticas (abertura da venda de ingressos e dia do evento, das 2 h antes da 1ª sessão ao fim da última). Manutenção nunca nessas janelas. | Monitor externo de disponibilidade. |
| Portaria | Leitura do QR com resposta em até **1 s** (p95) com internet; sem internet, a portaria só consulta ([HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md)). Plano de contingência: roteador 4G e lista impressa. | Ensaio com o leitor no local antes do evento. |
| Pagamentos | Nenhum pagamento confirmado sem ingresso ou cupom emitido; reprocessamento de avisos do banco sem duplicar ([HU-121](historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)). | Teste com avisos repetidos e fora de ordem no sandbox. |
| Backup | Backup do banco **diário**, guardado por **30 dias**, fora do servidor da aplicação; perda máxima de dados de **1 hora** (RPO) com log contínuo; volta em até **4 horas** (RTO). | Teste de restauração a cada 3 meses. |
| Segurança | HTTPS em tudo; senhas com hash forte; sessão do administrador expira em 8 h; tentativas de login limitadas; segredos do banco fora do código; dependências com correções de segurança em dia. 2FA na Release 2 ([HU-006](historias/EP01-contas-e-permissoes/HU-006-autenticacao-em-dois-fatores.md)). | Revisão de segurança antes de ir para produção. |
| Dados pessoais (LGPD) | Prazo de guarda dos pedidos e dados fiscais conforme exigência legal (**validar com o jurídico**); CPF, CNPJ e celular guardados planos; a anonimização fica para o futuro, sem release definida (usuário, 09/12/2026) ([HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md), [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md)). Logs sem CPF completo. | Revisão com o jurídico. |
| Acessibilidade | Telas do comprador e da portaria em **WCAG 2.1 nível AA**: contraste, foco visível, uso por teclado e leitor de tela, alvos de toque de 44 px. | Verificação automática e teste manual com leitor de tela. |
| Celular | Compra, "Meus ingressos" e portaria funcionam em celulares de 360 px de largura, em Android e iOS recentes. Ingresso salvo no aparelho para abrir sem internet ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)). | Teste em aparelhos reais. |
| Monitoramento | Alertas para erro de pagamento, fila de e-mail parada, falha de emissão e indisponibilidade; registro de erros com o pedido afetado. | Alerta de teste antes de cada abertura de venda. |
| E-mail | Confirmação do pedido entregue em até **5 minutos**; domínio com SPF, DKIM e DMARC. | Envio de teste ([HU-173](historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md)). |
