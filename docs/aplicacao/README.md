# O que já foi desenvolvido

Telas que já funcionam na aplicação Django (`app/`), com prints reais. Os dados são fictícios e vêm do comando `dados_demo`. Atualizado em 22/12/2026.

A ordem do trabalho e o que falta estão no [plano de implementação](../planejamento/plano-de-implementacao.md). O protótipo navegável continua sendo a referência de como as telas devem ficar.

## Resumo

| Marco | Parte | Situação |
|---|---|---|
| 0 | Base do projeto: Django 5.2, PostgreSQL 16, Celery + Redis (worker e beat), Docker Compose, CI (lint, migrações em dia, checagem de produção e testes) | Feito |
| 0 | Entrar e sair do painel, rota de saúde `/saude/`, suporte técnico em `/suporte/` | Feito |
| 1 | Perfis de acesso do painel ([HU-005](../planejamento/historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)) | Feito |
| 1 | Meus eventos: lista, busca e `Continuar rascunho` | Feito |
| 1 | Assistente de criação ([HU-140](../planejamento/historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md)), etapas 1 Básico ([HU-010](../planejamento/historias/EP02-gestao-de-eventos/HU-010-criar-evento.md)), 2 Data e local ([HU-015](../planejamento/historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-020](../planejamento/historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) e 3 Ingresso ([HU-030](../planejamento/historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-032](../planejamento/historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-144](../planejamento/historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)) | Feito |
| 1 | Imagens do carrossel no Básico ([HU-145](../planejamento/historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)): até 10, capa, ordem, texto alternativo, recusa com motivo, compressão para a web | Feito, sem arrastar e soltar e sem recorte |
| 1 | Etapa 4 Revisar e publicar: resumo, checklist em dois grupos com correção que volta direto à revisão ([HU-143](../planejamento/historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)), publicar agora ou agendar ([HU-012](../planejamento/historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-147](../planejamento/historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md)), público ou só por link ([HU-148](../planejamento/historias/EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md)), venda de kits e venda de ingressos separadas, fechadas, abertas ou por data ([HU-181](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito |
| 1 | Cupom de lançamento ([HU-130](../planejamento/historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)), prévia Computador/Celular ([HU-142](../planejamento/historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md)), tela "Seu evento está no ar!" e página pública do evento | Feito |
| 1 | Tipos de entrada iniciais ([HU-171](../planejamento/historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)): Inteira e quatro meias de exemplo, editáveis | Feito |
| 1 | Conta do comprador: criar conta com CPF validado e aceite dos termos, confirmação do e-mail, entrar com bloqueio após 5 erros, redefinir senha ([HU-001](../planejamento/historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](../planejamento/historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)) | Feito, sem login social |
| 1 | Vitrine sem busca ([HU-040](../planejamento/historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md)), página do evento com sessão e quantidades ([HU-042](../planejamento/historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md)), carrinho do visitante e da conta ([HU-050](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)), cupom por ingresso ([HU-052](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md)), participantes e política do evento ([HU-051](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)) | Feito |
| 1 | Pix com QR e copia e cola, tela que muda sozinha, aviso assinado do banco, expiração pelo worker ([HU-053](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-121](../planejamento/historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)), pedido gratuito ([HU-120](../planejamento/historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md)), Meus ingressos ([HU-060](../planejamento/historias/EP07-area-do-participante/HU-060-meus-ingressos.md)) | Feito, com o banco simulado |
| 1 | Emissão do ingresso com QR assinado e PDF, um e-mail por participante, falhas registradas e retomadas pelo worker, tela Ingresso para entrada ([HU-056](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md), [HU-122](../planejamento/historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md)) | Feito, sem cópia offline no aparelho e sem carteira digital |
| 1 | Evento só idealizado na venda dos kits: publica só com o nome, `Definir depois` na etapa Data e local, "Data e local a definir" na página, na lista e na vitrine, usos de cupons disponíveis ao escolher o local, e-mails "Data e local definidos" e "Venda de ingressos aberta" aos titulares de kit, com nova tentativa pelo worker ([HU-015](../planejamento/historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-143](../planejamento/historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md), [HU-164](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-181](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito |
| 1 | Cadastros › Locais ([HU-020](../planejamento/historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md), [HU-177](../planejamento/historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)): lista com busca por nome e cidade e filtro por situação, cadastro completo, capacidade máxima que não fica abaixo da usada por um evento, inativar ou excluir com confirmação (em uso, só inativa), reativar revalida, auditoria, busca do endereço pelo CEP (BrasilAPI, com ViaCEP de reserva). No evento, só se escolhe o local e a capacidade do evento nele | Feito, sem foto e mapa |
| 1 | Configurações › Produtora ([HU-003](../planejamento/historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)), só para o Administrador: razão social, nome fantasia, CNPJ validado, contato, endereço, site e cor de destaque, com auditoria. `Buscar CNPJ` traz os dados da Receita Federal pela BrasilAPI e `Buscar endereço` usa o CEP | Feito, sem logo e redes sociais |
| 1 | Cliente real da Cobranca-API (`COBRANCA_API=on`): Pix pelo `POST /pix` com o txid, cancelamento pelo `PATCH`, evento assinado do gateway (`X-Signature`), só `pix.*` liquidado e confirmado pelo banco confirma o pedido. Sandbox do C6 ou produção é só configuração (`.env.exemplo`) | Feito, falta configurar o sandbox |
| 1 | Configurações › Conta de recebimento ([HU-007](../planejamento/historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)), só para o Administrador: banco (C6, Sicoob, Inter, Itaú), agência, conta, convênio e chave Pix; credenciais (client ID, client secret e certificado .crt + .key ou .pfx + senha) enviadas uma vez à Cobranca-API, que devolve o token `bapi_`; meios por venda de kits e de ingressos; cartão só no C6, com parcelas, sem juros até, taxas do contrato e a tabela de exemplo; salvar pede a senha; `Testar conexão` cria e cancela um Pix de R$ 0,01; aviso do certificado a 30 dias do vencimento; auditoria | Feito; o cartão pelo link do C6 entrou em 18/12/2026; boleto na Release 2 |
| 1 | Configurações › Usuários ([HU-004](../planejamento/historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), [HU-005](../planejamento/historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)): cadastro direto pelo Administrador, sem convite; abrangência pelo perfil (Administrador, Produtor e Financeiro: Sistema; Portaria e Bilheteria: só os espetáculos vinculados, pelo menos um); conta de comprador associada com confirmação; link para criar a senha (7 dias); lista com Nome e e-mail, Perfil, Acesso, Situação; suspender e reativar (operador só com espetáculo válido); links de convite antigos recusados; `revisar_equipe` para os cadastros antigos | Feito (18/12/2026) |
| 1 | Salvamento automático do rascunho nas etapas Básico, Data e local e Ingresso ([HU-141](../planejamento/historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md)): salva os textos 2,5 s depois de cada alteração, "Salvo às HH:MM", "Não foi possível salvar" com `Tentar novamente` e o texto mantido na tela; rascunhos na lista com a etapa e `Continuar rascunho` | Feito |
| 1 | Venda do kit na página do evento e Meus kits ([HU-163](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-164](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-197](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md)): seção Kits e pacotes, quantidade e aceite das regras, kit separado do estoque, Pix, cupons na confirmação, Meus kits com `Usar cupom` | Feito, com Pix e cartão pelo link do C6 (18/12/2026) |
| 1 | Painel do evento ([HU-100](../planejamento/historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md)): filtro por sessão, abrir e fechar a venda de kits e de ingressos, indicadores (vendidos, valor pago, aguardando, cortesias, check-ins, usos de cupom de kit), vendas por dia, ocupação por sessão e vendas por ingresso, atualizado a cada minuto | Feito |
| 1 | Participantes ([HU-101](../planejamento/historias/EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md)): aba do painel com situação (Pago, Aguardando, Cancelado, Presente) e origem (Venda, Kit, Cortesia), busca por nome, CPF, e-mail ou pedido, filtros, `Reenviar` ingresso e `Exportar CSV` com auditoria; Financeiro só consulta | Feito, sem perguntas, corrigir nome, cancelar e XLSX |
| 1 | Cortesias via cupom ([HU-035](../planejamento/historias/EP04-ingressos/HU-035-cortesias.md)): aba do painel para emitir e enviar o cupom nominal de 100% na Inteira, lista com a situação e o pedido de quem usou, reenviar, pausar, retomar e cancelar com auditoria; na compra, só a conta convidada usa | Feito |
| 1 | Kits do evento ([HU-160](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-161](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-162](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-163](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-164](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-167](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md)): aba do painel com totais, filtros e usos por cupom; cadastro com composição, modelo Expressar, X a definir, validade, resumo e revisão; com vendas só o nome muda; pausar, duplicar; definir desconto; emitir sem cobrança; cupons gerados no pagamento ou na emissão, com e-mail ao titular | Feito |
| 1 | Portaria do evento ([HU-176](../planejamento/historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md), [HU-075](../planejamento/historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md)): aba do painel com a equipe (perfil Portaria, portão opcional, acesso até 24 h após a última sessão, revogar com auditoria), entrada por sessão e ocorrências | Feito |
| 1 | Tela de check-in ([HU-070](../planejamento/historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), [HU-071](../planejamento/historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md), [HU-074](../planejamento/historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)): no celular, confirmar a sessão, ler o QR (câmera, leitor ou código), verde ou vermelho com o motivo, já utilizado com leitor e hora, meia com documento conferido, busca manual, consultar resultado após falha de conexão e teste do leitor | Feito, sem fila offline (Release 2) |

| 1 | Cupons no painel ([HU-130](../planejamento/historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), [HU-131](../planejamento/historias/EP10-marketing-e-comunicacao/HU-131-tipos-de-desconto.md), [HU-132](../planejamento/historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md), [HU-134](../planejamento/historias/EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md), [HU-135](../planejamento/historias/EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md)): lista com busca e filtros, novo e editar com os quatro tipos de desconto, regras em Mais opções (validade, limites, mínimo e máximo de ingressos, tipos, faixas por uso), código e link para divulgar, pausar, retomar e duplicar; lotes de códigos únicos com CSV ([HU-133](../planejamento/historias/EP10-marketing-e-comunicacao/HU-133-geracao-de-cupons-em-massa.md)); R$ por pedido e mínimo/máximo valem na compra | Feito (18/12/2026) |
| 1 | Cancelar e reembolsar ([HU-063](../planejamento/historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md), [HU-082](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)): o comprador cancela ingressos (ou o kit inteiro, sem uso dos cupons) em Meus ingressos e Meus kits; dentro dos 7 dias da compra e até 48 horas antes da sessão é na hora, fora disso vai para análise. Painel Financeiro › Reembolsos com fila, aprovar, recusar com motivo, cartão "Fazer no banco" com comprovante, devolução do Pix pela Cobranca-API e reembolso manual | Feito |
| 1 | Status, adiar e cancelar evento ([HU-011](../planejamento/historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md), [HU-017](../planejamento/historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), [HU-018](../planejamento/historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md)): `Status e histórico` no painel do evento, com transições validadas e histórico com quem e quando; o beat marca como Realizado 12 horas depois da última sessão. Adiar: nova data por sessão, motivo, prazo do reembolso (15, 30 ou 60 dias) e validade dos cupons estendida; revisão de quem será avisado e e-mail "Evento adiado"; no prazo, o reembolso é na hora. Cancelar: nome do evento digitado, vendas bloqueadas, reservas e cobranças em aberto canceladas, reembolso de todos os pagos (Pix automático, cartão na fila), kit só sem uso, cupons do evento cancelados, e-mail "Evento cancelado" e acompanhamento com reprocessamento | Feito |
| 1 | Financeiro › Recebimentos ([HU-080](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), [HU-081](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md), [HU-182](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md)): por evento e período, receita bruta, descontos, pagos (ingressos e kits separados, com o acréscimo do cartão), reembolsos e valor pago; por meio de pagamento e por tipo de ingresso; recebimentos por pedido com CPF completo e CSV; aba Kits com o valor pago por data, os usos de cupons disponíveis comparados à capacidade das sessões e CSV | Feito |
| 1 | Configurações de venda ([HU-112](../planejamento/historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md), [HU-172](../planejamento/historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md), [HU-019](../planejamento/historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)): regras de venda (reserva do carrinho, prazo para pagar, limite padrão por pedido, arrependimento de no mínimo 7 dias), políticas e textos com versões (rascunho, prévia, publicar com confirmação, histórico), política própria do evento e as páginas /termos/ e /privacidade/ | Feito |
| 1 | E-mails ([HU-173](../planejamento/historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md), [HU-091](../planejamento/historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md)): modelos de e-mail editáveis com variáveis por tipo, prévia com dados de exemplo, envio de teste, restaurar texto padrão e modelos personalizados; convite da equipe pelo modelo; log de envios por destinatário; e-mails automáticos do evento (após a compra, dias ou horas antes, após a sessão) | Feito |
| 1 | Clientes e pedidos ([HU-175](../planejamento/historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)): busca por nome, e-mail, CPF, nº do pedido ou participante; ficha com contato mascarado (revelar fica na auditoria), consentimentos, pedidos, ingressos, kits e cupons; reenviar ingresso ou cupons, corrigir nome do participante até o check-in com motivo e abrir reembolso | Feito |
| 1 | Borderô por sessão ([HU-194](../planejamento/historias/EP16-incentivo-a-cultura/HU-194-bordero-por-sessao.md)): aba Borderô no painel do evento, por sessão ou o evento todo; ingressos válidos por tipo e preço, cortesias, reembolsos, resultado da bilheteria e público pelo check-in; PDF para assinar e CSV, com "Parcial" antes do fim da sessão | Feito |
| 1 | Regerar cupom de kit vazado ([HU-183](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)): buscar cupom de kit com usos e titular mascarado; regerar com motivo finaliza o código antigo e manda ao titular um novo com os usos restantes; uso reservado que volta passa para o novo | Feito |
| 1 | Compra para várias pessoas e ingressos em meu nome ([HU-059](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md), [HU-067](../planejamento/historias/EP07-area-do-participante/HU-067-ingressos-em-meu-nome.md)): nome com pelo menos 2 letras, aviso de mesmo e-mail e confirmação de mesmo nome e e-mail; pedido por pessoa com e-mail mascarado, envio, abertura e `Reenviar ingresso`; Meus ingressos da participante com e-mail confirmado e selo "Comprado por"; e-mail do ingresso convida a criar a conta ou entrar; portaria sem acento. | Feito |
| 1 | Corrigir dados do participante ([HU-061](../planejamento/historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md)): nome e e-mail da mesma pessoa, com limite e prazo em Regras de venda; QR Code igual, ingresso reenviado, link antigo invalidado com e-mail novo e histórico no pedido | Feito |
| 1 | Agenda e Carteira ([HU-045](../planejamento/historias/EP05-vitrine-e-descoberta/HU-045-adicionar-ao-calendario.md), [HU-064](../planejamento/historias/EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md)): .ics anexo e links do Google Agenda e do Outlook no e-mail, no ingresso, em Meus ingressos e na página do evento; .ics atualizado no adiamento e no cancelamento; Carteira do Google (JWT assinado) e Apple Wallet (.pkpass assinado) com o mesmo QR, configuradas em Configurações › Carteira digital com as chaves cifradas | Feito |
| 1 | Pix Automático do kit ([HU-184](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-184-pix-automatico-do-kit.md)): até 6x mensais no C6, a 1ª parcela no QR que autoriza as próximas (Jornada 3); cupons após a 1ª; parcelas agendadas no banco 3 dias antes; parcela em atraso suspende os cupons e oferece "Pagar parcela com Pix"; reembolso limitado ao pago e recorrência cancelada | Feito |
| 1 | Incentivo à cultura ([HU-190](../planejamento/historias/EP16-incentivo-a-cultura/HU-190-regras-de-incentivo.md), [HU-191](../planejamento/historias/EP16-incentivo-a-cultura/HU-191-evento-incentivado.md), [HU-192](../planejamento/historias/EP16-incentivo-a-cultura/HU-192-plano-de-distribuicao-por-cotas.md)): regras de incentivo com a Lei Rouanet pré-carregada, evento incentivado com cópia da regra, marcas e crédito na página, no ingresso e nos e-mails, plano de distribuição por cotas com avisos, sessões exclusivas, cortesia com cota e exportação em PDF e CSV | Feito |
| 1 | Incentivo à cultura, lote B ([HU-193](../planejamento/historias/EP16-incentivo-a-cultura/HU-193-cortesias-para-entidades.md), [HU-195](../planejamento/historias/EP16-incentivo-a-cultura/HU-195-relatorio-de-democratizacao-de-acesso.md), [HU-196](../planejamento/historias/EP16-incentivo-a-cultura/HU-196-acoes-formativas-e-lista-de-presenca.md)): entidades com busca do CNPJ, lotes de cortesia emitidos na hora com link para a entidade, nomes dos beneficiários, liberar e redistribuir; ações formativas com inscrição por link ou CSV e lista de presença; relatório de democratização com medidas de acesso, fotos privadas, prazo da prestação de contas e avisos por e-mail, em PDF e CSV | Feito |
| 1 | Bilheteria ([HU-085](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-085-vendas-presenciais.md)): perfil Bilheteria, venda na porta por sessão com dinheiro, cartão ou Pix na maquininha, entrada já feita, e-mail opcional com os ingressos, vendas da sessão por meio, desfazer em 15 minutos (Administrador e Produtor a qualquer hora) e os valores no Financeiro › Recebimentos | Feito, sem controle de caixa |
| 1 | Conciliação e chargebacks ([HU-083](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md), [HU-084](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-084-chargeback.md)): conferência pedido × banco pela Cobranca-API (paga ou não, valor do Pix, Pix recebido sem pedido), automática todo dia com e-mail ao Financeiro, divergências abertas e resolvidas; chargeback registrado à mão bloqueia o pedido, os ingressos sem entrada e os cupons do kit, avisa por e-mail e registra o resultado da contestação | Feito; cartão conferido só pela situação, chargeback sem aviso automático do banco |
São 735 testes automáticos, todos passando no CI.

**Revisão profunda (21/12/2026).** Navegação por todas as telas com os 7 perfis e revisão do código por área. Foram corrigidos erros 500 (modelo de e-mail, abas do rascunho, valores e números fora do limite), permissões por evento (reembolsos, chargebacks, conciliação, cupons, modelos de evento), corridas (bloqueio do login, cupons, kits, clique duplo em Continuar, cupom durante o Pix), regras de dinheiro (reembolso × chargeback, painel com Pix Automático, Pix pago de pedido desistido), CSV sem fórmula e o horário do ingresso no fuso do evento. Os testes ficam em `test_revisao.py`.

**Identidade e ícones.** O cabeçalho mostra **Gestão de Shows** e, ao lado, a área (Painel da produtora, Portaria) ou, para o comprador, o nome da produtora; a assinatura da M&S fica no rodapé de todas as telas (`templates/_marca.html` e `templates/_rodape.html`). Os menus usam uma única família de ícones (Lucide, em `templates/icones/`), sempre com o texto: Eventos, Meus kits, Meus ingressos, Carrinho, Meus eventos, Portaria, Cupons, Locais, Produtora, Conta de recebimento e Equipe. Nos formulários, há ícone só em Falha ao salvar, Tentar novamente e Ingresso disponível. No celular, o menu do comprador fica só com o texto.

**Data e hora.** Todas as telas, e-mails, PDFs e exportações mostram data e hora como **dd/mm/aaaa hh:mm**, em 24 horas (só data: dd/mm/aaaa; só hora: hh:mm), no fuso do evento. Os campos de data são de texto com máscara (`static/datas.js`), não os campos nativos do navegador, que seguem o idioma do aparelho e mostravam mm/dd e AM/PM. O servidor lê esse formato e, por compatibilidade, o ISO (`comum/datas.py`).

## Telas

### Entrar

Login da equipe pelo e-mail. A sessão dura 8 horas.

![Tela de entrada do painel](../imagens/aplicacao/APP-01-entrar.png)

`Esqueci minha senha` pede o e-mail e envia um link que vale por 1 hora e só pode ser usado uma vez (HU-002).

![Esqueci minha senha](../imagens/aplicacao/APP-62-esqueci-minha-senha.png)

Depois do login, cada perfil cai na sua tela: Administrador e Produtor em Meus eventos, Financeiro em Recebimentos, Portaria no check-in e Bilheteria na bilheteria; o comprador, na vitrine. No site, quem é da equipe volta pelo menu da conta (`Trocar área`), e o menu lateral mostra só o que o perfil abre. Um perfil sem acesso à página (Financeiro, Portaria, membro suspenso ou comprador no painel) vê **Acesso negado**, com o e-mail de quem entrou e a orientação de pedir ao administrador da equipe; a mudança de perfil vale no próximo clique (HU-005).

![Acesso negado para a Portaria no painel](../imagens/aplicacao/APP-65-acesso-negado.png)

### Meus eventos

Lista os eventos que o perfil pode ver, com a próxima sessão e a quantidade ("+ 1 sessão · 2 no total", "Sessão única"; só com sessões passadas, a última), local e situação. O rascunho mostra a etapa em que parou e leva de volta a ela em `Continuar rascunho`; o agendado mostra quando será publicado; o publicado abre o painel do evento. A busca procura por evento ou local, com os filtros de situação e de período (a partir de hoje, próximos 30 dias, só passadas, data a definir). A busca e os filtros ficam guardados na sessão: ao abrir um evento e voltar (pelo menu ou pela trilha), a lista volta como estava; `Limpar filtros` desfaz.

![Meus eventos com rascunhos e eventos publicados](../imagens/aplicacao/APP-02-meus-eventos.png)

![Meus eventos filtrado por situação e período](../imagens/aplicacao/APP-02-meus-eventos-filtros.png)

### Assistente — 1. Básico

Nome primeiro, depois a capa e a descrição. A classificação etária fica em `Mais opções` (mostra o valor no resumo, "Livre" por padrão, e abre sozinha quando é outra). Com uma imagem, a seção se chama "Capa do evento"; com mais de uma, "Imagens do carrossel (n de 10)", e explica que a 1ª é a capa. Ao salvar, o evento nasce como rascunho e o assistente avança.

As imagens: até 10, JPG, PNG ou WebP, até 5 MB, mínimo 1200×600. Arquivo recusado aparece com o motivo (ex.: "8,4 MB, acima de 5 MB") e os botões `Enviar outra versão` e `Descartar`; os outros são enviados. Cada imagem tem `Definir como capa`, setas ↑ ↓, `Excluir` e texto alternativo. O sistema reduz e regrava em WebP.

![Etapa Básico com três imagens](../imagens/aplicacao/APP-03-basico.png)

**Salvamento automático (HU-141).** Num rascunho, a etapa Básico salva sozinha o nome, a classificação, a descrição e os textos alternativos 2,5 s depois da última alteração (as imagens continuam no `Enviar imagens`). Só o nome é obrigatório: sem ele, o rodapé avisa e nada é salvo. No primeiro salvamento de um evento novo, o rascunho é criado e o endereço da página passa a ser o dele, para não criar outro. A barra de ações fica fixa no rodapé com "Salvo às HH:MM". Se o salvamento falhar (sem conexão, servidor fora), o erro aparece uma vez só: num aviso vermelho no alto do formulário ("Não foi possível salvar. Seus dados continuam nesta tela", com `Tentar novamente` ao lado); o topo mostra só o estado breve "⚠ Não salvo" e o rodapé não repete o erro. Enquanto não salvou, `Salvar e continuar →` deixa de ser o botão em destaque. Ao clicar em `Salvar e continuar` (ou `Salvar e sair`, `Salvar e voltar à revisão`), a tela grava primeiro ("Salvando…" no botão) e só avança com a gravação confirmada; se falhar, a pessoa fica na etapa com tudo o que digitou, o aviso diz "Você continua nesta etapa e nada do que digitou se perdeu" e o foco vai para `Tentar novamente`. Fechar a página com alterações não salvas pede confirmação. O botão de avançar das etapas passou de `Próximo →` a `Salvar e continuar →` (revisão de UX, 4ª rodada, P0, 18/12/2026). Evento publicado não salva sozinho, para a página no ar não mudar enquanto se digita. Em Data e local, as sessões ainda vazias ficam de fora, e uma sessão incompleta ou com erro não salva: o rodapé diz qual ("Rascunho não salvo. Sessão 1, início: Informe o horário de início."). Em Ingresso, salva o ingresso aberto no formulário quando ele está válido. Sessão e ingresso novos voltam com o id, que a tela guarda, para o próximo salvamento não criar outro. Depois de `+ Adicionar sessão`, o que veio digitado é salvo em seguida. O "✓ Salvo às" do topo acompanha o rodapé. Sem JavaScript, tudo funciona pelos botões.

![Falha ao salvar: Salvar e continuar não avança e o aviso do alto oferece Tentar novamente](../imagens/aplicacao/APP-42-rascunho-falha-ao-salvar.png)

### Assistente — 2. Data e local

A sessão já salva e completa aparece numa linha só: "19/12/2026 16:30 · UNIFEMM — Auditório principal · vende até 520 lugares", com `Editar` (é um `details`: abre sem JavaScript); sessão nova, incompleta ou com erro vem aberta. Aberta, começa pelo essencial: data, horário e local, e logo abaixo "Vende até N lugares (limite de venda deste evento no local) · `Alterar limite`"; término e abertura dos portões ficam em `Mais opções` (abre se já preenchidos ou com erro). `Duplicar` copia a sessão e `Remover` só é aceito se ela não tiver vendas. Abaixo das sessões, **Locais deste evento** mostra cada local usado com a **capacidade máxima do local** (do cadastro, só leitura) e, ao lado, o campo **Limite de venda deste evento** (lugares por sessão), com nomes distintos para não confundir os dois números (revisão de UX, 4ª rodada, 18/12/2026). No novo local, o campo é "Capacidade máxima do local". Abaixo de cada limite, "Vale para as N sessões neste local: …" lista as datas afetadas pela mudança (lote 3, 18/12/2026).

![Etapa Data e local com duas sessões](../imagens/aplicacao/APP-04-data-e-local.png)

Os erros aparecem junto do campo: sessão com mesma data e horário de outra, data ou horário faltando, capacidade acima da do local.

![Etapa Data e local com erros](../imagens/aplicacao/APP-05-data-e-local-erros.png)

Um local novo pode ser cadastrado sem sair do assistente.

![Cadastro rápido de local](../imagens/aplicacao/APP-06-novo-local.png)

Endereço, fuso e capacidade máxima ficam em **Cadastros › Locais**; no evento só se escolhe o local e a capacidade do evento nele. A lista busca por nome e cidade e filtra por situação. O cadastro rápido do assistente aparece na lista com "complete o CEP".

![Cadastros › Locais](../imagens/aplicacao/APP-37-locais.png)

O formulário tem nome, CEP, endereço, cidade/UF, fuso, capacidade máxima (a do alvará), acessibilidade, estacionamento e observações para o comprador. A capacidade máxima não pode ficar abaixo da que um evento usa no local. Local em uso não é excluído, só inativado, com confirmação e a lista de eventos; inativo some das novas escolhas e os eventos continuam com ele. Reativar revalida o cadastro.

![Editar local em uso](../imagens/aplicacao/APP-38-local-em-uso.png)

`Buscar endereço` (ou sair do CEP com 8 dígitos e o endereço vazio) consulta a [BrasilAPI](https://brasilapi.com.br) e preenche endereço, bairro, cidade/UF e fuso; número e complemento ficam como estão e o cursor vai para o número. As coordenadas do CEP são guardadas para o mapa da página do evento e descartadas se o CEP mudar. Se a BrasilAPI estiver fora do ar, a busca usa o ViaCEP. O formulário tem quatro grupos: Identificação, Endereço, Capacidade e fuso horário e Informações para o público. O retorno da busca fica junto ao CEP: "Endereço preenchido. Confira os dados e informe o número." CEP inexistente mostra o erro no campo com `Preencher o endereço à mão`; com os dois serviços fora, o aviso pede o endereço e o cursor vai para ele. Nada é salvo até `Salvar local`. O resultado fica em cache por 30 dias. A avaliação dos outros serviços da BrasilAPI está na [arquitetura](../planejamento/arquitetura.md#31-serviços-públicos-de-apoio-brasilapi).

![Novo local com o endereço preenchido pelo CEP](../imagens/aplicacao/APP-39-local-pelo-cep.png)

![CEP não encontrado, com o preenchimento à mão](../imagens/aplicacao/APP-39-local-cep-nao-encontrado.png)

### Configurações › Produtora

Só o Administrador vê o menu **Configurações**. A tela guarda os dados da produtora única: razão social, nome fantasia, CNPJ numérico ou alfanumérico (o novo formato da Receita, com letras, para inscrições desde julho de 2026), com os dígitos verificadores conferidos, e-mail de contato, telefone, inscrição municipal, endereço, site e cor de destaque; cada gravação vai para a auditoria. `Buscar CNPJ` (ou sair do CNPJ com 14 dígitos e a razão social vazia) consulta a Receita Federal pela BrasilAPI (`/api/cnpj/v1`): preenche a razão social e o endereço, e o nome fantasia, o telefone e o e-mail só se estiverem vazios. O endereço da Receita vem em maiúsculas; a busca do CEP corrige a grafia. Se a situação cadastral não for ATIVA, um aviso pede para conferir com a contabilidade. O quadro de sócios da resposta não é guardado nem mostrado. CNPJ inválido não é consultado; CNPJ não encontrado mostra o erro no campo; com o serviço fora do ar, o aviso pede para preencher à mão. Nada é salvo até `Salvar`. O print usa a produtora fictícia da demonstração.

![Dados da produtora](../imagens/aplicacao/APP-40-produtora.png)

### Configurações › Conta de recebimento

Também só do Administrador. Um único banco recebe Pix e cartão, direto na conta da produtora. No primeiro `Salvar`, client ID, client secret e o certificado (`.crt` + `.key` ou `.pfx` + senha) vão uma única vez para a Cobranca-API (`POST /credenciais`); o Gestão de Shows guarda só o token `bapi_` e os dados do certificado (titular e validade), nunca o segredo nem a chave. Depois, os campos de credencial ficam em branco e só são preenchidos para trocar o certificado. Cada gravação pede a senha de novo e vai para a auditoria. Mudar banco, agência, conta, convênio, chave Pix ou ambiente volta a conta para "Não testada"; `Testar conexão` cria e cancela um Pix de R$ 0,01 e deixa "Conectada" ou "Com erro" com o motivo. Só "Conectada" libera a venda (a pendência do checklist leva a esta tela). Os meios são escolhidos à parte para kits e para ingressos (ao menos 1 em cada); cartão só com o C6; boleto fica para a Release 2. No cartão, a grade 1x a 12x e a tabela de exemplo (R$ 80,00) mostram o acréscimo das parcelas com juros; `Recalcular` atualiza sem salvar. O token da tela tem prioridade sobre `COBRANCA_API_TOKEN` e `COBRANCA_CHAVE_PIX` do ambiente.

No banco, o token `bapi_` fica cifrado (Fernet, prefixo `fernet:`); o código lê e grava o texto claro. A chave vem de `DJANGO_CHAVES_CIFRA` (separadas por vírgula: a primeira cifra, todas decifram). Para trocar a chave, ponha a nova na frente (`nova,antiga`), rode `python manage.py recifrar_segredos` e depois deixe só a nova. Sem a variável, a chave é derivada do `DJANGO_SECRET_KEY` e a checagem de produção avisa (`comum.W001`), porque trocar o `SECRET_KEY` deixaria o token ilegível. Um token gravado antes da cifra é cifrado pela migração.

![Conta de recebimento conectada](../imagens/aplicacao/APP-41-conta-de-recebimento.png)

### Configurações › Usuários

Só o Administrador ([HU-004](../planejamento/historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), [HU-005](../planejamento/historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)) cadastra usuários. O cadastro vale ao salvar: não há convite nem aceite.

**Perfis somados (regra de 22/12/2026).** Uma pessoa pode ter vários perfis, e eles somam. Administrador, Produtor e Financeiro valem para o sistema todo; Portaria e Bilheteria valem só nos espetáculos autorizados, com permissão própria por espetáculo. Exemplo: Financeiro em tudo e Portaria em 2 espetáculos. Não há troca manual de perfil: o menu mostra o que os perfis somados permitem. Esta regra substitui a de um perfil por pessoa.

A lista mostra Usuário (nome e e-mail), Perfis (`Financeiro · Portaria`), Espetáculos autorizados (`Sistema`, `2 espetáculos`, `Sistema · 1 espetáculo na Portaria`), Situação e o menu ⋮.
- O menu ⋮ tem `Editar usuário`, `Gerenciar acessos`, `Liberar espetáculo` (janela compacta, só para quem tem Portaria ou Bilheteria), `Redefinir senha`, `Desativar usuário` (ou `Reativar usuário`) e `Consultar histórico`.
- A lista tem busca por nome ou e-mail e filtros de perfil e situação.
- Ninguém é excluído: inativar corta o acesso e mantém o histórico.

![Usuários](../imagens/aplicacao/APP-73-equipe.png)

`Novo usuário` tem três blocos.
- **Dados pessoais:** nome completo, e-mail, telefone (opcional, com máscara; contato interno que só o Administrador vê, fora das telas públicas e dos e-mails) e Situação (switch Ativo/Inativo).
- **Acesso ao sistema:** combobox múltiplo de perfis, com etiquetas removíveis. Pelo menos um perfil.
- **Permissões por espetáculo:** aparece sozinho quando há Portaria ou Bilheteria. Pesquise o espetáculo, `＋ Adicionar`, e marque as colunas Portaria e Bilheteria (só as dos perfis escolhidos); a lixeira tira a linha. Cada perfil operacional precisa de pelo menos um espetáculo marcado na sua coluna. Sem JavaScript, Adicionar e a lixeira funcionam pelo servidor.
- O servidor valida tudo de novo: marcas de perfis que a pessoa não tem são descartadas, e o vínculo usuário + espetáculo + perfil não se repete.
- Conta, perfis e permissões são gravados numa transação, sem depender do e-mail. Quem é novo e está ativo recebe o link para criar a senha (7 dias). E-mail de alguém da equipe leva à ficha; e-mail de um comprador pede `Associar acessos à conta`.

![Novo usuário](../imagens/aplicacao/APP-74-novo-usuario.png)

`Editar usuário` muda telefone, situação, perfis e permissões (vale no próximo clique). Nome e e-mail ficam fixos.
- Somar um perfil não mexe nas permissões que já existem. Tirar Portaria ou Bilheteria revoga as permissões daquele perfil, e a tela avisa quantas.
- Reativar quem tem perfil operacional sem espetáculo válido é recusado. O último Administrador ativo não pode ser inativado nem perder o perfil Administrador (pode somar outros).
- A ficha tem o Histórico (concessões e revogações, com quem e quando) e `Redefinir senha` (ou `Enviar link de primeiro acesso` para quem nunca entrou).
- A permissão da Portaria acompanha a equipe da portaria do evento ([HU-176](../planejamento/historias/EP08-check-in-e-portaria/HU-176-equipe-de-portaria-por-evento.md)), nos dois sentidos.
- A migração `contas 0004` copia o perfil antigo para a lista de perfis e os espetáculos antigos para as permissões por espetáculo, sem perder acesso. `manage.py revisar_equipe` lista o que a regra muda, e `--aplicar` corrige com auditoria: permissões sem o perfil correspondente saem, a Portaria recebe os vínculos da equipe da portaria, convites pendentes são encerrados.
- Cadastrar, alterar, conceder, revogar, inativar, reativar, liberar espetáculo e enviar link vão para a auditoria (o telefone não). O último acesso é gravado a cada login.

![Ficha do usuário](../imagens/aplicacao/APP-75-membro-equipe.png)

`Liberar espetáculo` abre uma janela compacta na lista (`/painel/configuracoes/equipe/<pk>/liberar/`; sem JavaScript, é uma página): escolha o espetáculo e marque a função neste espetáculo; quem tem Portaria e Bilheteria pode receber as duas de uma vez, e após um erro a escolha continua marcada. As permissões que já existem continuam. `Desativar usuário` abre uma confirmação com o nome e o acesso de hoje (`/painel/configuracoes/equipe/<pk>/desativar/`).

![Liberar espetáculo](../imagens/aplicacao/APP-76-liberar-espetaculo.png)

<img src="../imagens/aplicacao/APP-77-celular-equipe.png" alt="Equipe no celular" width="220">

Na venda dos kits o evento pode estar só idealizado: sem sessão, a etapa oferece `Definir depois`, que segue para Ingresso sem cadastrar data e local. A página pode ser publicada e vender kits; a venda de ingressos só abre depois de informar data, local e capacidade. Com kits vendidos, a etapa mostra "Usos de cupons disponíveis" (soma dos usos que restam nos cupons de kit; os sem limite aparecem à parte) e, com sessões, a capacidade total delas, como referência para escolher o local. Quando a 1ª sessão é cadastrada com o evento publicado, cada titular de kit recebe uma vez o e-mail "Data e local definidos". Na 1ª abertura da venda de ingressos, cada titular com usos restantes recebe "Venda de ingressos aberta", com os códigos, os usos e o link da página com o cupom (`/e/<slug>/?cupom=…`), que fica preenchido no carrinho.

![Etapa Data e local com Definir depois](../imagens/aplicacao/APP-34-definir-depois.png)

### Assistente — 3. Ingresso

Sem ingresso cadastrado, a etapa começa com duas saídas: **Configurar ingressos** ou **Configurar depois**. Configurar depois vai para a revisão; a página pode ser publicada e a venda de ingressos fica fechada até haver um ingresso.

![Etapa Ingresso: configurar agora ou depois](../imagens/aplicacao/APP-32-ingresso-agora-ou-depois.png)

Cada modelo diz o que carrega antes da escolha: Gratuito (R$ 0,00, sem meia), Inteira + Meia (meia de 50%, todos os tipos, sem limite), Só inteira (sem meia) e Em branco (sem meia). O modelo só preenche o formulário, que mostra o essencial (nome, preço, meia ligada ou não, quantidade por sessão); o resto fica em **Mais opções**, que abre sozinho quando há erro lá dentro. Com o formulário aberto, o botão principal vira `Salvar ingresso e continuar`, e `Salvar e sair` também salva o ingresso: o que foi digitado não se perde. Com ingresso salvo, ele vem primeiro, com `Editar` à vista e `Duplicar` e `Excluir` em `Mais ações`; os modelos ficam recolhidos em "Adicionar outro ingresso a partir de um modelo". O resumo por sessão separa **Capacidade da sessão**, **Limite de venda** e **Limite de meia-entrada**, com a explicação de cada coluna logo abaixo (lote 3, 18/12/2026).

![Etapa Ingresso com um ingresso salvo](../imagens/aplicacao/APP-07-ingresso.png)

Em Mais opções: descrição, meia por percentual ou valor fixo, tipos de meia aceitos, máximo de meias por sessão (a meia de idoso fica fora do máximo), limite por pedido, período de vendas e visibilidade. A quantidade por sessão fica limitada à capacidade. Ingressos salvos podem ser editados, duplicados, excluídos (se não tiverem vendas) e reordenados.

![Etapa Ingresso com o modelo Inteira + Meia](../imagens/aplicacao/APP-08-ingresso-modelo.png)

Erros de preço e de quantidade acima da capacidade. O alerta de 40% de meias da lei é só aviso: não impede salvar.

![Etapa Ingresso com erros](../imagens/aplicacao/APP-09-ingresso-erros.png)

### Assistente — 4. Revisar e publicar

À esquerda, o resumo (capa, sessões, local, preços com o cupom de lançamento só no tipo em que ele vale) e os atalhos de edição. À direita, **O que falta**, por ação: **Para publicar a página** desativa `Publicar evento`: sem sessão (data e local a definir), só o nome; com sessões, nome e categoria, ao menos 1 imagem e sessões válidas. Evento já no ar continua no ar. **Para abrir a venda de kits** (opcional: kit e conta de recebimento) e **Para abrir a venda de ingressos** (data, local e capacidade; ao menos 1 imagem; ingresso; conta de recebimento só se houver ingresso pago; nenhum kit com desconto a definir) não bloqueiam a publicação. Sem data e local, a venda de ingressos não pode ser agendada. Abaixo, publicar agora ou agendar, visibilidade e as duas vendas, cada uma fechada, aberta ou por data, com o motivo quando não pode abrir. As datas vêm sugeridas a partir da 1ª sessão: kits 90 dias antes por 30 dias, ingressos 39 dias antes. Em rascunho, cada venda mostra "Agora: fechada · Ao publicar:" com o selo que segue a escolha na tela; as datas só aparecem com "Agendar abertura" (antes "Por data") e a data da publicação só com "Agendar" (sem JavaScript, tudo aparece). O botão diz o efeito: "Publicar e abrir venda de ingressos", "Publicar e agendar venda de ingressos" (ou "…as vendas", "…de kits") ou "Agendar publicação", e o resumo "Ao publicar" fica logo acima dele, também no celular (revisão de UX, 4ª rodada). O botão diz o que faz: `Publicar evento`, `Publicar e abrir venda de ingressos`, `… de kits`, `Publicar e abrir as vendas` ou `Agendar publicação`.

![Etapa Revisar e publicar](../imagens/aplicacao/APP-12-revisar.png)

Junto ao botão, o **efeito da ação** responde "se eu publicar agora, alguém já pode comprar?": onde a página fica visível (vitrine ou só por link, agora ou na data agendada), o que acontece com cada venda (fechada, abre junto com a página, abre em tal data, ou fechada até resolver o motivo) e a frase final ("Ninguém poderá comprar ainda" ou "O público já poderá comprar ingressos"). O quadro é atualizado pelo HTMX ao mudar publicação, visibilidade ou vendas, sem salvar.

![Efeito da publicação junto ao botão](../imagens/aplicacao/APP-33-efeito-da-publicacao.png)

Publicação `Agendar`, com data e hora (HU-147), e visibilidade `Só por link`, fora da vitrine e da busca (HU-148); o efeito acompanha a escolha antes de salvar.

![Publicação agendada e Só por link](../imagens/aplicacao/APP-63-agendar-e-so-por-link.png)

Evento só idealizado: para publicar basta o nome; data, local, imagem e ingresso ficam em **Para abrir a venda de ingressos**.

![Revisão de evento sem data e local](../imagens/aplicacao/APP-35-revisar-sem-data-e-local.png)

`Corrigir em …` abre a etapa com o campo marcado e a faixa "Corrigindo a partir da revisão"; `Salvar e voltar à revisão` volta direto ao ⓸.

![Básico aberto pelo checklist, com o erro da imagem](../imagens/aplicacao/APP-16-corrigir-pela-revisao.png)

### Cupom de lançamento

Código (com `Gerar código`), desconto em % ou R$ por ingresso e **Vale para**. Limite de usos e validade ficam em "Mais opções". O resumo mostra o efeito em cada preço antes de salvar; salvar ou fechar volta à revisão.

![Novo cupom com o efeito nos preços](../imagens/aplicacao/APP-13-cupom.png)

### Pré-visualização

`Pré-visualizar` fica no topo de todas as etapas. A prévia tem a faixa "Pré-visualização — não publicado", o link para a equipe, carrossel, sessões com lugares, estado das vendas e preços com o cupom; não permite compra. No modo Celular, a página aparece numa moldura de 390 px.

![Prévia no computador](../imagens/aplicacao/APP-14-previa.png)

<img src="../imagens/aplicacao/APP-15-previa-celular.png" alt="Prévia no modo celular" width="300">

### Evento publicado

Depois de publicar: link do evento, compartilhar no WhatsApp e próximos passos. Se a publicação foi agendada, a tela mostra a data e `Cancelar agendamento`; o worker publica na hora, se o checklist ainda deixar.

![Seu evento está no ar](../imagens/aplicacao/APP-17-publicado.png)

A página pública (`/e/<slug>/`) abre o evento publicado, público ou só por link. Com as vendas fechadas, mostra os preços e o botão `Comprar` desativado; com as vendas abertas, a escolha de sessão e quantidades (veja [Compra](#compra)).

![Página pública do evento](../imagens/aplicacao/APP-18-pagina-do-evento.png)

Quando a venda de ingressos tem data de fim antes do início da sessão (janela por data com fim, ou o período próprio do ingresso; com vários ingressos, o fim mais tarde), cada sessão mostra "Vendas até 12/03/2027 18:00". Sem fim marcado, a venda vai até a sessão começar e nada aparece.

Sem sessão, a página mostra "Data e local a definir" e "A data e o local serão anunciados depois da venda dos kits."; a vitrine lista esses eventos depois dos que já têm data.

![Página de evento com data e local a definir](../imagens/aplicacao/APP-36-pagina-data-e-local-a-definir.png)

### Painel do evento

O painel da produtora tem o cabeçalho próprio, **Painel da produtora**, sem os atalhos do comprador (Meus ingressos e Carrinho), com `Ver o site` e o menu da conta (nome de quem entrou: `Minhas funções`, `Trocar área`, `Sair`). O menu lateral tem grupos recolhíveis, Eventos, Operação, Financeiro, Cadastros, Produtora e equipe (começa por Usuários) e Vendas e recebimento, mais o acesso direto a Clientes e pedidos; `Recolher menu`, no alto, deixa só os ícones (revisões de UX de 17/12, 28/12 e 29/12/2026).

Em Meus eventos, o evento publicado (ou encerrado) abre o painel; o rascunho continua no assistente. O topo do evento fica fixo ao rolar: nome e status, `Ver página`, `Configurar evento` em destaque (editar, checklist e datas, política, e-mails e status) e `Mais ações` (Divulgar e reutilizar e Alterar programação, com Cancelar evento à parte), o seletor de sessão (Todas as sessões ou uma, com vendidos/capacidade) e as abas **Visão geral**, **Sessões e ingressos**, **Kits e cupons**, **Participantes**, **Equipe e entradas**, **Borderô** e **Incentivo**; no celular, as abas viram o botão `Seções do evento: <atual>`. A Visão geral abre com uma faixa de leitura rápida: vendidos, disponíveis, aguardando pagamento e valor pago; logo abaixo, a situação da página e das duas vendas, com o atalho `Abrir ou fechar vendas`. Vendido é o ingresso ativo de pedido pago; o valor pago soma ingressos e kits pagos menos os reembolsos concluídos (com uma sessão escolhida, só os ingressos dela). Aguardando pagamento conta os pedidos com Pix e reserva ativa; a ocupação mostra também os lugares em reserva. A página recarrega a cada minuto enquanto está visível e ninguém está digitando.

![Painel do evento](../imagens/aplicacao/APP-43-painel-do-evento.png)

A aba **Sessões e ingressos** reúne as vendas, as sessões e os ingressos. Os cartões mostram a página e as duas vendas, cada uma com `Abrir` ou `Fechar` na hora. O clique pede confirmação com o efeito ("Ninguém consegue comprar ingressos até você abrir de novo; ... as compras já pagas não mudam."); abrir confere os requisitos (ex.: "nenhum kit cadastrado") e toda mudança vai para a auditoria. Abaixo, a ocupação por sessão com `Editar sessões` e as vendas por ingresso, com os números alinhados à direita, com `Editar ingressos`.

![Sessões e ingressos](../imagens/aplicacao/APP-66-sessoes-e-ingressos.png)

![Confirmação de fechar a venda de ingressos](../imagens/aplicacao/APP-67-confirmar-fechar-venda.png)

A aba **Participantes** lista um participante por ingresso comprado na sessão escolhida no topo: nome, e-mail, CPF do comprador mascarado, sessão, tipo de entrada com o cupom usado, origem (Kit ou Cortesia pelo cupom do ingresso; senão Venda), pedido e situação. Presente = já entrou na portaria; Cancelado = item ou pedido cancelado ou reembolsado; reservas expiradas não aparecem. A busca aceita nome, e-mail, CPF (parte dos dígitos) ou nº do pedido, e os filtros são situação, origem e tipo de entrada, 50 por página. `Reenviar` manda de novo o e-mail com o PDF para o participante (um novo envio a cada clique) e registra na auditoria. `Exportar CSV` (separado por ponto e vírgula, abre no Excel) leva os filtros da tela e registra quem exportou, quantas linhas e os filtros. O Financeiro vê a lista e exporta, mas não reenvia.

![Participantes do evento](../imagens/aplicacao/APP-44-participantes.png)

A aba **Cortesias** emite cortesias via cupom: com o nome e o e-mail do convidado, `Emitir e enviar` cria um cupom gratuito na Inteira, de uso único, válido em qualquer sessão, e manda o e-mail com o código e o link da página com o cupom preenchido. O cupom é nominal: só a conta de comprador com aquele e-mail consegue usá-lo, e a compra sai por R$ 0,00. A cortesia não reserva lugar. A lista traz todas as cortesias do evento, com a situação (Enviado, Não enviado quando o e-mail falhou, Usado com o nº do pedido, Pausado, Cancelado, Expirado). `Reenviar`, `Pausar`, `Retomar` e `Cancelar` só valem enquanto o cupom não foi usado; cancelar pede confirmação. Tudo vai para a auditoria. O Financeiro vê a lista, mas não emite nem altera.

![Cortesias do evento](../imagens/aplicacao/APP-45-cortesias.png)

A aba **Kits e cupons** tem Kits, Cortesias e `Novo cupom de desconto`. Kits lista os kits do evento com os totais (kits vendidos e quantos sem cobrança, valor pago, usos de cupom e descontos pendentes) e os filtros Todas, À venda, Venda fechada e Desconto pendente. Cada kit mostra, em linha, Situação (com o motivo: pausado, venda de kits do evento fechada, período do kit, esgotado), Preço, Vendidos ("1 de 30", sem cobrança e valor pago) e Pendência. Com desconto a definir, o aviso "Cupom N com desconto a definir" traz `Resolver pendência` ao lado. A composição fica em "Cupons do kit" (recolhida) e Pausar, Retomar, Duplicar e Emitir sem cobrança ficam em `Mais ações`. Administrador e Produtor editam, pausam, retomam, duplicam (a cópia nasce pausada) e emitem sem cobrança; o Financeiro só consulta.

`+ Novo kit` abre o cadastro (K02) em três etapas, 1. Dados do kit → 2. Cupons → 3. Validade, com um só Resumo do kit ao lado e uma ação principal (`Revisar kit`); na revisão o resumo lateral some e a própria revisão mostra cupons e códigos. Etapas: dados, cupons (1 linha por cupom: usos ou ilimitado; %, R$ por ingresso ou a definir) (sem modelos prontos: o produtor monta todos), período de venda do kit e período de uso dos cupons. O resumo ao lado e a prévia de cada cupom ("Inteira R$ 50,00 → paga R$ 25,00 por uso") mudam enquanto a pessoa digita: o formulário pede ao servidor só essa parte (htmx, 0,4 s depois da última tecla), sem gravar nada (29/12/2026). `Revisar kit` mostra a revisão antes de `Salvar kit`, e a mensagem ao salvar diz o período de venda escolhido. A venda do kit (início e fim) não passa da última sessão do evento (decisão do usuário, 29/12/2026); kit já vendido não é barrado, porque só o nome muda. Desconto a definir só é aceito com a venda de ingressos fechada, e a venda de ingressos não abre enquanto houver pendência. Com vendas, só o nome muda; a tela do kit mostra as vendas com os cupons e usos.

`Resolver pendência` (K03) oferece 10, 15, 20 e 25% ou outro valor, mostra a prévia na Inteira e pede confirmação; os cupons do item passam a valer e os titulares recebem um e-mail. `Emitir sem cobrança` pede o e-mail de uma conta de comprador, confirma e cria o pedido de kit por R$ 0,00, que conta como vendido. Os cupons (1 por item, com o prefixo do kit, só na Inteira) são gerados na emissão e no pagamento confirmado de um pedido de kit, e o titular recebe o e-mail com os códigos.

![Kits do evento](../imagens/aplicacao/APP-54-kits-do-evento.png)

![Novo kit em três etapas](../imagens/aplicacao/APP-53-kit-formulario.png)

![Revisão do novo kit](../imagens/aplicacao/APP-53-kit-novo.png)

<p>
<img src="../imagens/aplicacao/APP-55-kit-definir-desconto.png" alt="Definir desconto" width="420">
<img src="../imagens/aplicacao/APP-56-kit-emitir.png" alt="Emitir kit sem cobrança" width="420">
</p>

Na página do evento, a seção **Kits e pacotes** mostra os kits ativos e não pausados: preço total, os cupons com os usos ("2 cupons: 100% para 5 ingressos + desconto a definir para 10 ingressos"), a economia em relação à Inteira avulsa (só com ingresso cadastrado), a janela de uso dos cupons, o aviso "O kit não reserva lugar" e quantos restam; esgotado, fora do período ou com a venda de kits fechada aparece em texto, sem o botão. `Comprar kit` leva ao login (e volta ao mesmo kit) e abre a tela de compra: quantidade (até 10 e até o estoque), total, regras do kit para aceitar (com "Data e local ainda não definidos" quando o evento não tem sessão) e os dados da conta do titular. Ao continuar, os kits saem do estoque na hora e o pedido de kit fica separado pelo tempo de reserva e, gerado o Pix, pelo prazo para pagar; vencido ou cancelado, o kit volta ao estoque. Pago, cada kit gera os seus cupons e o e-mail, e a tela oferece `Ver meus cupons`. **Meus kits** lista os kits pagos ou emitidos, com os cupons, os usos e a situação; com a venda de ingressos aberta, `Usar cupom` abre a página do evento com o código preenchido. Pedidos de kit aguardando pagamento aparecem no topo, com o link para o Pix.

![Kits na página do evento](../imagens/aplicacao/APP-57-kits-na-pagina.png)

<p>
<img src="../imagens/aplicacao/APP-58-comprar-kit.png" alt="Comprar kit: quantidade e aceite das regras" width="420">
<img src="../imagens/aplicacao/APP-59-kit-pix.png" alt="Pix do kit" width="420">
</p>
<p>
<img src="../imagens/aplicacao/APP-60-kit-pago.png" alt="Kit pago: Ver meus cupons" width="420">
<img src="../imagens/aplicacao/APP-61-meus-kits.png" alt="Meus kits" width="420">
</p>

**Regerar cupom de kit vazado** ([HU-183](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)). Na aba Kits, `Buscar cupom de kit` encontra o cupom pelo código e mostra:
- o kit e o pedido;
- o titular, com o e-mail mascarado;
- o desconto e os usos ("2 de 5 usados · restam 3");
- a situação e a lista de usos (data, quem usou, sessão, pedido, situação).

`Regerar` (Administrador e Produtor, só em cupom com usos restantes) mostra o efeito e pede o motivo:
- o código antigo fica **Finalizado** e não aceita novos usos;
- os usos já feitos e os ingressos emitidos continuam valendo;
- um código novo, com os usos restantes, vai para a conta do titular, que recebe o e-mail "Cupom de kit substituído" (editável em Modelos de e-mail);
- se um uso reservado no código antigo voltar (Pix expirado ou cancelamento), ele passa para o código novo.

O código antigo mostra "Finalizado · substituído por <novo> em dd/mm/aaaa hh:mm por <usuário>". Em **Meus kits**, o titular vê o antigo como Finalizado e o novo como Disponível. Os totais do kit não mudam, e a troca fica na auditoria com o motivo e os dois códigos.

![Buscar cupom de kit](../imagens/aplicacao/APP-109-buscar-cupom-de-kit.png)

![Regerar cupom: efeito e motivo](../imagens/aplicacao/APP-110-regerar-cupom.png)

<p>
<img src="../imagens/aplicacao/APP-111-cupom-regerado.png" alt="Cupom regerado: antigo Finalizado e novo com os usos restantes" width="420">
<img src="../imagens/aplicacao/APP-112-meus-kits-regerado.png" alt="Meus kits depois da regeração" width="420">
</p>

**Compra para várias pessoas** ([HU-059](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md)). Na etapa Participantes:
- nome com menos de 2 letras é recusado;
- o mesmo e-mail em ingressos com nomes diferentes só avisa ("Os ingressos 2 e 3 vão para o mesmo e-mail.");
- o mesmo nome e e-mail em dois ingressos pede `Sim, é a mesma pessoa; pode seguir`.

Na tela do pedido (o link `Pedido #N` em Meus ingressos), cada pessoa mostra o e-mail mascarado, o envio (Enviado em, Tentando enviar ou Não foi possível enviar) e "Abriu em dd/mm/aaaa hh:mm" ou "Ainda não abriu". Só a primeira abertura pela participante conta; a do comprador não. `Reenviar ingresso` manda de novo para o e-mail da pessoa, até 3 vezes por hora. Ingresso usado aparece como "Usado na entrada". A busca da portaria ignora acentos e mostra o e-mail mascarado.

**Ingressos em meu nome** ([HU-067](../planejamento/historias/EP07-area-do-participante/HU-067-ingressos-em-meu-nome.md)). Com o e-mail confirmado, Meus ingressos mostra também os ingressos em seu nome que outra pessoa comprou, com o selo "Comprado por" e o primeiro nome. Sem confirmar, aparece o aviso com o botão para reenviar a confirmação. O ingresso aberto pela participante não mostra o pedido e diz quem comprou. O e-mail do ingresso convida a criar a conta (com o e-mail já preenchido) ou a entrar.

<p>
<img src="../imagens/aplicacao/APP-113-ingressos-em-meu-nome.png" alt="Meus ingressos da participante com o selo Comprado por" width="420">
<img src="../imagens/aplicacao/APP-114-ingresso-da-participante.png" alt="Ingresso aberto pela participante" width="420">
</p>

![Pedido por pessoa: e-mail, envio, abertura e reenviar](../imagens/aplicacao/APP-115-pedido-por-pessoa.png)

![Mesmo nome e e-mail em dois ingressos pede confirmação](../imagens/aplicacao/APP-116-mesma-pessoa-duas-vezes.png)

**Corrigir dados do participante** ([HU-061](../planejamento/historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md)). Na tela do pedido, `Corrigir dados` corrige o nome e o e-mail de um participante, para erro de digitação da mesma pessoa:
- só em ingresso disponível, até o limite e o prazo de Configurações › Regras de venda (padrão: 1 correção por ingresso, até 24 horas antes da sessão; 0 desliga);
- o ingresso, o código e o QR Code não mudam; o ingresso corrigido vai por e-mail;
- com e-mail novo, o link enviado antes deixa de abrir e o ingresso passa para a conta do e-mail novo;
- o histórico fica no pedido: "Corrigido em dd/mm/aaaa hh:mm: nome antes → depois", com os e-mails mascarados.

<p>
<img src="../imagens/aplicacao/APP-117-corrigir-participante.png" alt="Corrigir dados do participante" width="420">
<img src="../imagens/aplicacao/APP-118-participante-corrigido.png" alt="Pedido com a correção no histórico" width="420">
</p>

**Agenda e Carteira** ([HU-045](../planejamento/historias/EP05-vitrine-e-descoberta/HU-045-adicionar-ao-calendario.md), [HU-064](../planejamento/historias/EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md)).
- **Agenda:** o e-mail do ingresso leva o `agenda.ics` anexo e os links do Google Agenda e do Outlook. A tela do ingresso, Meus ingressos e a página do evento mostram `Google Agenda`, `Outlook` e `Arquivo .ics` por sessão. O convite tem o evento, o início e o fim (sem término, 2 horas), o local com endereço e alarmes 1 dia e 2 horas antes; sem QR Code, CPF ou valor. O aviso de adiamento leva o .ics com a nova data, e o de cancelamento, o .ics que apaga o compromisso.
- **Carteira:** em Configurações › Carteira digital, a Administradora informa as credenciais do Google (Issuer ID e JSON da conta de serviço) e da Apple (Pass Type ID, Team ID, certificado, chave e WWDR). As chaves ficam cifradas e não voltam para a tela. Com elas, o e-mail, o ingresso e Meus ingressos mostram `Adicionar à Carteira do Google` e `Adicionar à Apple Wallet`, com o mesmo QR do ingresso. Sem credenciais, nada muda.
- **Ainda não:** o passe já salvo não é atualizado no adiamento nem no cancelamento; a portaria recusa o QR de ingresso cancelado.

![Configurações: Carteira digital](../imagens/aplicacao/APP-119-carteira-digital.png)

<img src="../imagens/aplicacao/APP-120-ingresso-agenda-e-carteira.png" alt="Ingresso com a Carteira do Google e a agenda" width="420">

**Pix Automático do kit** ([HU-184](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-184-pix-automatico-do-kit.md)). Na Conta de recebimento, `Pix Automático` na venda de kits, com 2 a 6 parcelas no máximo (só no C6).
- **Compra:** o pagamento do kit mostra `Pix Automático em até Nx` com as parcelas que cabem antes da 1ª sessão (a última vence pelo menos 7 dias antes) e o texto "1ª parcela agora de R$ X + N−1 parcelas mensais de R$ Y". O QR paga a 1ª parcela e pede, no app do banco, a autorização das próximas. Sem CPF no cadastro, o meio não aparece e a tela diz o motivo.
- **Depois:** paga a 1ª parcela, o pedido é confirmado e os cupons saem. Um beat de hora em hora agenda cada parcela no banco 3 dias antes do vencimento e confere as que passaram do prazo sem aviso. Parcela não paga depois das tentativas do banco (ou autorização cancelada pelo comprador) deixa os cupons **Suspensos**, manda o e-mail "Parcela do Pix Automático em atraso" e mostra `Pagar parcela com Pix` em Meus kits; paga a parcela, os cupons voltam a valer.
- **Cancelamento:** o reembolso do kit devolve no máximo o que foi pago e cancela a recorrência no banco.
- **Limite conhecido:** na homologação do C6 a Jornada 3 respondeu 2xx, mas o QR composto não foi comprovado (`tipoJornada: AGUARDANDO_DEFINICAO`). Sem o QR composto, o comprador vê "Não foi possível gerar o Pix Automático" e usa o Pix à vista.

<img src="../imagens/aplicacao/APP-121-kit-pix-automatico.png" alt="Pagamento do kit com Pix Automático em 3x" width="640">
<img src="../imagens/aplicacao/APP-122-kit-pix-automatico-qr.png" alt="QR da 1ª parcela, que autoriza as próximas" width="640">
<img src="../imagens/aplicacao/APP-124-meus-kits-parcela-em-atraso.png" alt="Meus kits: parcela em atraso e cupom suspenso" width="640">
<img src="../imagens/aplicacao/APP-125-pagar-parcela-com-pix.png" alt="Pagar parcela com Pix" width="420">

A aba **Equipe e entradas** (antes Portaria; só Administrador e Produtor) começa com `Operar portaria`, que abre o check-in neste aparelho, e monta a equipe da portaria do evento: escolhe uma pessoa com o perfil Portaria e, se quiser, o portão. O acesso vale até 24 h depois do término da última sessão (ou do início, quando não há término) e acompanha mudanças nas sessões. Cada acesso aparece como Ativo, Expirado ou Revogado; `Revogar` vale na próxima leitura do operador e pode ser desfeito adicionando a pessoa de novo. Adicionar e revogar vão para a auditoria. Abaixo, a entrada por sessão (válidos, presentes, ainda não entraram e recusas à parte) e as últimas ocorrências da portaria. No fim da aba, o QR e o link da tela de check-in.

![Portaria do evento](../imagens/aplicacao/APP-46-portaria.png)

**Desfazer entrada** ([HU-077](../planejamento/historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md)). Na aba Equipe e entradas, Administrador e Produtor desfazem um check-in feito por engano: pelo link `Desfazer entrada` na ocorrência "Já utilizado" ou pela busca (código, nome ou nº do pedido). A tela mostra a entrada original (participante, ingresso, sessão, hora, operador e origem) e exige o motivo. A entrada sai da presença e o ingresso volta a valer; a próxima leitura confere sessão, situação e cancelamento de novo. O registro fica em "Entradas desfeitas" e na auditoria.

<img src="../imagens/aplicacao/APP-126-desfazer-entrada.png" alt="Desfazer entrada com motivo" width="640">

**Relatório de check-in** ([HU-103](../planejamento/historias/EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md)). `Relatório de check-in`, na aba Equipe e entradas, mostra por sessão válidos, presentes, ausentes, comparecimento (%), horário de pico, entradas a cada 15 minutos, QR × busca manual e as recusas por motivo, à parte da presença. O modo de teste não entra. `Baixar CSV` (separado por ponto e vírgula) vai para a auditoria.

<img src="../imagens/aplicacao/APP-127-relatorio-de-checkin.png" alt="Relatório de check-in por sessão" width="640">

**Duplicar evento** ([HU-014](../planejamento/historias/EP02-gestao-de-eventos/HU-014-duplicar-evento.md)). `Mais ações › Duplicar evento` pede o nome da nova edição e lista o que vai junto. A nova edição nasce em rascunho com descrição, classificação, visibilidade, locais e capacidade, imagens, ingressos (com meia e limites), e-mails automáticos e a política própria. Sessões e datas ficam em branco e o assistente abre em Data e local; vendas, participantes, cupons, cortesias, kits e portaria não vão. Ingresso oculto ganha código novo. Vai para a auditoria.

<img src="../imagens/aplicacao/APP-129-duplicar-evento.png" alt="Duplicar evento com o que vai junto" width="640">

**Modelos de evento** ([HU-013](../planejamento/historias/EP02-gestao-de-eventos/HU-013-modelos-de-evento.md)). `Mais ações › Salvar como modelo` guarda as mesmas configurações da duplicação naquele momento (imagens copiadas). Em `Meus eventos › Criar a partir de modelo`, cada modelo mostra o que traz; `Criar evento` pede o nome e abre o assistente no rascunho novo. Mudar o evento de origem não muda o modelo; excluir o modelo não muda os eventos criados com ele.

<img src="../imagens/aplicacao/APP-130-modelos-de-evento.png" alt="Modelos de evento" width="640">

**Ingresso oculto com código** ([HU-034](../planejamento/historias/EP04-ingressos/HU-034-ingresso-oculto-com-codigo.md)). Na etapa 3, `Oculto (só com código ou link)` com o `Código de acesso` (único no evento; em branco, o sistema gera 8 caracteres). A lista de ingressos mostra o código e o link `?acesso=CÓDIGO`. Na página, `Tenho um código de acesso` libera o ingresso naquela visita, com o selo Exclusivo. Sem o código o ingresso não aparece e a compra é recusada; o que já está no carrinho continua valendo. Nos dados de demonstração, o Festival tem a "Pré-venda famílias de alunos" com o código `ALUNOS2026`.

<img src="../imagens/aplicacao/APP-132-ingresso-com-codigo-de-acesso.png" alt="Ingresso exclusivo liberado pelo código" width="420">

### Cupons

`Painel › Cupons` (Administrador e Produtor) lista os cupons promocionais e as cortesias dos eventos que a pessoa vê; os cupons de kit ficam no kit. A busca aceita o código, e os filtros são evento, situação (Ativo, Agendado, Pausado, Esgotado, Expirado, Usado, Cancelado) e origem. Cada linha mostra o código (com a faixa em andamento, como "Faixa de 100%: 0 de 2 usos feitos"), a origem, os eventos, o desconto com Vale para, usos/limite e a situação; `Editar` e `Mais ações` (Pausar, Retomar, Duplicar). Cortesias abrem na aba do evento.

**Desempenho dos cupons** ([HU-137](../planejamento/historias/EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md)). `Cupons › Desempenho` mostra, por cupom ou por lote, usos pagos, pedidos, ingressos vendidos, receita gerada e desconto concedido (com o % sobre o bruto). Pedidos aguardando pagamento aparecem à parte; reembolsos e pedidos expirados não entram. Filtros por evento e tipo, ordem por receita, desconto ou ingressos, e `Baixar CSV`. Os números são calculados a cada abertura; cupons de kit ficam de fora.

<img src="../imagens/aplicacao/APP-131-desempenho-dos-cupons.png" alt="Desempenho dos cupons" width="640">

![Lista de cupons](../imagens/aplicacao/APP-68-cupons.png)

`Novo cupom` (também no topo do evento, já com ele marcado) pede os eventos, o código (`Gerar código` sugere a partir do 1º evento), o desconto e Vale para. São quatro tipos: % por ingresso, R$ por ingresso, R$ por pedido e Ingresso gratuito. Em `Mais opções`: válido de/até (dd/mm/aaaa hh:mm), limite total, usos por CPF, mínimo e máximo de ingressos no pedido, tipos de ingresso e até 3 faixas por uso ("100% nos 2 primeiros usos · depois 20%"). O resumo em texto acompanha cada envio. As faixas travam depois do 1º uso e não combinam com R$ por pedido; mudar o desconto de um cupom já usado pede confirmação e vale só para os próximos pedidos.

![Novo cupom](../imagens/aplicacao/APP-69-cupom-novo.png)

Salvo, o quadro **Divulgar** mostra `Copiar código` e, com o evento publicado, `Copiar link` (`/e/<slug>/?cupom=CÓDIGO`), além de Pausar e Duplicar. A cópia nasce pausada, com novo código e as mesmas regras. Criar, editar, pausar, retomar e duplicar vão para a auditoria.

![Cupom salvo](../imagens/aplicacao/APP-70-cupom-salvo.png)

`Gerar em massa` cria um **lote de códigos únicos** para sorteios, ações e listas de clientes: eventos, prefixo, quantidade (até 10.000), desconto, Aplicar a e, em `Mais opções`, validade, mínimo e máximo de ingressos e tipos de ingresso. Cada código (`PREFIXO-K7P2QX`, sem 0/O e 1/I) vale 1 uso: 1 ingresso ou, com R$ por pedido, 1 pedido. O prefixo não se repete entre lotes. Na lista, o lote ocupa uma linha (usados, disponíveis, pausados, `Ver lote` e `Baixar CSV`); um código avulso aparece pela busca, com `Ver no lote`.

![Gerar cupons em massa](../imagens/aplicacao/APP-71-lote-novo.png)

A tela do lote mostra os totais, `Baixar CSV`, `Pausar lote` e `Retomar lote` (só os códigos sem uso) e os códigos com busca e filtro (Disponível, Usado, Pausado), 25 por página, cada um com Pausar ou Retomar. O CSV (ponto e vírgula, abre no Excel) traz Código, Situação (Disponível, Reservado, Usado, Pausado, Expirado), Pedido e Data de uso. Gerar, pausar, retomar e exportar vão para a auditoria.

![Lote de cupons](../imagens/aplicacao/APP-72-lote.png)

Na compra, **R$ por pedido** divide o valor entre os ingressos do pedido (sem deixar o total negativo) e gasta um uso por pedido; o **mínimo e máximo de ingressos** recusa o cupom com o motivo ("Cupom vale para pedidos a partir de 3 ingressos"). Os dados de exemplo trazem DESCONTO100 (20% com faixa de 100% nos 2 primeiros usos), FAMILIA30 (R$ 30,00 por pedido a partir de 3 ingressos, 1 por CPF) e o lote SORTEIO (50 códigos de 50%).

### Tela de check-in

Em `/portaria/`, feita para o celular. Quem tem o perfil Portaria cai nela depois do login e vê só os eventos com acesso ativo; Administrador e Produtor operam qualquer evento visível. Antes da 1ª leitura, a pessoa confirma a sessão de trabalho; o topo mostra a sessão e os presentes de válidos, com `Trocar sessão`. O acesso é conferido a cada leitura, então revogar bloqueia na hora.

- **Ler QR**: o campo recebe o QR (câmera do navegador, com `Usar a câmera`, ou leitor Bluetooth) ou o código digitado. Verde: "Entrada liberada" com sessão, tipo, pedido e o registro (leitor, operador, hora, origem). Recusas com selo, ícone e orientação próprios: já utilizado em vermelho (neste leitor ou no Leitor N, com a hora e o operador), outra sessão em roxo (com a data e "oriente a voltar na sessão do ingresso"), outro evento, cancelado e código inválido; sem conexão em cinza, com `Tentar de novo`. `Ler próximo QR Code` fecha o resultado e devolve o foco ao campo de leitura. Recusas vão para as ocorrências; o banco aceita uma entrada por ingresso.
- **Meia-entrada**: laranja, nada é gravado até `Documento conferido · confirmar entrada` ou `Recusar`.
- **Falha de conexão**: cada leitura tem uma chave. Sem conexão, a tela avisa "Sem conexão · entrada não confirmada" e `Consultar resultado` mostra "Entrada confirmada" se ela chegou a ser gravada.
- **Buscar**: nome, CPF ou nº do pedido, só na sessão confirmada, com CPF mascarado e `Confirmar entrada`.
- **Testar leitor**: "Modo de teste", nada é gravado; mostra cada resultado e lê um ingresso real sem dar entrada.

Cada celular vira um leitor ("Leitor 1", "Leitor 2") pelo cookie do aparelho.

<p>
<img src="../imagens/aplicacao/APP-47-checkin-sessao.png" alt="Confirmar a sessão" width="220">
<img src="../imagens/aplicacao/APP-48-checkin-liberado.png" alt="Entrada liberada" width="220">
<img src="../imagens/aplicacao/APP-49-checkin-ja-utilizado.png" alt="Já utilizado" width="220">
</p>
<p>
<img src="../imagens/aplicacao/APP-50-checkin-meia.png" alt="Meia-entrada" width="220">
<img src="../imagens/aplicacao/APP-51-checkin-busca.png" alt="Busca manual" width="220">
<img src="../imagens/aplicacao/APP-52-checkin-teste.png" alt="Teste do leitor" width="220">
</p>

### Compra

A jornada do comprador, do jeito da [seção 3 do fluxo de telas](../planejamento/fluxo-de-telas.md#3-visão-do-comprador). Os prints usam a Mostra de Dança Contemporânea (Inteira R$ 50,00, meias R$ 25,00 e o cupom MOSTRA20, 20% só na Inteira).

A vitrine lista os eventos publicados, públicos e com sessão futura, por data, cada um com a data, o local e a cidade e a mesma ação principal, `Escolher ingressos`. A busca acha pelo nome do evento, do local ou pela cidade, diz quantos eventos encontrou e tem `Limpar busca`; sem resultado, sugere conferir a grafia ou buscar pela cidade (lote 4, 18/12/2026). Não há filtros por data ou categoria.

![Vitrine](../imagens/aplicacao/APP-20-vitrine.png)

<img src="../imagens/aplicacao/APP-20-celular-vitrine-busca.png" alt="Vitrine no celular com a busca por cidade" width="300">

Na página do evento, as sessões ficam uma por linha logo abaixo do título; no celular, o quadro de sessões e preços vem logo depois do título e do local, antes da descrição. A política fica recolhida em `Ver política de cancelamento` (o aceite é pedido na compra). O comprador escolhe a sessão e a quantidade de cada tipo de entrada, com os botões − e + (sem JavaScript, o campo numérico continua valendo). A sessão mostra a situação em texto (Disponível, Últimos ingressos, Esgotado). Até o limite por pedido: o + para no limite. O total muda a cada alteração e o botão diz quantos ingressos entram no carrinho ("Adicionar 3 ingressos"). Abaixo do botão, as formas de pagamento vêm da Conta de recebimento: só os meios ativados para ingressos (Pix, Cartão de crédito, Boleto) e, com o cartão, só o maior número de parcelas ("em até 12x"), sem dizer com ou sem juros (usuário, 15/12/2026). A página também mostra a política do evento, o local com o endereço completo e `Ver no mapa` (link de busca do Google Maps com o nome e o endereço), com as informações para o público do cadastro do local, só as preenchidas: Acessibilidade (Rampa de acesso, Banheiro adaptado), Estacionamento e Observações (18/12/2026) e "Sobre o produtor", com os dados da Produtora e o botão `Fale com a produtora pelo WhatsApp` (HU-116): abre o WhatsApp no número do campo Telefone/WhatsApp da Produtora, com a mensagem "Olá! Tenho uma dúvida sobre o evento <nome>: <link da página>". Sem número válido (DDD + número), o botão não aparece; na prévia também não. No celular, `Escolher ingressos` aparece logo abaixo do título, com o menor preço ("a partir de R$ 25,00"), e leva ao quadro de compra; num evento só idealizado, o botão é `Ver kits` (lote 4, 18/12/2026).

![Página do evento com a escolha de sessão e quantidades](../imagens/aplicacao/APP-21-pagina-com-compra.png)

<img src="../imagens/aplicacao/APP-21-celular-pagina-topo.png" alt="Página do evento no celular com Escolher ingressos logo abaixo do título" width="300">

O visitante monta o carrinho sem conta. Para usar cupom ou continuar, entra ou cria a conta, num cartão central que mostra o que está em jogo: **Entre para continuar a compra**, com o evento, a sessão e a quantidade de ingressos e, quando veio do cupom, o código guardado (ícone de etiqueta). O botão diz **Entrar e voltar à compra**; `Esqueci minha senha` e `Criar conta` levam o mesmo destino, e depois de trocar a senha no mesmo navegador `Entrar e voltar à compra` volta ao carrinho. Ao voltar, o carrinho passa para a conta e o cupom guardado é validado e aplicado na hora: a mensagem diz "Cupom X aplicado a N ingressos" ou que ele ainda não foi aplicado, com o motivo e o código no campo. Se o carrinho do navegador expirou, a tela de acesso explica isso antes de pedir nova seleção.

![Entrar para usar cupom](../imagens/aplicacao/APP-22-entrar-para-usar-cupom.png)

![Criar conta](../imagens/aplicacao/APP-30-criar-conta.png)

Criar conta usa o mesmo cartão. A ordem é Nome completo → E-mail → CPF → Celular → Senha; a explicação do CPF fica junto ao campo e os requisitos junto à senha, com o botão de olho **Mostrar senha** / **Ocultar senha** (sem JavaScript, o botão não aparece). O aceite dos Termos fica num grupo **Obrigatório**, separado de **Quero receber novidades por e-mail (opcional)**. Quando o cadastro começa no carrinho, o botão é **Criar conta e voltar à compra**. Com erro, a mensagem fica junto ao campo e os dados digitados continuam na tela (menos a senha).

No carrinho, `Tenho um cupom` fica dentro do Resumo, acima do total (recolhido; abre com código digitado, erro ou cupom aplicado). O erro aparece junto do campo, com o código digitado mantido (lote 4, 18/12/2026). Ele aplica o código em cada ingresso elegível que ainda não tem cupom: um cupom por ingresso. O desconto aparece por ingresso e no resumo, com "N de M ingressos com desconto" junto ao total; os cupons aplicados (com Remover) ficam em `Ver cupons aplicados`. Nada fica reservado até `Continuar`. Para continuar, o e-mail da conta precisa estar confirmado. Na etapa Pagamento, `Tenho um cupom` aparece de novo abaixo do resumo: aplica o código nos ingressos elegíveis ainda sem cupom e reserva os usos na hora, ou remove um cupom aplicado, atualizando o total (com R$ 0,00, a tela passa a `Confirmar ingresso`). Depois de gerar o Pix o cupom não muda mais; se a reserva vencer, os usos voltam ao cupom. Os cupons de kit ([HU-165](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)) entram do mesmo jeito: cada código cobre as Inteiras até os usos que restam, outro cupom do kit cobre as seguintes e a Meia recusa com "vale só na Inteira".

![Carrinho com o cupom em 2 ingressos](../imagens/aplicacao/APP-23-carrinho-com-cupom.png)

<img src="../imagens/aplicacao/APP-23-celular-carrinho-cupom.png" alt="Carrinho no celular com o erro do cupom junto do campo, no resumo" width="300">

`Continuar` reserva os lugares por 5 minutos (ou o prazo das regras de venda) e tira os ingressos do carrinho. Em Participantes ("Quem vai ao evento?"), o 1º ingresso vem com os dados da conta, marcado como tal e editável; cada ingresso pede nome e e-mail, e as políticas dos eventos do pedido são aceitas num só bloco no fim da tela (29/12/2026): o link de cada política, com os eventos a que vale (a mesma política em vários eventos aparece uma vez), e uma caixa `Li e aceito`; o aceite continua gravado por versão da política, com data e IP. `Ir para pagamento` vem depois do aceite, junto ao total, na ordem de leitura e de teclado. Com erro, um resumo no alto aponta o ingresso e o campo ("Confira o e-mail do participante do ingresso 2"), com link para ele, e o que foi digitado continua na tela. `Voltar ao carrinho` desfaz a reserva e devolve os ingressos, com os cupons.

**Galeria de divulgação e página do evento** (30/12/2026, revisão do usuário). A galeria mostra a imagem em destaque e, abaixo, as miniaturas de todas as imagens; troca sozinha a cada 5 s, com barrinha de progresso na miniatura, botão `Pausar`/`Retomar` e pausa com o mouse em cima, com o foco do teclado ou com a aba escondida; com "reduzir movimento", não troca sozinha. Arrastar com o dedo ou o mouse passa a imagem; clicar abre em tela cheia (setas, ← →, Esc). A página ganhou sobretítulo, título maior, pílulas de data e local, sessões em cartões com o selo da data, quadro de ingressos fixo ao rolar e seções em cartões; no celular, uma barra fixa `Escolher ingressos` aparece quando o quadro não está à vista. Sem JavaScript, tudo funciona como antes.

**Pendências do EP14** (30/12/2026). Lembrete à produtora 7 e 1 dia antes da abertura agendada da venda de ingressos enquanto algum kit tiver desconto a definir (HU-162, modelo "Lembrete de desconto de kit a definir", tarefa de hora em hora). Nas vendas do kit (HU-167): filtro por titular, `Baixar CSV` e `Reenviar e-mail` dos cupons. Migração nova: comunicacao 0016.

**Telas da compra mais limpas** (30/12/2026, pedido do usuário). Carrinho: pedidos em aberto num bloco só (com vários, uma lista que abre), sem reservas já vencidas; "N ingressos no carrinho" e "cupom aplicado" numa mensagem só; as regras do cupom num ⓘ ao lado de "Tenho um cupom"; no resumo do cupom fica só o saldo, porque em quais ingressos e quanto já aparecem em cada linha. Participantes: selo do tipo de entrada com ícone, o aviso da meia num ⓘ ao lado do selo e, quando há meia, o documento exigido no Resumo da compra. Carrinho, Participantes e Pagamento: o nome do tipo de ingresso ("Ingresso do espetáculo") só aparece quando o evento tem mais de um; "Usar CÓDIGO neste ingresso" só onde o cupom vale. Pagamento: sem a linha que repetia o cupom.

**Meus ingressos como carteira** (30/12/2026, revisão do usuário). Abas Próximos, Histórico e Cancelados, com a contagem; uma sessão por cartão com o cabeçalho marinho do checkout e a data à esquerda, só a próxima aberta. Cada ingresso numa linha: participante, categoria, `Abrir ingresso` e o menu ⋮ (Baixar PDF, Ver pedido, Reenviar por e-mail, carteira digital e, separado, Cancelar ingresso, que segue para a tela de confirmação). Nome e tipo repetidos na sessão ganham os 4 últimos caracteres do código. "Adicionar à agenda" é um botão com menu. O ingresso passa por todos os do comprador na mesma sessão ("1 de 6"), com as setas, o teclado ou deslizando no celular, onde ocupa a tela com o QR grande. As regras de cancelamento, reenvio e acesso não mudaram.

**Duas vitrines independentes** (30/12/2026, usuário: "São 2 vitrines independentes: Kits e Eventos (Ingressos)"). `/` é a vitrine de eventos, só com ingressos; `/VendaKit/` é a vitrine de kits ([HU-197](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md), que substitui a antiga HU-168, "não existe venda de kit no evento"); o topo tem `Eventos` e `Kits`.

**Kit e evento em páginas separadas** (30/12/2026, usuário: "KIT é uma venda. Evento é outra."). A venda de kits tem página própria, `/e/<evento>/kits/`, com a mesma galeria, como funciona, os kits e o produtor; a página do evento fica só com ingressos e não menciona kits. Na vitrine, cada venda tem seu cartão: `Kits` (com a data ou "Data e local a definir") e `Ingressos`. Sem data e local, o link do evento leva à venda dos kits. A prévia tem os botões `Ingressos` e `Kits`.

**Carrosséis** (30/12/2026, [avaliação no roadmap](../planejamento/roadmap.md)). Imagens do evento: o trilho continua deslizando em CSS; com JavaScript (`static/carrossel.js`), setas e pontos deslizam sem mudar a URL nem encher o histórico do Voltar, o ponto atual fica marcado, ← → trocam a imagem e as imagens a partir da 2ª carregam sob demanda; sem troca automática. Participantes: os pontos viraram abas com o nome do evento e o progresso (`1/2`, ✓ quando completo); a troca de evento desliza suave; no celular as abas dividem a largura e as setas saem (as abas e o deslizar no cartão bastam). Sem JavaScript, tudo como antes.

**Microinterações** (30/12/2026, a partir da avaliação de referências de UI; nada foi copiado delas, tudo é CSS e JavaScript próprios em `static/app.css` e `static/movimento.js`). Durações padronizadas (`--ms-duracao-rapida`, `--ms-duracao-media`), animando só `transform` e `opacity`, e nenhum movimento para quem ativa "reduzir movimento" no aparelho. O popup de alerta e os avisos do topo entram suavemente; o botão de copiar confirma com ✓; os botões de envio demorado (Gerar Pix, Continuar para o Pix, Gerar códigos) mostram "Processando…" e não aceitam o segundo clique; a compra e o kit confirmados mostram um ✓ que se desenha; o contador do carrinho destaca quando muda; o item removido sai suave; o resumo do kit esmaece enquanto recalcula; o Pix aguardando tem um ponto que pulsa enquanto a confirmação é consultada. Sem JavaScript, tudo funciona como antes.

**Revisão dos kits e padronização dos cupons** (30/12/2026). A revisão antes de salvar o kit usa a largura toda: preço e períodos lado a lado e, embaixo, os cupons numa tabela com uma linha por cupom (quantidade, desconto e quanto a Inteira fica). O cupom avulso e o lote seguem o padrão dos kits: Tipo de desconto e Aplicar a em listas suspensas, Valor do desconto com R$ ou % (só números e vírgula), os três na mesma linha no computador e empilhados no celular; o valor some quando o tipo é Ingresso gratuito; Eventos e Tipos de ingresso permitidos em caixas de marcar; switch Ativo (desligado = pausado, a mesma regra de Pausar/Retomar; no lote, os códigos nascem pausados); explicações nos ⓘ. As regras de negócio não mudaram.

**2ª revisão dos e-mails e Pix pago depois do prazo** (29/12/2026).
- Agenda sem o link pessoal: o `.ics` anexo e o texto do e-mail não levam mais o link nem o código do ingresso (a agenda pode ser compartilhada ou repassada ao serviço de calendário). Os links longos do Google Agenda e do Outlook saíram; a agenda vai só pelo `.ics`.
- Assuntos curtos, com o pedido no fim: "Ingresso de Ana S. · 01/01 às 19h · #N", "Compra confirmada · 5 ingressos · #N", "Pagamento pendente · …", "Kit confirmado · Seus 2 cupons · #N", "Prazo do Pix encerrado · #N". Nome igual na mesma sessão ganha o número.
- Ingresso: "Abrir meu ingresso" logo no início e, no HTML, o cartão azul com data, evento, participante e o tipo de entrada.
- Pagamento pendente: prazo, total e uma linha por evento; botão "Consultar pagamento" para quem já pagou.
- Cupons do kit: cada cupom diz o desconto na Inteira e tem o botão "Usar cupom CÓDIGO".
- Pix expirado: não garante mais que "nada foi cobrado".
- **Pix pago depois do prazo** (pedido do cliente): o sistema tenta reservar de novo os mesmos lugares, tipos, kits e usos de cupom. Havendo tudo, a venda é concluída e os ingressos (ou cupons) saem por e-mail como numa compra normal. Faltando algo (lugar, tipo esgotado, kit, uso de cupom, sessão já começada), o pedido fica reembolsado, a devolução do Pix começa sozinha (cartão vai para "Fazer no banco") e a tela do pedido abre um popup (ícone âmbar, × para fechar) com o motivo, a devolução em destaque (verde quando concluída, azul em processamento) e um botão azul de largura total que diz a ação: "Ir ao carrinho com N ingressos", "Ver outros eventos" (sessão esgotada, título "Ingressos indisponíveis") ou "Ver kits disponíveis" (sem e-mail; o e-mail é só o de reembolso concluído). No botão, voltam ao carrinho só os ingressos que têm lugar hoje, com os preços de agora (ex.: pedido de 10 e 9 lugares livres: 9 voltam, e o popup diz "9 dos 10"). O carrinho mostra o subtotal de cada evento. O botão não duplica os ingressos se usado de novo. Enquanto confere, a tela se atualiza sozinha. Uma varredura a cada 5 minutos resolve o que tiver ficado para trás.

**E-mails em HTML** (29/12/2026). Cada e-mail vai com o texto e uma versão HTML montada a partir dele (`comum/email_html.py`): cabeçalho com o nome da produtora, o assunto como título, "Rótulo: link" vira botão (o 1º é o principal), linhas "Rótulo: valor" viram um cartão de detalhes, a lista de cupons mostra cada código com o próprio botão, e Google Agenda, Outlook e as carteiras viram botões menores. Os modelos continuam editáveis em texto simples; o HTML acompanha o que estiver escrito.

**Revisão dos e-mails de compra** (29/12/2026). A retomada de envios nunca manda ao endereço antigo depois de uma correção (a tentativa antiga fica como `cancelado` no histórico) e cada reenvio é retomado pela própria chave; cupons do kit, falta pagar e Pix expirado também têm retomada. O comprador recebe um **resumo do pedido** (sessões por evento, quantidade e total, sem os ingressos de terceiros); não vai quando o único ingresso é do próprio comprador. O ingresso individual tem assunto `Ingresso de {primeiro_nome} · evento · sessão` (o mesmo primeiro nome na mesma sessão ganha o número), o link `Abrir ingresso` logo depois do local e `Dúvidas? Entre em contato com a produtora`, com o e-mail e o telefone do cadastro (o remetente não recebe respostas). Os modelos ainda com o texto padrão antigo passam ao novo (migração `comunicacao 0014`); os editados pela produtora ficam como estão.

**E-mails do kit e Meus kits no celular** (29/12/2026, da demonstração da compra do kit). `Pedido #…: falta pagar` diz o que está sendo pago (`Kit Mostra Expressar · Mostra…` ou `3 ingressos · Mostra…`) e, no kit, que depois do prazo o pedido é cancelado e o kit volta à venda (o kit não reserva lugar). O e-mail dos cupons confirma o pagamento com o valor (ou "emitido sem cobrança"), traz o link de compra de cada cupom e o link de Meus kits. Variáveis novas nos modelos: `compra`, `depois`, `pagamento`, `meus_kits`; modelos já editados pela produtora continuam valendo. Em Meus kits, no celular, cada cupom vira um cartão (código, desconto, usos, situação e `Usar cupom` na largura toda), sem a tabela que passava da tela.

**Participantes por evento e sessão** (proposta do carrossel, 29/12/2026). Os ingressos vêm agrupados por evento (pela 1ª sessão) e por sessão, numerados nessa ordem, com o selo curto do tipo de entrada (`Rótulo curto` do tipo: Meia, 60+, PCD, ID Jovem; vazio, o nome). Com 2 ou mais eventos, um carrossel mostra um evento por vez (setas, pontos, teclado e deslizar no cartão), com "Evento 1 de 2" e "3/5 preenchidos"; sem JS, os eventos ficam um abaixo do outro. `Usar dados de outra sessão` copia nome e e-mail de quem já foi preenchido em outra sessão, sem mudar o tipo. O resumo da compra fica na lateral (no celular, em `Ver resumo`, com total e botão principal fixos no rodapé); o botão leva ao próximo ingresso vazio (`Preencher ingresso 3`, `Ir ao próximo evento`) e só envia com todos preenchidos. Mesmo nome e e-mail só pede confirmação **na mesma sessão** ([HU-059](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md)): a mesma pessoa em outra sessão é o esperado.

![Participantes com a política do evento](../imagens/aplicacao/APP-24-participantes.png)

![Participantes com o resumo de erros](../imagens/aplicacao/APP-24-participantes-erro.png)

Em Pagamento, o resumo e a forma de pagamento: Pix e, se a conta de recebimento ativar, cartão de crédito. Com total de R$ 0,00 (ingresso gratuito ou cupom de 100%), a tela mostra `Confirmar ingresso`, sem meio de pagamento.

![Pagamento](../imagens/aplicacao/APP-25-pagamento.png)

Com total R$ 0,00, a 3ª etapa se chama **Confirmação** (título e indicador de etapas), o botão da etapa Participantes diz `Ir para confirmação` e o aceite da política vem antes dele.

![Pedido gratuito com Confirmar ingresso](../imagens/aplicacao/APP-64-confirmar-ingresso-gratuito.png)

`Gerar Pix` grava a cobrança antes de chamar o banco e dá 15 minutos para pagar. A tela mostra o QR Code, o código copia e cola, o valor e o horário limite, com contagem regressiva, e consulta a situação a cada 5 segundos. Se o banco recusar, aparece "Não foi possível gerar o Pix" com `Tentar de novo`; se não responder, "Gerando o Pix…", e a nova tentativa usa a mesma cobrança. Em desenvolvimento, o banco é simulado e o botão `Simular pagamento` faz o papel do aviso.

![Pix aguardando pagamento](../imagens/aplicacao/APP-26-pix.png)

**Cartão pelo link do C6** ([HU-054](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md), 18/12/2026). Com o cartão ativo na conta de recebimento para a venda (ingressos ou kits, só no C6), a tela mostra os dois meios como cartões e, no cartão, as parcelas de 1x ao máximo configurado numa lista suspensa (padrão MS-UX: lista longa; 29/12/2026). Cada opção é curta, com o valor da parcela ("6× de R$ 13,33 sem juros", "7× de R$ 13,02"), e abaixo da lista aparece o texto completo da escolhida, com o total e o acréscimo calculados com as taxas do contrato: "7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)". O botão diz o total escolhido (`Pagar R$ 119,47 em 7x`). As parcelas do Pix Automático seguem o mesmo formato ("3 parcelas de R$ 50,00", com as datas na linha de baixo). Sem JavaScript, tudo aparece e o botão diz `Continuar`.

O site grava a cobrança antes de chamar o banco, como no Pix, e pede à Cobranca-API o link (`POST /checkout`) com o valor já com o acréscimo, `juros_por=loja`, as parcelas fixas, o prazo para pagar e a página de retorno. A referência do pedido vai como `Idempotency-Key`, então `Tentar de novo` depois de um timeout não cria um segundo link; trocar de meio ou de parcelas descarta a tentativa anterior. O comprador digita o cartão no site do banco, e os dados do cartão não passam pelo Gestão de Shows. Na volta, a mesma tela de Pagamento diz "Você voltou do banco" e confere a situação a cada 5 segundos. O aviso `checkout.atualizado` com status `liquidado` e o valor do link confirma o pedido, pelo mesmo caminho do Pix. Se o prazo vencer, o link é cancelado no banco (`DELETE /checkout/{id}`). Em desenvolvimento, o banco simulado devolve direto à página de retorno, com `Simular pagamento`.

![Pagamento com cartão em 7x](../imagens/aplicacao/APP-66-pagamento-cartao.png)

![De volta do banco, aguardando a confirmação do cartão](../imagens/aplicacao/APP-67-cartao-retorno.png)

<img src="../imagens/aplicacao/APP-66-celular-pagamento-cartao.png" alt="Parcelas do cartão no celular" width="300">

Com o aviso do banco, o pedido é confirmado e o worker emite os ingressos: cada um ganha um código curto e um QR assinado, e cada participante recebe o seu por e-mail, com o PDF anexo e um link que abre só aquele ingresso, sem precisar de conta. A tela de compra confirmada diz a situação real dos ingressos ("Seus 3 ingressos estão prontos", "Os 3 ingressos estão sendo emitidos" ou "1 de 3 ingressos prontos"), agrupa os participantes por sessão e mostra `Abrir ingresso` e `Baixar PDF` em cada um pronto, com `Ver meus ingressos` em destaque. Se o prazo vencer antes, a tela mostra "Sua reserva expirou", os lugares e os usos de cupom voltam, e o comprador pode pôr os mesmos ingressos de novo no carrinho.

Em Compra confirmada e em Meus ingressos, cada participante tem `Abrir ingresso` como ação principal e `Baixar PDF` como secundária. Se o e-mail de um ingresso falhar, a tela diz o que acontece de fato: a varredura tenta de novo sozinha a cada 5 minutos, até 5 tentativas ("Tentaremos enviar novamente em alguns minutos"); depois disso, "Não vamos tentar de novo", com o ingresso e o PDF à mão.

![Compra confirmada](../imagens/aplicacao/APP-27-compra-confirmada.png)

Meus ingressos agrupa por evento e sessão: um cartão por sessão com o evento, a data, o local e a cidade, e cada participante com o tipo de entrada e o pedido. As próximas sessões vêm primeiro, da mais próxima; as passadas ficam em `Sessões passadas (N)`, recolhidas. Pedidos ainda em andamento (reservado ou aguardando o Pix ou o cartão) ficam no alto, com `Continuar o pedido`, `Ver o Pix` ou `Ver o pagamento` (lote 4, 18/12/2026).

![Meus ingressos](../imagens/aplicacao/APP-28-meus-ingressos.png)

<img src="../imagens/aplicacao/APP-28-celular-meus-ingressos.png" alt="Meus ingressos no celular, com o pedido em andamento no alto e os ingressos por sessão" width="300">

### Ingresso para entrada

A tela que o participante mostra na portaria: situação (Válido para a entrada, Usado em, Cancelado ou Emitindo ingresso), QR Code, código curto para digitar, dados da sessão e `Baixar PDF`. O comprador passa de um ingresso para outro do pedido (‹ 1 de 3 ›); quem abre pelo link do e-mail vê só o seu. Cancelado ou em emissão, a tela não mostra QR. Se o e-mail falhar, Meus ingressos avisa "Não conseguimos enviar o e-mail. Seu ingresso está aqui." e o worker tenta de novo.

<img src="../imagens/aplicacao/APP-31-celular-ingresso.png" alt="Ingresso para entrada no celular, com QR Code e código curto" width="300">

### No celular

O painel, o assistente e a compra se ajustam à largura do celular; tabelas largas rolam na horizontal. No Pix, o QR Code vem antes do resumo.

<p>
<img src="../imagens/aplicacao/APP-10-celular-meus-eventos.png" alt="Meus eventos no celular" width="300">
<img src="../imagens/aplicacao/APP-11-celular-ingresso.png" alt="Etapa Ingresso no celular" width="300">
<img src="../imagens/aplicacao/APP-19-celular-revisar.png" alt="Etapa Revisar e publicar no celular" width="300">
<img src="../imagens/aplicacao/APP-29-celular-pix.png" alt="Pix no celular, antes do resumo" width="300">
</p>

### Financeiro › Recebimentos

`Financeiro › Recebimentos` ([HU-080](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), [HU-081](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md)) mostra o resultado de um evento, desde a abertura ou num período de pagamento (dd/mm/aaaa). O dinheiro cai direto na conta da produtora pela Cobranca-API: não há repasse. Os cartões trazem a receita bruta (preço de tabela), os descontos (cupons comuns, de kit e cortesias), os pagos (ingressos e kits separados; no cartão parcelado, com o acréscimo), os reembolsos concluídos (e os pendentes) e o **valor pago** (pagos − reembolsos). Taxas e descontos do banco ficam no extrato, fora do sistema. Pedido com ingressos de vários eventos: cada evento soma só os seus itens, e o acréscimo do cartão é dividido pelo valor de cada item. Abaixo, os valores por meio de pagamento (Pix, cartão, sem valor) e por tipo de ingresso (cada tipo de entrada, com cupom, cupom de kit, cortesia e kits).

![Recebimentos e resultado do evento](../imagens/aplicacao/APP-91-recebimentos.png)

A lista **Recebimentos por pedido** tem comprador, **CPF completo** (para a prestação de contas da Lei Rouanet), meio, data do pagamento, valor pago por este evento e a situação (Pago, Aguardando pagamento, Reembolso pendente, Parcialmente reembolsado, Reembolsado). `Exportar CSV` gera a mesma lista, com data e hora, e fica na auditoria. Administrador, Produtor e Financeiro veem; a Portaria não entra.

A aba **Kits (caixa antecipado)** ([HU-182](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md)) mostra quanto os compradores já pagaram pelos kits, dia a dia, com reembolsos e acumulado (e CSV), para a escola planejar as contratações antes da venda de ingressos. Ao lado, os **usos de cupons disponíveis** (cupons ilimitados à parte, sem total) comparados aos lugares livres de cada sessão, só como referência; sem sessão, aparece "Data e local a definir".

![Caixa antecipado dos kits](../imagens/aplicacao/APP-92-caixa-dos-kits.png)

<img src="../imagens/aplicacao/APP-93-celular-recebimentos.png" alt="Recebimentos no celular" width="220">

### Bilheteria

O perfil **Bilheteria** ([HU-085](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-085-vendas-presenciais.md)) entra direto em `/bilheteria/` e vê só as sessões que ainda não acabaram (a venda vai até o fim da sessão, ou 3 horas depois do início). Escolhida a sessão, informa a quantidade de cada ingresso (inclusive os ocultos), como a pessoa pagou (dinheiro, cartão ou Pix na maquininha) e, se quiser, nome e e-mail para mandar os ingressos. Meia-entrada pede `Conferi o documento da meia-entrada`. Até 50 ingressos por venda; respeita lugares e estoque.

O dinheiro não passa pelo sistema: a venda só fica registrada. O ingresso já sai **com a entrada feita** (portaria "Bilheteria"), e o painel do evento, o borderô e o Financeiro › Recebimentos contam a venda nos meios "Bilheteria: dinheiro", "cartão na maquininha" e "Pix na maquininha". Abaixo do formulário ficam as vendas da sessão, com totais por meio. Quem vendeu pode `Desfazer` em até 15 minutos, com motivo; Administrador e Produtor, a qualquer hora. Desfazer cancela o pedido e a entrada e devolve os lugares. Tudo fica na auditoria. Não há abertura e fechamento de caixa.

<p>
<img src="../imagens/aplicacao/APP-146-bilheteria-sessoes.png" alt="Bilheteria: escolha da sessão" width="420">
<img src="../imagens/aplicacao/APP-147-bilheteria-venda.png" alt="Bilheteria: nova venda e vendas da sessão" width="420">
</p>

### Financeiro › Conciliação e chargebacks

`Financeiro › Conciliação` ([HU-083](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md)) confere as cobranças de um período (até 31 dias) com o banco pela Cobranca-API: `GET /pix/{txid}` (situação e valor), `GET /checkout/{id}` (cartão, só a situação) e `GET /pix-automatico/cobrancas/{txid}`; e lista os Pix recebidos (`GET /pix/recebidos`) para achar dinheiro sem pedido. Cada diferença vira uma divergência: pago no banco e não no sistema, pago no sistema e não no banco (no cartão, pode ser estorno ou chargeback, com link para registrar), valor diferente, Pix recebido sem pedido e não consultada (falha da API). Repetir a conferência não duplica, e a divergência que voltou a bater fecha sozinha. `Resolver` pede o que foi feito. Todo dia o worker confere o dia anterior (`financeiro.tasks.conciliar_ontem`) e manda e-mail ao Administrador e ao Financeiro se achar divergência nova, sem dados do comprador. Vendas da bilheteria e taxas do cartão ficam fora.

![Conciliação com divergências abertas](../imagens/aplicacao/APP-143-conciliacao.png)

`Financeiro › Chargebacks` ([HU-084](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-084-chargeback.md)) registra à mão a contestação de um pagamento com cartão, porque a Cobranca-API não avisa chargeback: nº do pedido, valor contestado, data do aviso do banco e motivo. O pedido sai do caixa, os ingressos sem entrada passam a ser recusados na portaria e os cupons do kit são cancelados; ingresso já usado continua usado. O Administrador e o Financeiro recebem e-mail. No resultado, **ganha** devolve tudo como estava e **perdida** devolve os lugares e o estoque à venda. A ficha do cliente tem `Registrar chargeback` ao lado de `Abrir reembolso`.

<p>
<img src="../imagens/aplicacao/APP-144-registrar-chargeback.png" alt="Registrar chargeback de um pedido no cartão" width="420">
<img src="../imagens/aplicacao/APP-145-chargeback-aberto.png" alt="Chargeback em contestação" width="420">
</p>

### Configurações de venda

`Configurações › Regras de venda` ([HU-112](../planejamento/historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)) guarda os padrões que todos os eventos herdam: **reserva do carrinho** (5, 10, 15 ou 30 minutos), **prazo para pagar** (10, 15 ou 30 minutos, a validade do Pix e do link do cartão), **limite de ingressos por pedido** (padrão de cada ingresso novo, que pode mudar no evento; sem limite por CPF), **arrependimento** (nunca menos que 7 dias, CDC art. 49; o banco também recusa) e até quantas horas antes da sessão o reembolso é automático. Meios de pagamento e parcelas ficam na conta de recebimento. Mudanças valem para os pedidos novos e vão para a auditoria só com o que mudou: cada pedido guarda, na compra, o arrependimento, o cancelamento automático e a correção de participantes daquele dia (`Pedido.regras_compra`, decisão B7 de 22/12/2026). Só o Administrador entra.

![Regras de venda](../imagens/aplicacao/APP-94-regras-de-venda.png)

`Configurações › Políticas e textos` ([HU-172](../planejamento/historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md)) reúne os Termos de Uso, a Política de Privacidade e a política padrão dos eventos, cada um com versões. A versão publicada é somente leitura: **Criar rascunho a partir da vigente**, editar, **Pré-visualizar** como o comprador vai ler e **Publicar**, que pede a confirmação "substituir a versão vigente". A anterior fica no histórico como Substituída, com quem publicou e quando; nada é apagado. A política precisa manter o arrependimento de 7 dias. A conta guarda a versão dos termos aceita no cadastro e o pedido guarda a versão da política aceita, com data, hora e IP. O cadastro do comprador e o rodapé têm links para `/termos/` e `/privacidade/`.

![Políticas e textos](../imagens/aplicacao/APP-95-politicas-e-textos.png)

![Rascunho com prévia](../imagens/aplicacao/APP-96-politica-previa.png)

![Publicar substitui a versão vigente](../imagens/aplicacao/APP-97-publicar-politica.png)

No painel do evento, `Mais ações › Política do evento` ([HU-019](../planejamento/historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)) escolhe entre a política padrão da produtora e um **texto próprio**, que nasce da padrão e segue o mesmo rascunho, prévia e publicação. O texto próprio só pode ser escolhido depois de publicado. A página do evento mostra a política que vale e o comprador aceita na etapa Participantes.

![Política do evento](../imagens/aplicacao/APP-98-politica-do-evento.png)

<img src="../imagens/aplicacao/APP-99-termos-de-uso.png" alt="Termos de Uso no site" width="420">

### E-mails

`Cadastros › Modelos de e-mail` ([HU-173](../planejamento/historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md)) lista todos os e-mails do sistema, com o assunto e quando cada um é enviado; Administrador e Produtor editam. Cada modelo mostra ao lado as **variáveis do seu tipo** (por exemplo `{nome}`, `{evento}`, `{sessao}`, `{link_ingresso}`); variável desconhecida é recusada ao salvar, com o nome dela. **Pré-visualizar** mostra o e-mail com dados de exemplo e **Enviar teste para mim** manda o texto em edição só para quem está logado, sem entrar no log nem mudar os envios programados. Os modelos do sistema são editados, nunca excluídos, e têm **Restaurar texto padrão**; o selo "Editado" mostra os que mudaram. **Novo modelo** cria um modelo personalizado para os e-mails automáticos, que pode ser excluído enquanto não foi usado. O convite da equipe passou a usar o modelo. **Aguardando pagamento** sai quando o Pix ou o link do cartão é gerado, com o link para voltar ao pagamento e o horário-limite; **Pix expirado** sai quando o pedido com Pix gerado expira sem pagamento (reserva que vence antes do Pix não avisa); o **lembrete de usos restantes do kit** sai 7 e 1 dia antes do fim das vendas de ingressos (a data marcada ou, sem ela, o início da última sessão), pelo beat de hora em hora, para os titulares com usos. Cada um uma vez. O boleto é da Release 2.

![Modelos de e-mail](../imagens/aplicacao/APP-100-modelos-de-email.png)

![Editar modelo com prévia e variáveis](../imagens/aplicacao/APP-101-editar-modelo-de-email.png)

O **log de envios** guarda cada e-mail por destinatário: quando, para quem, modelo, assunto, evento e situação (Enviado, Pendente, Falhou, com as tentativas e o erro), com busca e filtros. O Produtor com eventos liberados vê só os envios desses eventos.

![Log de envios](../imagens/aplicacao/APP-102-log-de-envios.png)

No painel do evento, `Mais ações › E-mails automáticos` ([HU-091](../planejamento/historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md)) agenda e-mails com o lembrete do sistema ou um modelo personalizado: **após a compra** (X horas depois de o ingresso ser emitido; só para quem compra depois de criar), **X dias** ou **X horas antes da sessão** e **X horas depois do fim da sessão**. A cada 15 minutos o beat manda um e-mail por ingresso, para o participante, com o link do ingresso; quem já recebeu não recebe de novo, e se o evento for adiado o lembrete vale para a nova data. Evento cancelado não envia. Falha é tentada de novo nas próximas varreduras (até 5 vezes). Cada comunicação mostra enviados e falhas e pode ser pausada; só é excluída se ainda não enviou.

![E-mails automáticos do evento](../imagens/aplicacao/APP-103-emails-automaticos.png)

### Clientes e pedidos

`Cadastros › Clientes e pedidos` ([HU-175](../planejamento/historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)) localiza o comprador por nome, e-mail, CPF, nº do pedido ou nome/e-mail de um participante. A lista e a ficha mostram o contato **mascarado** (m***@exemplo.test, ***.982.247-**, (31) *****-4321); **Revelar contato** mostra tudo e fica na auditoria. A ficha traz os consentimentos e os pedidos (menos o carrinho em andamento), com situação, ingressos (código, participante, sessão, situação), kits e cupons (usos e situação). Ações, todas na auditoria:

- **Reenviar** o ingresso disponível ao participante ou **Reenviar cupons** do kit pago ao titular; a mensagem mostra o destinatário mascarado e o envio vai para o log.
- **Corrigir nome** do participante até o check-in, com motivo obrigatório; a tela e o PDF do ingresso passam a mostrar o novo nome.
- **Abrir reembolso** leva ao reembolso manual do pedido (fluxo da HU-082), para Administrador e Financeiro.

Administrador, Produtor e Financeiro entram; o Produtor com eventos liberados vê só os clientes e pedidos desses eventos. Exportar os dados a pedido do titular fica com o lote de LGPD.

![Clientes e pedidos](../imagens/aplicacao/APP-104-clientes.png)

![Ficha do cliente](../imagens/aplicacao/APP-105-ficha-do-cliente.png)

![Corrigir nome do participante](../imagens/aplicacao/APP-106-corrigir-nome.png)

### Borderô por sessão

A aba **Borderô** do painel do evento ([HU-194](../planejamento/historias/EP16-incentivo-a-cultura/HU-194-bordero-por-sessao.md)) fecha a bilheteria e o público da sessão escolhida no topo, ou do evento todo (consolidado). Mostra:

- **Cabeçalho:** evento, sessão (ou as datas de todas), local e produtora com CNPJ.
- **Ingressos válidos:** por tipo de ingresso e categoria (Inteira, meias, com cupom, cupom de kit, cortesia), com preço unitário, quantidade, receita bruta, descontos e valor pago. As cortesias aparecem também por código do cupom.
- **Fechamento:**
  - capacidade e ocupação;
  - meias;
  - receita bruta, descontos e acréscimo do cartão parcelado;
  - valor pago;
  - ingressos reembolsados (o que foi pago e o que voltou);
  - **resultado da bilheteria** (pago − devolvido).
- **Público:** entradas registradas na portaria (pelo QR e pela busca manual), ausentes e horários da primeira e da última entrada.

**Baixar PDF para assinar** gera um A4 com os campos de assinatura da produtora e do responsável pelo local. **Baixar CSV** traz os mesmos números. Antes do fim da sessão (término, ou início + 4 h), a tela e o PDF mostram **Parcial**. Cada download fica na auditoria.

Taxas do Pix e do cartão ficam no extrato do banco: o sistema mostra o que os compradores pagaram. Administrador, Produtor e Financeiro entram.

![Borderô da sessão](../imagens/aplicacao/APP-107-bordero.png)

![PDF do borderô para assinar](../imagens/aplicacao/APP-108-bordero-pdf.png)

### Incentivo à cultura

**Regras de incentivo** ([HU-190](../planejamento/historias/EP16-incentivo-a-cultura/HU-190-regras-de-incentivo.md)). Em `Configurações › Regras de incentivo` (só Administrador), cada lei tem os percentuais, tetos e obrigações: preço médio do inteiro, valor por pessoa, meia de estudante mínima, ações formativas, prazo da prestação de contas, guarda dos dados, texto padrão de crédito, classificação em destaque, as cotas do plano (nome, gratuita ou com preço máximo, mínimo ou máximo em %, para onde vai a sobra) e as marcas obrigatórias (onde aparecem). A **Lei Rouanet** vem pré-carregada e editável, com o aviso para conferir os valores no texto oficial. As imagens oficiais das marcas são enviadas pelo administrador; enquanto faltarem, o checklist avisa.

**Rascunho, prévia, publicação e histórico** (plano de UX, B8, 22/12/2026). Uma regra nova é criada já como versão 1, com `Salvar e publicar`.
- Numa regra que já existe, `Salvar rascunho` guarda a edição sem mudar a versão publicada. Uma marca nova enviada no rascunho também fica fora da versão publicada.
- A **Prévia do rascunho** mostra cada campo, cota e marca que muda (versão publicada × rascunho). Também diz quantos eventos já marcados continuam com a versão em que foram marcados.
- `Publicar versão N` cria a versão seguinte, que vale para os eventos marcados a partir dali. `Descartar rascunho` volta ao que está publicado.
- A lista mostra a versão e o selo **Rascunho**. O evento incentivado mostra a versão que segue e avisa quando a regra já tem uma mais nova.
- O **Histórico da regra** registra criar, salvar rascunho, publicar, descartar, ativar e inativar, com os campos mudados.

<img src="../imagens/aplicacao/APP-133-regras-de-incentivo.png" alt="Regras de incentivo" width="640">

<img src="../imagens/aplicacao/APP-134-regra-lei-rouanet.png" alt="Regra da Lei Rouanet" width="640">

**Evento incentivado** ([HU-191](../planejamento/historias/EP16-incentivo-a-cultura/HU-191-evento-incentivado.md)). A aba **Incentivo** do painel do evento marca o evento com a regra, o número do projeto, o proponente e os patrocinadores (nome, CNPJ e valor investido). O evento guarda uma cópia da regra: mudar a regra depois não muda o evento. As marcas e o texto de crédito aparecem na página, na tela e no PDF do ingresso e no e-mail do ingresso; a classificação indicativa fica em destaque quando a regra exige. O checklist de publicação recomenda o número do projeto, as imagens das marcas e as sessões com capacidade, sem bloquear. Desmarcar depois de vendas pede confirmação, e tudo fica na auditoria.

<img src="../imagens/aplicacao/APP-136-apoio-cultural-na-pagina.png" alt="Apoio cultural na página do evento" width="640">

**Plano de distribuição por cotas** ([HU-192](../planejamento/historias/EP16-incentivo-a-cultura/HU-192-plano-de-distribuicao-por-cotas.md)). Na mesma aba, a meta de cada cota sai da capacidade das sessões (mínimo arredonda para cima, máximo para baixo), com o realizado por sessão e no total, o preço médio do inteiro, a meia de estudante, a parte de cada patrocinador na proporção do investimento e as sobras que podem ir para outra cota. Cortesias emitidas com uma cota gratuita contam para ela; uma **sessão exclusiva** conta inteira para a cota escolhida. Os avisos (fora da regra, perto do fim das vendas, preço popular sem ingresso) nunca bloqueiam a venda. `Baixar PDF` e `Baixar CSV` exportam o plano, com auditoria.

<img src="../imagens/aplicacao/APP-135-evento-incentivado-e-plano.png" alt="Aba Incentivo com o plano de distribuição" width="640">

**Cortesias para entidades** ([HU-193](../planejamento/historias/EP16-incentivo-a-cultura/HU-193-cortesias-para-entidades.md)). Em `Cadastros › Entidades`, a escola ou entidade tem nome, CNPJ (com a busca da produtora), tipo, responsável e contato. Na aba **Incentivo › Cortesias para entidades**, o lote escolhe a entidade, a sessão, a quantidade e a cota: os ingressos saem na hora, em um pedido sem cobrança, com os lugares reservados, e contam para a cota no plano. O link assinado leva a entidade aos ingressos e ao PDF, sem login, e o responsável pode preencher o nome de cada beneficiário. O lote mostra emitidos, resgatados e presentes; `Liberar sem uso` cancela os ingressos não usados e devolve os lugares, que podem ser redistribuídos para outra entidade na mesma cota. Tudo fica na auditoria, e os pedidos do lote não aparecem em Meus ingressos do produtor.

<img src="../imagens/aplicacao/APP-137-cortesias-para-entidades.png" alt="Cortesias para entidades" width="640">

<img src="../imagens/aplicacao/APP-138-lote-da-entidade.png" alt="Lote da entidade" width="640">

<img src="../imagens/aplicacao/APP-139-ingressos-da-entidade.png" alt="Ingressos da entidade pelo link" width="640">

**Ações formativas e lista de presença** ([HU-196](../planejamento/historias/EP16-incentivo-a-cultura/HU-196-acoes-formativas-e-lista-de-presenca.md)). Cada ação tem título, data, local, público, vagas e entidade parceira; a meta mínima sai da regra e da capacidade. A inscrição é gratuita por um link sem login, pelo painel ou por CSV. A presença é marcada no painel ou na lista impressa para assinar (PDF), não pelo leitor da portaria. A foto da ação fica privada e entra no relatório.

<img src="../imagens/aplicacao/APP-140-acao-formativa-e-presenca.png" alt="Ação formativa e lista de presença" width="640">

<img src="../imagens/aplicacao/APP-141-inscricao-na-acao.png" alt="Inscrição na ação formativa" width="640">

**Relatório de democratização de acesso** ([HU-195](../planejamento/historias/EP16-incentivo-a-cultura/HU-195-relatorio-de-democratizacao-de-acesso.md)). Por sessão e no total: cotas com meta, emitidos e presentes, meias, preço médio do inteiro e o que ficou fora da regra, com o motivo; os lotes por entidade; as medidas de acessibilidade e de ampliação de acesso, com foto privada; as ações formativas; e links para os borderôs. O prazo da prestação de contas sai do fim da última sessão mais os dias da regra, com avisos por e-mail (padrão 15 e 5 dias antes, modelo editável). `Baixar PDF` e `Baixar CSV` exportam o relatório.

<img src="../imagens/aplicacao/APP-142-relatorio-de-democratizacao.png" alt="Relatório de democratização de acesso" width="640">

### Cancelar e reembolsar

O comprador cancela pelo link `Cancelar ingresso` em Meus ingressos (ou `Cancelar o kit` em Meus kits) e escolhe os ingressos ([HU-063](../planejamento/historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)). A regra fica nas regras de venda: até 7 dias depois da compra (CDC art. 49) e até 48 horas antes da sessão, o cancelamento é feito na hora, com devolução do valor pago; fora disso, o pedido vai para a análise da produtora. Ingresso já usado ou de sessão que passou não aparece para cancelar. Kit: só inteiro e só sem nenhum uso dos cupons.

![Cancelar ingressos](../imagens/aplicacao/APP-78-cancelar-ingressos.png)

Antes de confirmar, a tela mostra se é na hora ou em análise, o valor e por onde ele volta. O motivo é opcional.

![Revisão do cancelamento](../imagens/aplicacao/APP-79-cancelar-revisao.png)

Cancelado, o ingresso deixa de valer na portaria, o lugar volta à venda e o uso do cupom volta se a venda de ingressos ainda estiver aberta. Pix: a devolução vai pela Cobranca-API (`PUT /pix/recebidos/{e2eid}/devolucao/{id}`), com o id gravado antes da chamada; se a resposta se perder, o worker consulta pelo mesmo id. O comprador recebe e-mail na análise, na recusa (com o motivo) e na conclusão.

![Meus ingressos com o ingresso cancelado](../imagens/aplicacao/APP-80-ingresso-cancelado.png)

**Financeiro › Reembolsos** ([HU-082](../planejamento/historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)): fila com origem, valor, meio, prazo do CDC e situação, abas Pendentes, Fazer no banco, Concluídos, Recusados e Todos, busca por pedido, nome ou e-mail. Administrador e Financeiro decidem; o Produtor só vê; a Portaria não entra.

![Reembolsos](../imagens/aplicacao/APP-81-reembolsos.png)

No pedido em análise, `Aprovar` cancela os ingressos e devolve o valor; `Recusar` exige o motivo, que vai para o comprador, e os ingressos seguem válidos. O histórico mostra cada passo.

![Reembolso em análise](../imagens/aplicacao/APP-82-reembolso-em-analise.png)

Cartão: a Cobranca-API ainda não faz estorno. O reembolso fica "Fazer no banco": a equipe estorna no portal do C6 e marca como concluído com o comprovante.

![Reembolso de cartão para fazer no banco](../imagens/aplicacao/APP-83-reembolso-cartao.png)

`Reembolso manual` busca o pedido pelo número, escolhe os ingressos e exige o motivo; sai aprovado.

![Reembolso manual](../imagens/aplicacao/APP-84-reembolso-manual.png)

<img src="../imagens/aplicacao/APP-85-celular-reembolsos.png" alt="Reembolsos no celular" width="220">

### Status, adiar e cancelar evento

`Mais ações › Status e histórico` no painel do evento ([HU-011](../planejamento/historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md)): o status atual, os botões das mudanças permitidas (Encerrar vendas, Reabrir vendas, Marcar como realizado) e o histórico com quem mudou e quando. Mudança fora da ordem é recusada (Realizado e Cancelado não mudam mais; Realizado só sem sessão futura) e cada uma vai para a auditoria. O beat marca o evento como Realizado 12 horas depois do início da última sessão. A página pública segue no ar com o aviso do status e sem compra.

![Status do evento](../imagens/aplicacao/APP-86-status-do-evento.png)

`Adiar evento` ([HU-017](../planejamento/historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md)) só vale para sessão com data divulgada e que ainda não aconteceu. Para cada sessão, a nova data e hora; o motivo, que vai no e-mail; o prazo para pedir reembolso (15, 30 ou 60 dias; 30 é o padrão) e a opção de estender a validade dos cupons que vencem antes da nova data. Antes de confirmar, a tela mostra quantos participantes, pedidos e titulares de kit serão avisados. Ingressos e cupons de kit continuam valendo; ninguém é remanejado nem reembolsado automaticamente. Até o prazo, quem cancelar em Meus ingressos recebe o reembolso integral na hora, mesmo fora dos 7 dias do CDC.

![Adiar evento](../imagens/aplicacao/APP-87-adiar-evento.png)

`Cancelar evento` ([HU-018](../planejamento/historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md)) mostra o que vai acontecer, com os números do evento, e pede o nome do evento digitado. As vendas de ingressos, kits e cupons fecham na hora; reservas e cobranças em aberto são canceladas na Cobranca-API. Depois, o worker reembolsa cada pedido pago (só os itens deste evento; Pix pela API, cartão na fila "Fazer no banco"), o kit só sem uso dos cupons, cancela os cupons e cortesias só deste evento e manda o e-mail "Evento cancelado". Só Administrador e Produtor cancelam.

![Cancelar evento](../imagens/aplicacao/APP-88-cancelar-evento.png)

Depois do cancelamento, a tela de status acompanha os reembolsos (reembolsados, Pix em andamento, cartão para fazer no banco e com falha), com `Reprocessar as falhas do Pix` e o link para a fila do Financeiro filtrada pelo evento.

![Evento cancelado com o acompanhamento dos reembolsos](../imagens/aplicacao/APP-89-evento-cancelado.png)

<img src="../imagens/aplicacao/APP-90-pagina-evento-cancelado.png" alt="Página do evento cancelado" width="420">

## Rotas

| Rota | Tela |
|---|---|
| `/entrar/`, `/sair/` | Entrar e sair (equipe e comprador) |
| `/painel/eventos/` | Meus eventos |
| `/painel/eventos/novo/` | Assistente, etapa 1 de um evento novo |
| `/painel/eventos/<id>/assistente/1/` a `4/` | Etapas Básico, Data e local, Ingresso e Revisar e publicar; `?revisao=1` abre a etapa para corrigir e voltar à revisão |
| `/painel/eventos/<id>/assistente/4/efeito/` | Quadro do efeito da publicação, atualizado pelo HTMX (só POST) |
| `/painel/eventos/<id>/assistente/4/cupom/` | Novo cupom de lançamento (`cupom/<id>/` edita) |
| `/painel/eventos/<id>/previa/` | Prévia, só para a equipe (`?modo=celular`) |
| `/painel/eventos/<id>/painel/` | Painel do evento publicado: vendas, indicadores e ocupação |
| `/painel/eventos/<id>/painel/vendas/` | Sessões e ingressos: abrir e fechar vendas com confirmação, ocupação e vendas por ingresso |
| `/painel/eventos/<id>/painel/participantes/` | Participantes, com busca, filtros, reenvio e `?exportar=csv` |
| `/painel/eventos/<id>/painel/cortesias/` | Cortesias via cupom: emitir, reenviar, pausar, retomar e cancelar |
| `/painel/cupons/` | Cupons: lista com busca e filtros (`?q=&evento=&status=&origem=`) |
| `/painel/cupons/novo/` e `/painel/cupons/<id>/` | Novo cupom (`?evento=<id>`) e editar |
| `/painel/cupons/<id>/acao/` | Pausar, retomar e duplicar (só POST) |
| `/painel/cupons/lotes/novo/` | Gerar cupons em massa (`?evento=<id>`) |
| `/painel/cupons/lotes/<id>/` | Lote: totais, códigos (`?q=&status=`), pausar e retomar (POST) e `?exportar=csv` |
| `/painel/configuracoes/equipe/` | Usuários: lista com `?q=&perfil=&situacao=` |
| `/painel/configuracoes/equipe/novo/` | Novo usuário (o endereço antigo `.../convidar/` leva para cá) |
| `/painel/configuracoes/equipe/<id>/` | Editar usuário: telefone, situação, perfis, permissões por espetáculo, histórico e senha |
| `/painel/configuracoes/equipe/<id>/liberar/` | Liberar espetáculo (janela compacta da lista; página sem JavaScript) |
| `/painel/configuracoes/equipe/<id>/desativar/` | Confirmar a desativação (janela da lista; página sem JavaScript) |
| `/acesso/<uid>/<token>/` | Criar a senha pelo link do cadastro (público, 7 dias) |
| `/convite/<token>/` | Link de convite antigo: só explica que não vale mais (410) |
| `/painel/eventos/<id>/painel/kits/` | Kits do evento: totais, filtros, pausar, retomar e duplicar; buscar cupom de kit e regerar (`?cupom=&regerar=1`) |
| `/painel/eventos/<id>/painel/kits/novo/` e `.../kits/<kit>/` | Novo kit e editar (com vendas, só o nome) |
| `/painel/eventos/<id>/painel/kits/<kit>/definir/<item>/` | Definir o desconto a definir |
| `/painel/eventos/<id>/painel/kits/<kit>/emitir/` | Emitir o kit sem cobrança |
| `/painel/eventos/<id>/painel/bordero/` | Borderô da sessão ou do evento todo (`?sessao=&formato=pdf|csv`) |
| `/painel/eventos/<id>/painel/portaria/` | Equipe da portaria do evento, entrada por sessão, ocorrências e o QR da tela de check-in |
| `/portaria/` | Check-in: eventos do operador (um só vai direto) |
| `/portaria/<id>/` | Confirmar a sessão de trabalho |
| `/portaria/<id>/ler/` | Ler o QR ou o código, meia-entrada |
| `/portaria/<id>/buscar/` | Busca manual na sessão |
| `/portaria/<id>/consultar/<chave>/` | Resultado de uma leitura após falha de conexão |
| `/portaria/<id>/teste/` | Teste do leitor, sem gravar |
| `/painel/eventos/<id>/publicado/` | Evento publicado ou agendado |
| `/e/<slug>/` | Página pública do evento publicado, com a compra quando as vendas estão abertas |
| `/` | Vitrine |
| `/criar-conta/`, `/conta/confirmar/<token>/` | Criar conta do comprador e confirmar o e-mail (link de 3 dias) |
| `/senha/` | Redefinir senha (link de 1 hora, uso único) |
| `/carrinho/` | Carrinho |
| `/pedido/<número>/participantes/`, `pagamento/`, `/pedido/<número>/` | Participantes, Pagamento e pedido confirmado |
| `/e/<slug>/kit/<kit>/comprar/` | Comprar o kit: quantidade e aceite das regras |
| `/pedido-kit/<número>/` e `.../situacao/` | Pagamento do kit (Pix), kit pago ou prazo vencido |
| `/meus-kits/` | Meus kits: cupons, usos, Usar cupom e Cancelar o kit |
| `/pedido/<número>/cancelar/` | Cancelar ingressos ou o kit (`?item=<id>` já marca o ingresso) |
| `/painel/financeiro/` | Recebimentos (`?evento=<id>&de=dd/mm/aaaa&ate=dd/mm/aaaa&aba=resultado\|kits&exportar=pedidos\|kits`) |
| `/painel/financeiro/reembolsos/` | Reembolsos: fila (`?f=pendentes\|banco\|concluidos\|recusados\|todos&origem=&q=&evento=<id>`) |
| `/painel/eventos/<id>/painel/situacao/` | Status e histórico do evento, mudanças de status e acompanhamento dos reembolsos do cancelamento |
| `/painel/eventos/<id>/painel/adiar/` | Adiar evento: preencher, revisar quem será avisado e confirmar |
| `/painel/eventos/<id>/painel/cancelar/` | Cancelar evento com o nome digitado |
| `/painel/eventos/<id>/painel/comunicacoes/` | E-mails automáticos do evento: criar, pausar, retomar e excluir |
| `/painel/eventos/<id>/painel/politica/` | Política do evento: padrão ou texto próprio, com versões (`?versao=<id>` mostra uma versão antiga) |
| `/painel/configuracoes/regras-de-venda/` | Regras de venda |
| `/painel/configuracoes/textos/` e `.../textos/<termos\|privacidade\|politica>/` | Políticas e textos: vigente, rascunho, prévia, publicar e histórico (`?versao=<id>`) |
| `/painel/cadastros/clientes/` | Clientes e pedidos (`?q=&pagina=`) |
| `/painel/cadastros/clientes/<id>/` | Ficha do cliente: revelar contato, reenviar ingresso ou cupons, corrigir nome (`?corrigir=<ingresso>`) |
| `/painel/cadastros/emails/` | Modelos de e-mail (POST `acao=novo` cria um personalizado) |
| `/painel/cadastros/emails/<id>/` | Editar modelo: salvar, pré-visualizar, enviar teste, restaurar texto padrão e excluir (personalizado) |
| `/painel/cadastros/emails/envios/` | Log de envios (`?q=&situacao=&modelo=&evento=&pagina=`) |
| `/termos/`, `/privacidade/` | Termos de Uso e Política de Privacidade vigentes |
| `/painel/financeiro/reembolsos/<id>/` | Reembolso: aprovar, recusar, concluir com comprovante, atualizar e tentar de novo (POST) |
| `/painel/financeiro/reembolsos/novo/` | Reembolso manual (`?pedido=<número>`) |
| `/meus-ingressos/` | Meus ingressos |
| `/ingresso/<código>/`, `/ingresso/<código>/pdf/` | Ingresso para entrada e PDF, do dono ou com o link assinado do e-mail (`?a=`) |
| `/pagamentos/aviso/pix/` | Evento de pagamento da Cobranca-API, com assinatura HMAC no cabeçalho `X-Signature: sha256=…` (no gateway, `EVENT_WEBHOOK_URL` aponta para cá) |
| `/saude/` | Situação da aplicação, para o monitoramento |
| `/suporte/` | Admin do Django, só para suporte técnico |

As telas funcionam sem JavaScript: cada botão envia o formulário com a sua ação. O HTMX já está incluído para as melhorias de interação.

O worker publica os eventos agendados a cada minuto (`eventos.tasks.publicar_agendados`, no beat) e, também a cada minuto, expira reservas e Pix vencidos, devolvendo lugares e usos de cupom (`pedidos.tasks.expirar_vencidos`). A emissão roda depois da confirmação (`pedidos.tasks.emitir_pedido`) e, a cada 5 minutos, `pedidos.tasks.retomar_emissoes` retoma emissões paradas e e-mails que falharam. O link do e-mail usa `SITE_URL`. Para rodar sem Redis em desenvolvimento, `CELERY_EAGER=1` faz as tarefas rodarem na hora. A busca do CEP usa `BRASILAPI_URL`, `VIACEP_URL` e `CEP_TIMEOUT` (padrão 4 s). A Cobranca-API é escolhida por `COBRANCA_API` (hoje só `simulada`) e o aviso do banco é validado com `COBRANCA_AVISO_SEGREDO`. A abertura das vendas por data é calculada na hora; a cada minuto, `eventos.tasks.abrir_vendas_agendadas` só registra a 1ª abertura da venda de ingressos e manda o aviso aos titulares de kit. A cada 5 minutos, `comunicacao.tasks.retomar_avisos` tenta de novo os avisos aos titulares que falharam ou ficaram pendentes, até 5 tentativas. A cada 6 horas, `financeiro.tasks.conciliar_ontem` confere o dia anterior com o banco (uma vez por dia basta; repetir não duplica). As imagens enviadas ficam em `MEDIA_ROOT`; em produção, o servidor web ou um armazenamento externo precisa servi-las (a definir no marco 2).

## Dados de exemplo

Em desenvolvimento (`DEBUG` ligado) e com o banco vazio, na pasta `app/`:

```bash
python manage.py migrate
```

```bash
python manage.py dados_demo
```

Cria a usuária Ana (Administradora, `ana@expressar.test` / `senha-demo-123`), os locais UNIFEMM (600 lugares) e Sede da Expressar (120) e quatro eventos: Festival Expressar 2026 em rascunho na etapa ⓸, com duas sessões, ingresso Inteira + Meia, três imagens e o cupom EXPR10-K7P2 (10%, só Inteira); Recital Infantil Expressar 2026 publicado, com ingresso gratuito e venda aberta; Mostra de Dança Contemporânea Expressar publicada, com duas sessões em março de 2027 na Sede, Inteira R$ 50,00 + Meia, cupom MOSTRA20 (20%, só Inteira) e venda de ingressos aberta; e Festival Expressar 2027, só com a etapa Básico. Também cria a conta de recebimento conectada (sandbox), a política padrão dos eventos e a compradora Maria (`maria@exemplo.test`, mesma senha, e-mail confirmado) e a Ana Clara (`anaclara@exemplo.test`, e-mail confirmado), participante que ganha um ingresso da Maria nos prints. As imagens são desenhadas pelo próprio comando (sem arte de terceiros). A equipe tem Eva e Bruno (Portaria), Paulo (Produtor), Fabiana (Financeiro), Caio (Bilheteria, com três vendas na porta da Mostra), Rafael (Produtor inativo), Marina (Financeiro e Portaria na Mostra, perfis somados) e o convite pendente de Carla, que abre em `/convite/convite-demo-carla/` (link fixo só nestes dados fictícios); todos com a mesma senha. Na fila de reembolsos ficam o pedido #48190 de Paula (Pix, comprado há 12 dias, em análise) e o #48155 de Igor (cartão em 3x, cancelado no prazo, para fazer no banco). O #48230 de Davi (cartão) tem um chargeback em contestação e o #48231 está pago no cartão; a conciliação tem uma conferência com duas divergências abertas. Os prints de cancelar evento cancelam a Mostra no fim da captura. As datas foram pensadas para 18/12/2026: rodado depois, o comando avança todas juntas, mantendo os intervalos, para as sessões não ficarem no passado.

Para a [rodada de validação com pessoas](../planejamento/validacao-com-pessoas.md), `preparar_validacao` parte desses dados e deixa o estado de cada sessão (Festival publicado com kit, equipe da entrada só na Mostra, e o que cada perfil pede), com e-mail e CPF fictícios por participante. `--recriar` apaga todo o banco antes; só roda com `DEBUG=True`:

```bash
python manage.py preparar_validacao --sessao comprador --recriar --participante P4
```

## Testes

Na pasta `app/`, com PostgreSQL:

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py test
```

| Arquivo | O que cobre |
|---|---|
| [`test_regras.py`](../../app/tests/test_regras.py) | Regras que o banco garante: restrições, baixa atômica do estoque, vários cupons num pedido, reserva do pedido, kits, limites do ingresso por sessão, máximo de meias e limite por pedido |
| [`test_pagamento.py`](../../app/tests/test_pagamento.py) | Confirmação × expiração, aviso de pagamento e criação do Pix, com disputa entre conexões ([HU-050](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), [HU-053](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md)) |
| [`test_eventos.py`](../../app/tests/test_eventos.py) | Perfis (com a página Acesso negado), Meus eventos, etapas Básico e Data e local (cenários da HU-015); revisão de UX de T02 e T03 (ordem dos campos, Mais opções e limite recolhido) |
| [`test_ingressos.py`](../../app/tests/test_ingressos.py) | Tipos de entrada iniciais, dinheiro em pt-BR, modelos e o que cada um carrega, validação e lista de ingressos, etapa Ingresso na tela (configurar agora ou depois, continuar salvando o formulário aberto, Mais opções aberto no erro) |
| [`test_datas.py`](../../app/tests/test_datas.py) | Formato único dd/mm/aaaa hh:mm: exibição no fuso do evento, leitura do formato brasileiro e do ISO, recusa de mm/dd e AM/PM, formato padrão do Django e nenhuma tela com campo nativo de data ou outro formato |
| [`test_compra.py`](../../app/tests/test_compra.py) | CPF, criar conta (CPF explicado no campo, novidades opcional, dados mantidos no erro), bloqueio do login, redefinir senha, tela de acesso com o evento e a quantidade, cupom guardado aplicado ao voltar, criar conta e recuperar senha voltando à compra, vitrine, carrinho do visitante e da conta, cupom por ingresso, reserva, participantes e política, voltar, expiração, Pix (QR, recusa, banco sem resposta, aviso assinado), pedido gratuito, compra confirmada com a situação real dos ingressos e Meus ingressos; Tenho um cupom no Pagamento: aplicar e remover atualizam o total e os usos, código inválido, usos confirmados no pagamento, bloqueado depois do Pix, cupom de 100% vira Confirmar ingresso, reserva vencida devolve os usos |
| [`test_emissao.py`](../../app/tests/test_emissao.py) | QR assinado (adulterado é recusado), emissão com PDF e um e-mail por participante, repetição sem duplicar, falha no e-mail e na emissão com retomada, fila fora do ar, pedido gratuito, tela Ingresso para entrada, link do e-mail e acesso de outra conta |
| [`test_evento_idealizado.py`](../../app/tests/test_evento_idealizado.py) | Evento só idealizado: usos de cupons disponíveis, e-mail "Data e local definidos" uma vez por titular (só com o evento publicado), "Venda de ingressos aberta" pelo botão e pela data (só a quem tem usos, uma vez), link com o cupom, retomada dos envios que falharam ou ficaram pendentes (até 5 tentativas), `Definir depois`, "Data e local a definir" na página, lista, revisão e vitrine |
| [`test_cobranca_api.py`](../../app/tests/test_cobranca_api.py) | Cliente real contra um gateway falso local: Pix, cancelamento, link do cartão (`POST /checkout` com parcelas fixas e `DELETE /checkout/{id}`), recusas e falhas temporárias, cadastro das credenciais (`POST /credenciais`), prioridade da conta sobre o ambiente |
| [`test_cartao.py`](../../app/tests/test_cartao.py) | Cartão pelo link do C6: parcelas sem juros e com acréscimo do contrato, cartão só com a venda ativa, link com as parcelas escolhidas e volta ao site, parcelas fora do máximo, troca de meio depois de timeout, aviso `checkout.atualizado` pelo id do link, link cancelado ao expirar, kit pago no cartão |
| [`test_cupons_gestao.py`](../../app/tests/test_cupons_gestao.py) | Cupons no painel: lista com filtros e permissões, criar com faixas, editar cupom usado com confirmação, faixas travadas, pausar, retomar e duplicar com auditoria; R$ por pedido dividido e um uso por pedido, mínimo e máximo de ingressos; lote em massa (códigos únicos de uso único, 10.000 códigos, validações, CSV com reservado e disponível, pausar e retomar o lote) |
| [`test_cifra.py`](../../app/tests/test_cifra.py) | Token `bapi_` cifrado no banco e lido em claro, vazio continua vazio, texto legado lido e recifrado pelo comando, troca de chave, chave inválida e o aviso da checagem de produção |
| [`test_revisao_ux_28.py`](../../app/tests/test_revisao_ux_28.py) | Revisão de UX de 28/12/2026: título limpo, confirmação de Desativar, último Administrador, Liberar nas duas funções com a escolha preservada, Minhas funções e Trocar área, menu da conta do comprador, menu lateral em grupos, Voltar a eventos, Seções do evento, Equipe e entradas, escopo dos atalhos do Financeiro e Revisar kit |
| [`test_equipe.py`](../../app/tests/test_equipe.py) e [`test_equipe_acesso.py`](../../app/tests/test_equipe_acesso.py) | Usuários: cadastro direto dos cinco perfis, abrangência Sistema sem escolher espetáculo, Portaria e Bilheteria só no espetáculo A (B fora da lista e recusado pelo endereço), último espetáculo desmarcado, Financeiro → Bilheteria → Financeiro, cadastro sem e-mail, conta de comprador preservada, link de convite antigo, reativação sem vínculo válido, revisão dos cadastros antigos |
| [`test_cupom_de_kit_na_compra.py`](../../app/tests/test_cupom_de_kit_na_compra.py) | Cupom de kit na compra (HU-165, D3): um cupom por ingresso escolhido no carrinho e no Pagamento, cenário de referência R$ 144,00 / R$ 160,00, remoção por ingresso sem reaplicação automática; dois cupons do kit no mesmo pedido, um por Inteira até os usos restantes, total e usos gastos; recusa na Meia |
| [`test_recebimentos.py`](../../app/tests/test_recebimentos.py) | Recebimentos: cartões, meio, tipo e pedido com CPF completo; reembolso concluído sai do valor pago; acréscimo do cartão no valor pago; pedido aguardando na lista; período e data inválida; CSV com CPF e auditoria; Produtor vê e Portaria não; caixa dos kits por data, público esperado e CSV |
| [`test_clientes.py`](../../app/tests/test_clientes.py) | Clientes e pedidos: busca por nome, e-mail, CPF, nº do pedido e participante com contato mascarado; ficha mascarada e Revelar contato na auditoria; reenviar ingresso com destinatário mascarado; corrigir nome com motivo e só até o check-in; Produtor sem reembolso e só com os seus eventos, Portaria não entra; cupons do kit na ficha e reenvio |
| [`test_bordero.py`](../../app/tests/test_bordero.py) | Borderô: válidos, meias, receita e resultado; reembolso concluído sai dos válidos e entra no fechamento; público pelo check-in e borderô final depois da sessão (CSV); PDF para assinar com auditoria; Financeiro entra, comprador não |
| [`test_regerar_cupom.py`](../../app/tests/test_regerar_cupom.py) | Regerar cupom de kit: busca com usos, titular mascarado e confirmação; regerar finaliza o antigo, cria o novo com os usos restantes, manda e-mail e audita, sem mudar os totais; sem motivo não regera; uso reservado que volta passa para o código novo e o antigo recusa; Meus kits com Substituído por; Financeiro só busca, esgotado sem botão |
| [`test_compra_para_varias_pessoas.py`](../../app/tests/test_compra_para_varias_pessoas.py) | Compra para várias pessoas: o João com 5 pessoas, cada uma recebe só o próprio ingresso; a Maria vê o dela só depois de confirmar o e-mail; e-mail em maiúsculas; portaria sem acento; e-mail corrigido muda o ingresso de conta; convite para entrar; nome curto, mesmo e-mail e mesma pessoa duas vezes; pedido por pessoa com envio, abertura e reenvio limitado; ingresso usado não aparece como Emitindo |
| [`test_corrigir_participante.py`](../../app/tests/test_corrigir_participante.py) | Corrigir dados: e-mail novo com QR igual, envio ao novo e link antigo sem acesso; ingresso passa para a conta do e-mail novo; só o nome reenvia ao mesmo e-mail; validações e Nada mudou; limite e prazo configuráveis (0 desliga); usado e pedido de outro comprador não corrigem |
| [`test_agenda_e_carteira.py`](../../app/tests/test_agenda_e_carteira.py) | Agenda e Carteira: e-mail com .ics (identificador, início e fim, 2 alarmes, link do ingresso, sem QR e CPF, linhas de até 75 octetos) e links; .ics público da sessão e botões nas telas; JWT do Google assinado com o mesmo QR; .pkpass com manifesto, assinatura PKCS#7 e o mesmo QR, aberto pelo link do e-mail; sem botões em ingresso cancelado ou sem credenciais; tela de configuração com chave cifrada, mantida em branco, conferência da chave da Apple, remover e só o Administrador. Adiamento e cancelamento com o .ics (em `test_situacao_evento.py`) |
| [`test_pix_automatico.py`](../../app/tests/test_pix_automatico.py) | Pix Automático do kit: parcelas iguais com ajuste na 1ª e fim de mês; opções até o máximo da conta e 7 dias antes da 1ª sessão; só no C6, ligado e com CPF; tela e QR da 1ª parcela; banco sem QR composto recusa; 1ª paga gera cupons e agenda as parcelas; agendamento 3 dias antes; parcela em atraso suspende cupons, e-mail e Pix avulso que libera; aviso divergente; autorização cancelada vira atraso no vencimento; pedido expirado e reembolso cancelam a recorrência e o reembolso fica no valor pago |
| [`test_desfazer_e_relatorio_checkin.py`](../../app/tests/test_desfazer_e_relatorio_checkin.py) | Desfazer entrada: só Administrador e Produtor; motivo obrigatório; ingresso volta a Disponível, histórico e auditoria; nova leitura valida de novo; link na ocorrência "Já utilizado" e busca; relatório com válidos, presentes, ausentes, comparecimento, pico, faixas, recusas à parte, sem modo de teste, e CSV |
| [`test_lote_produtor.py`](../../app/tests/test_lote_produtor.py) | Duplicar: copia locais, imagens, ingressos, e-mails e política, sem sessões nem cupons, oculto com código novo, auditoria; nome obrigatório; modelo com foto das configurações, nome único, criar evento e excluir; ingresso oculto: não aparece sem código, código errado explica, link libera e vale no carrinho, código único e gerado, compra direta recusada; desempenho: aguardando à parte, usos, pedidos, ingressos, receita e desconto pagos, tela, CSV e permissão |
| [`test_incentivo.py`](../../app/tests/test_incentivo.py) | Regras: Lei Rouanet pré-carregada com cotas e marcas, só o Administrador, nova regra com validação e auditoria, evento guarda a cópia; evento: marcar com patrocinadores, marcas e crédito na página, regra obrigatória e CNPJ inválido, pendências no checklist, crédito no e-mail do ingresso, desmarcar com vendas pede confirmação; plano: metas pela capacidade, patrocinadores proporcionais, cortesia com cota e sessão exclusiva contam, avisos, CSV e PDF com auditoria |
| [`test_incentivo_b.py`](../../app/tests/test_incentivo_b.py) | Entidades com CNPJ e auditoria; lote emite os ingressos, reserva lugares e conta para a cota, recusa sem lugares, link da entidade com nomes, liberar e redistribuir na mesma cota; relatório com partes, lotes e medidas, PDF e CSV, avisos de prazo aos 15 e 5 dias, sem repetir; ações com meta, inscrição por link e CSV, vagas e presença |
| [`test_bilheteria.py`](../../app/tests/test_bilheteria.py) | Perfil Bilheteria e 403 fora dele; venda em dinheiro com entrada feita e lugares; validações (quantidade, meio, meia, e-mail); sem lugares; e-mail com os ingressos; desfazer e o limite de 15 minutos; meios no Financeiro |
| [`test_chargeback.py`](../../app/tests/test_chargeback.py) | Registro bloqueia pedido, ingressos e cupons e avisa sem dados do comprador; ingresso usado continua usado; só cartão pago; validações; ganha restaura; perdida devolve lugares e estoque |
| [`test_conciliacao.py`](../../app/tests/test_conciliacao.py) | Bate sem divergência; pago no banco, não pago no banco, valor diferente, Pix sem pedido e falha de consulta; repetir não duplica e fecha a que voltou a bater; limite de 31 dias; tela, permissão e resolver; automática do dia anterior com e-mail |
| [`test_producao.py`](../../app/tests/test_producao.py) | Produção: Sentry só com DSN e sem dados pessoais; log de acesso sem IP e sem query string; Caddy serve só a mídia pública e todo campo de arquivo é público ou privado por decisão |
| [`test_emails.py`](../../app/tests/test_emails.py) | Modelos de e-mail: todos os do sistema na lista, Produtor entra e Portaria não; variável desconhecida recusada, prévia com exemplo, teste só para quem está logado e fora do log; salvar vale no próximo envio, Restaurar texto padrão e sistema não exclui; personalizado criar e excluir (não se estiver em uso); convite da equipe pelo modelo e no log. E-mails automáticos: dias antes um por ingresso, uma vez, e de novo se adiar; após a compra só para quem comprou depois; falha tentada de novo, pausar, não excluir com envios e validação; evento cancelado não envia. Aguardando pagamento com link e horário; Pix expirado uma vez e reserva sem Pix não avisa; usos do kit 7 e 1 dia antes do fim das vendas, uma vez cada |
| [`test_textos_e_regras.py`](../../app/tests/test_textos_e_regras.py) | Regras de venda: salvar audita só o que mudou e o ingresso novo herda o limite, arrependimento nunca menos que 7 dias, só o Administrador; textos: rascunho a partir da vigente, prévia, publicar com confirmação e a anterior substituída, política sem os 7 dias recusada, publicada não muda, descartar; /termos/ e /privacidade/ públicos e link no cadastro; política própria do evento na página e no aceite do pedido |
| [`test_reembolsos.py`](../../app/tests/test_reembolsos.py) | Cancelar e reembolsar: no prazo é na hora (Pix devolvido, lugar e estoque de volta, pedido parcial ou reembolsado), cartão fica Fazer no banco, fora dos 7 dias ou a menos de 48 h vai para análise, ingresso usado e sessão passada não cancelam, outro comprador não vê; fila com prazo CDC, aprovar, recusar com motivo e e-mail, concluir com comprovante, Produtor só vê e Portaria não entra; Pix com falha temporária consultado pelo mesmo id, recusa e Tentar de novo com id novo; manual exige motivo; uso do cupom volta só com a venda aberta; kit só sem uso |
| [`test_situacao_evento.py`](../../app/tests/test_situacao_evento.py) | Status: encerrar e reabrir vendas com histórico e auditoria, transição inválida recusada, Realizado só sem sessão futura e com confirmação, beat marca os passados, página pública sem compra. Adiar: revisão com as contagens sem gravar, datas mudadas, cupom estendido, e-mail a todos, validações e reembolso na hora no prazo do adiamento. Cancelar: prévia e nome errado, reserva aberta cancelada, Pix reembolsado, cartão na fila, Portaria sem acesso, evento realizado não cancela, kit só sem uso e cupons do evento cancelados |
| [`test_conta_recebimento.py`](../../app/tests/test_conta_recebimento.py) | Só Administrador, senha para salvar, obrigatórios, credenciais .crt + .key ou .pfx + senha, token sem segredo guardado, situações, teste de conexão, certificado vencido e a vencer, cartão só no C6, meios por venda, cálculo das parcelas da HU, link do checklist |
| [`test_pagina_evento.py`](../../app/tests/test_pagina_evento.py) | Formas de pagamento e parcelamento vindos da Conta de recebimento (só o maior número de parcelas), total preparado para o script, política, local com mapa e produtor na página e na prévia; Vendas até por sessão (janela por data, período do ingresso, sem fim ou fim depois da sessão não mostra); Fale com a produtora pelo WhatsApp (link com mensagem, número normalizado, sem número não aparece) |
| [`test_painel_evento.py`](../../app/tests/test_painel_evento.py) | Painel do evento: cabeçalho do painel sem a área do comprador, faixa de leitura rápida (disponíveis), aba Sessões e ingressos com confirmação antes de abrir ou fechar; vendidos, valor pago com reembolso, aguardando, cortesias e check-ins; vendas por dia, ocupação e vendas por ingresso; lista leva ao painel e rascunho volta ao assistente; fechar e abrir venda com auditoria, kit sem cadastro não abre; filtro por sessão |
| [`test_kits_tela.py`](../../app/tests/test_kits_tela.py) | Kits: revisar e salvar com dois cupons e o desconto máximo, validações, adicionar e remover cupom e ilimitado (0 ou vazio), sem modelos prontos, a definir só com ingressos fechados, resumo sem conta com cupom inválido, com vendas só o nome, pausar, retomar e duplicar com auditoria, à venda e esgotado; emitir sem cobrança com cupons, e-mail e auditoria, esgotado não emite, pagamento confirmado gera cupons uma vez, cupom de kit só na Inteira; definir desconto ativa cupons, avisa e libera a venda; Financeiro só vê, Portaria não entra |
| [`test_kits_compra.py`](../../app/tests/test_kits_compra.py) | Venda do kit: seção na página, esgotado, pausado e venda fechada; login e volta ao kit, resumo e aceite, e-mail não confirmado, quantidade acima do estoque, reserva separa o estoque, cancelar devolve, outro comprador não vê; Pix pago gera os cupons e o e-mail, Meus kits com Usar cupom só com a venda de ingressos aberta, Pix vencido devolve o kit, simular pagamento, pedido de kit fora da tela de ingressos, kit emitido em Meus kits |
| [`test_cortesias.py`](../../app/tests/test_cortesias.py) | Cortesias: cupom gratuito, único e nominal com e-mail e auditoria; nome e e-mail obrigatórios; falha no e-mail fica Não enviado e `Reenviar` resolve; só a conta convidada usa e paga R$ 0,00, e a lista mostra Usado com o pedido; pausar, retomar e cancelar com confirmação; usada não cancela; Financeiro só vê, Portaria não entra |
| [`test_portaria_equipe.py`](../../app/tests/test_portaria_equipe.py) | Portaria: só perfil Portaria entra na equipe, validade 24 h após a última sessão e que acompanha o término, revogar e readicionar com auditoria, evento encerrado não aceita equipe, só Administrador e Produtor; presença com válidos, presentes, faltam e recusas sem falha de conexão |
| [`test_checkin.py`](../../app/tests/test_checkin.py) | Check-in: confirmar a sessão antes, leitor pelo cookie, liberado e já utilizado (neste e em outro leitor), mesma chave devolve Entrada confirmada, recusas de outra sessão, cancelado e inválido nas ocorrências, código digitado, meia com documento conferido ou recusada, busca por nome e pedido só na sessão, revogado e expirado bloqueados, perfis, login da Portaria vai ao check-in, teste do leitor sem gravar |
| [`test_participantes.py`](../../app/tests/test_participantes.py) | Participantes: situação sem reservas nunca pagas e Presente pela portaria, origem pelo cupom, busca por nome, e-mail, pedido e CPF, filtro por tipo de entrada; CPF mascarado, reenvio com auditoria (cada clique um e-mail), aguardando não reenvia, CSV filtrado com auditoria, Financeiro só consulta e Portaria não entra |
| [`test_rascunho.py`](../../app/tests/test_rascunho.py) | Salvamento automático: cria o rascunho e depois atualiza o mesmo; sessão e ingresso novos voltam com o id e não duplicam; sessão incompleta e ingresso inválido não salvam; sem nome não salva, publicado não salva sozinho, hora e script na tela, rascunhos na lista com `Continuar rascunho` |
| [`test_publicacao.py`](../../app/tests/test_publicacao.py) | Imagens (recusa com motivo, máximo, capa e ordem), pendências por ação, efeito da publicação, publicar e agendar com o worker, janelas de venda (requisitos, por data, fechamento manual, auditoria), cupom de lançamento, telas da etapa 4 (Agora e Ao publicar, botão que diz o que faz), prévia e página pública |
| [`test_revisao.py`](../../app/tests/test_revisao.py) | Revisão profunda: valores absurdos recusados; reembolso × chargeback; membro com eventos restritos (financeiro, cupons, modelos, evento criado); bloqueio do login no suporte e na redefinição; ações forjadas sem erro 500; cupons com usos; cupom de lançamento na página; sessão passada e sessão com pedidos antigos; Fechar venda com período próprio; ingresso oculto duplicado; modelo com e-mail apagado; lote de entidade sem e-mail agendado; cota de preço única; CSV sem fórmula; limites; clique duplo em Continuar e em Pagar o kit; Refazer sem duplicar; Pix pago de pedido desistido; cupom com Pix gerado; horário no fuso do evento |
| [`test_base_homologacao.py`](../../app/tests/test_base_homologacao.py) | Base de teste da homologação: recusa na produção, com eventos ou e-mails repetidos; equipe com senha aleatória; Festival publicado com kit e venda aberta |
| [`test_preparar_validacao.py`](../../app/tests/test_preparar_validacao.py) | Validação com pessoas: só em desenvolvimento; não mistura com dados existentes; estado de cada sessão (sem a Marina, venda do Festival fechada, cartões e ingresso já usado da Portaria); CPF fictício válido; volta ao kit depois de confirmar o e-mail |
| [`test_experimentos_ux.py`](../../app/tests/test_experimentos_ux.py) | Experimentos UX-014 e UX-017: modos Câmera e Leitor da Portaria (foco no campo só no Leitor, escolha lembrada no aparelho); Escolher os ingressos do cupom no carrinho e no Pagamento, com o alcance e o total no resultado (exemplo da HU-165: 4 de 5 e R$ 144,00) |
| [`test_revisao_pr.py`](../../app/tests/test_revisao_pr.py) | Revisão do PR de 28/12/2026: hora da sessão no fuso do evento em Escolher os ingressos e no reenvio da ficha do cliente; Portaria liberada em Usuários antes de o evento ter sessão ganha o acesso quando a sessão existe; reenvio do evento novo com a mesma chave não duplica as imagens nem mexe em evento fora do rascunho |
| [`test_padrao_ms.py`](../../app/tests/test_padrao_ms.py) | Padrão de interface M&S (MS-UX): ajuda ⓘ acessível e escapada; Regras de venda, Produtora e Local sem comentários permanentes; sem termos internos para o operador; conta de recebimento aberta no cadastro, recolhida com resumo e teste primeiro quando conectada, aberta com erro; ingresso com selo Gratuito e campos condicionais; aviso de alcance total no cadastro de usuário; kit com selo Público, datas condicionais (as escondidas são descartadas) e kit com vendas em consulta; cupom com desconto adaptável e faixas recolhidas; Evento atual no menu; Perfil e segurança (nome e senha com a atual, auditoria); catálogo só para o Administrador; mensagem do kit com o período escolhido; venda do kit até a última sessão; resumo e prévia dos cupons ao digitar, sem gravar |
| [`test_inicio_perfil.py`](../../app/tests/test_inicio_perfil.py) | Tela inicial de cada perfil depois do login, Trocar área no site para a equipe, menu do Financeiro só com o que abre e Recebimentos com os links de Participantes e Borderô |

## Como atualizar os prints

Com o servidor rodando com `CELERY_EAGER=1` sobre um banco recém-criado com `dados_demo` (o script altera os dados):

```bash
node docs/aplicacao/capturar.js http://localhost:8000 /tmp/prints
```

```bash
python3 prototipo/capturas/otimizar.py /tmp/prints docs/imagens/aplicacao
```

As regras de tela (ajuda ⓘ, larguras, escolhas, ações e navegação) estão no [padrão de interface](padrao-de-interface.md), com o catálogo de componentes em `/painel/configuracoes/componentes/`.

<img src="../imagens/aplicacao/APP-149-catalogo-de-componentes.png" alt="Catálogo de componentes" width="640">

<img src="../imagens/aplicacao/APP-148-perfil-e-seguranca.png" alt="Perfil e segurança" width="640">

Os prints foram refeitos em 22/12/2026 com o padrão de formulários ([revisão de UX](../planejamento/revisao-ux.md#padrão-de-formulários--22122026)). O script ([`capturar.js`](capturar.js)) usa o Playwright em pt-BR e gera `APP-01` a `APP-67`, mais `APP-02-meus-eventos-filtros`, `APP-24-participantes-erro` e `APP-39-local-cep-nao-encontrado` (o `APP-39` consulta a BrasilAPI e precisa de rede); o segundo comando reduz os PNGs.
