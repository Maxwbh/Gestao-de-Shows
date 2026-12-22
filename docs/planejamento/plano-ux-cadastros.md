# Plano de UX e cadastros — situação por item

Plano recebido em 21/12/2026, sobre a revisão `f5d18e8` de `planejamento`. Uma linha por ID. Situação: **Atendido** (já existia ou foi feito, com evidência), **Parcial**, **Pendente**, **Bloqueado** (depende de decisão de negócio).

A classificação inicial dos lotes B a E veio da leitura do código e dos testes; cada item corrigido traz o teste novo. Telas no navegador foram conferidas nos itens marcados com "navegador".

Execução de referência: 708 testes. Depois do lote A: **718 testes, OK**. Depois das correções P0: **725 testes, OK**. Depois do lote B: **731 testes, OK**. Depois dos lotes C, D e E: **735 testes, OK** (PostgreSQL 16, suíte completa). Depois de refazer o lote A pela regra aprovada de usuários e perfis e de implementar a D3: **742 testes, OK**; com a D3 também no Pagamento: **743 testes, OK**. Testes antigos que supunham Produtor ou Financeiro restritos a eventos, operador sem vínculo vendo tudo ou convite foram reescritos para a regra nova.

## Lote A — Equipe e perfis

| ID | Perfil e tela | Situação | Mudança ou comportamento preservado | Evidência e teste | Pendência |
|---|---|---|---|---|---|
| A1 · P0 | Administrador · Configurações › Usuários › Novo usuário / Editar | **Atendido** (refeito em 22/12/2026 pela regra aprovada) | **Cadastro direto**, sem convite: conta, perfil e vínculos numa transação; "Usuário cadastrado". Link para criar a senha pelo mecanismo de redefinição (7 dias), sem bloquear o cadastro se o e-mail falhar; senhas existentes preservadas. E-mail de alguém da equipe leva à ficha; e-mail de comprador pede **Associar perfil à conta** e preserva compras. Abrangência pelo perfil, decidida no servidor: Administrador, Produtor e Financeiro = **Sistema** (vínculos enviados são descartados; seletor "Todos os eventos" removido); Portaria e Bilheteria exigem ≥1 espetáculo válido ("Selecione pelo menos um espetáculo."), e sem vínculo ficam sem acesso (listas, sessões e endereço direto). Troca sistema ↔ operacional com aviso, também sem JavaScript. Vínculo da Portaria sincronizado com a equipe da portaria do evento (HU-176). Convites e seus filtros saíram; links antigos respondem 410 sem acesso; histórico preservado. `manage.py revisar_equipe` (relatório; `--aplicar` corrige com auditoria) roda no deploy: limpa vínculos de perfis de sistema, deriva vínculos da Portaria, lista operadores sem vínculo, mantém suspensos, encerra convites pendentes sem ativar ninguém; último Administrador protegido. | `test_equipe` (CadastroDireto, ConvitesAntigos, Lista, Edicao, Revisao) e `test_equipe_acesso` (dois espetáculos A/B: perfis de sistema veem A e B; Portaria e Bilheteria só A, B recusado também por endereço direto; último espetáculo desmarcado; Financeiro → Bilheteria → Financeiro; cadastro sem e-mail; comprador preservado; link antigo). Navegador com e sem JavaScript, 1280 e 360 px, sem erro de JavaScript. Prints ADM-74 a 76 e APP-73 a 77 refeitos. | Validação com um administrador real. Rodar `revisar_equipe` na base de produção e decidir os operadores listados sem vínculo. |
| A2 · P1 | Administrador · Usuários (lista e ficha) | **Atendido** (refeito em 22/12/2026) | Lista com **Nome e e-mail**, **Perfil**, **Acesso** ("Sistema", o espetáculo ou "N espetáculos · Ver espetáculos"), **Situação** e **Editar**; busca e filtros de perfil e situação; "Sem espetáculo válido" para operador sem vínculo. Ficha com **Salvar alterações** junto dos dados, **Suspender/Reativar** numa área separada, histórico e último acesso sob demanda. Reativar operador revalida os vínculos. Volta à mesma busca e destaca a pessoa. Menu "Equipe" passou a "Usuários". | `test_equipe.Lista`, `Edicao`; navegador 360 px sem rolagem horizontal. | — |
| Padrão · menu | ADM e Produtor · painel no celular | **Atendido** | Botão **Menu · área atual** abre o menu sob demanda; Esc fecha e devolve o foco ao botão; a tarefa da página vem antes da navegação. Sem JavaScript, o menu vem depois do conteúdo. Desktop sem mudança. | Navegador 360 px e 1280 px. | — |
| Docs | Índice, manuais, FAQ, HUs | **Atendido** (22/12/2026) | Regra aprovada aplicada: cadastro direto e abrangência pelo perfil em HU-004, HU-005, `docs/aplicacao/README.md`, manuais (índice, Administrador, Portaria, Bilheteria, Cliente para D3) e FAQ. HU-165 com o cenário de referência da D3. PDFs regerados. | `docs/manuais/*.md`, HUs citadas. | Protótipo canvas `Configuracoes.dc.html` ainda mostra "Convidar pessoa" e "Todos os eventos": a aplicação e os manuais prevalecem. |

## Lote B — Cadastros e configurações

| ID | Situação | Mudança, evidência e pendência |
|---|---|---|
| B1 · P1 | **Atendido** | Reenviar ingresso e cupons pedem confirmação com pedido, sessão, participante e destinatário mascarado; nada sai antes de **Reenviar agora**. A ficha volta para a lista com a mesma pesquisa. Busca sem acento (nome do comprador e do participante). Correção bloqueada após a entrada e auditoria do motivo preservadas. Testes: `test_clientes` (reenvio, busca e volta). |
| B2 · P1 | **Atendido** | Ficha avisa cadastro rápido sem CEP/endereço. Mudar CEP, endereço, cidade, UF ou fuso com sessões futuras mostra as sessões afetadas e pede **Salvar mesmo assim**; fuso novo avisa que o horário mostrado muda e que não há aviso automático aos compradores. Teste: `test_locais.test_mudar_fuso_ou_endereco_mostra_as_sessoes_afetadas`, `test_cadastro_rapido_avisa_na_ficha`. |
| B3 · P1 | **Atendido** | CNPJ repetido (inclusive em entidade inativa) é recusado com o nome da entidade existente. Ativar e inativar explicam o efeito (sai das novas escolhas; lotes e relatórios ficam) e vão para a auditoria com antes e depois. Teste: `test_incentivo_b.test_cadastro_com_busca_do_cnpj`. |
| B4 · P1 | **Atendido** | Restaurar texto padrão e Excluir modelo pedem confirmação, dizem o que se perde e mantêm o texto digitado. Selo Padrão/Editado/Inativo. Variável inválida apontada com o lugar (assunto ou linha), inclusive `{Nome}` e `{ evento }`. Falha do servidor no e-mail de teste explicada, com o texto preservado. Testes: `test_emails` (4 casos). |
| B5 · P1 | **Atendido** | Grupos Identificação, Contato com o público, Endereço e Na internet; selo **Público** nos campos da página do evento; prévia "Como aparece na página do evento"; aviso para usar e-mail de atendimento. Digitação manual na falha da consulta preservada. Teste: `test_produtora.test_grupos_publico_e_previa`. |
| B6 · P0 | **Atendido** | Resumo do que está salvo: ambiente (Sandbox avisa que não recebe dinheiro de verdade), banco, situação, certificado e último teste, em qualquer estado. **Próximo passo** conforme a situação e o erro (credencial recusada, certificado vencido, API fora do ar, teste com mais de 30 dias). Testar conexão em formulário próprio, sobre os dados salvos, com aviso de mudanças não salvas. Credenciais protegidas e volta a "Não testada" preservadas. Teste: `test_conta_recebimento.test_resumo_proximo_passo_e_teste_em_formulario_proprio`; navegador 1280 px. |
| B7 · P1 | **Bloqueado (decisão)** | Reembolso, arrependimento e correção leem a regra atual, não a do pedido, mas a tela diz "valem para os pedidos novos". Congelar por pedido muda prazo e política comercial. |
| B8 · P1 | Parcial | Feito: versão da política aceita na ficha do cliente; **Histórico da regra** de incentivo (quem, quando, campos mudados); certificado Apple vencido deixa de contar como pronto, tira o botão e avisa na tela. Pendente: rascunho da regra de incentivo (pede versão da regra no modelo; os eventos já guardam a cópia da regra, então a edição não muda evento marcado). Testes: `test_clientes.test_ficha_mostra_a_versao_da_politica_aceita`, `test_incentivo`, `test_agenda_e_carteira.test_certificado_apple_vencido_tira_o_botao_e_avisa`. |

## Lote C — Produção e vendas

| ID | Situação | Mudança, evidência e pendência |
|---|---|---|
| C1 · P0 | **Atendido** | Chave por formulário de evento novo: o reenvio (resposta perdida, "Tentar novamente", duplo envio sem JavaScript) retoma o mesmo rascunho com o texto mais novo; envios simultâneos esperam um pelo outro (trava no banco). A criação passa a ir para a auditoria. Teste: `test_rascunho.test_resposta_perdida_ou_duplo_envio_nao_cria_outro_evento`. |
| C2 · P1 | Atendido | Já existia; conferido no código e nos testes atuais, sem mudança. |
| C3 · P0 | Atendido | Já existia; conferido no código e nos testes atuais, sem mudança. |
| C4 · P1 | Atendido | Já existia; conferido no código e nos testes atuais, sem mudança. |
| C5 · P1 | **Atendido** | Exportar CSV diz quantos participantes e o alcance (uma sessão ou todas, com ou sem filtros) e lembra que o CPF sai mascarado e que a exportação fica na auditoria. Seletor de sessão mostra **em reserva** (carrinho e Pix em aberto) separado de vendidos. Testes: `test_participantes.test_csv_com_filtro_e_auditoria`, `test_painel_evento` (reserva). |
| C6 · P0 | **Atendido** | Adiar trava o evento e as sessões e confere as datas dentro da transação: a segunda confirmação é recusada ("já foi registrado") sem outro e-mail nem nova extensão de cupons. Cancelar já era protegido. Teste: `test_situacao_evento.test_segunda_confirmacao_do_mesmo_adiamento_nao_repete_efeitos`. |

## Lote D — Comprador e checkout

| ID | Situação | Mudança, evidência e pendência |
|---|---|---|
| D1 · P1 | **Atendido** | Escolha de sessão mostra local e cidade quando o evento tem mais de um local. Vitrine mostra "A partir de R$ X" ou "Gratuito" e **Últimos ingressos**/**Esgotado** só com a venda de ingressos aberta; antes, diz quando abre. Testes: `test_compra.test_cartao_mostra_preco_e_disponibilidade`, `test_sessoes_em_locais_diferentes_mostram_o_local`. |
| D2 · P0 | Atendido | Já existia; conferido no código e nos testes atuais, sem mudança. |
| D3 · P0 | **Atendido** (decisão do usuário, 22/12/2026) | Um cupom por ingresso, conforme HU-165: **Cupom neste ingresso** / **Usar CÓDIGO neste ingresso** em cada ingresso e **Aplicar a todos os ingressos elegíveis** no resumo; o mesmo código em vários ingressos até o saldo; **Remover desconto deste ingresso** (o ingresso não recebe o código de novo automaticamente) e **Remover do pedido**; total, economia, saldo de usos e "N de M ingressos com desconto" atualizados. Cenário de referência: 5 × R$ 80,00 → R$ 400,00, desconto R$ 256,00, **R$ 144,00 e 4 de 5**; tirando o 4º, **R$ 160,00 e 3 de 5**. Testes: `test_cupom_de_kit_na_compra.test_cenario_de_referencia_um_cupom_por_ingresso`, `test_dois_cupons_no_mesmo_ingresso_e_remover_do_pedido`. Etapa Pagamento com os mesmos controles por ingresso (22/12/2026); a marca "sem cupom" acompanha o ingresso do carrinho ao pedido e de volta. Teste: `test_compra.test_escolher_o_ingresso_do_cupom_no_pagamento`. |
| D4 · P1 | **Atendido** | Teste do erro no 2º participante: resumo com link ao campo, `aria-describedby`, dados dos outros mantidos e pedido continua reservado. Teste: `test_compra_para_varias_pessoas.test_erro_no_segundo_participante_aponta_e_mantem_os_outros`. |
| D5 · P0 | Atendido | Já existia; conferido no código e nos testes atuais, sem mudança. |
| D6 · P1 | **Atendido** | **Comprovante do pagamento** na tela do pedido: número, subtotal e desconto (se houve), total, meio com parcelas, acréscimo e valor cobrado no cartão parcelado, data e hora do pagamento. Teste: `test_compra_para_varias_pessoas.test_envio_abertura_e_reenvio`. |

## Lote E — Financeiro, portaria e bilheteria

| ID | Situação | Mudança, evidência e pendência |
|---|---|---|
| E1 · P0 | **Atendido** | Abas de reembolso contam no mesmo recorte da lista (eventos permitidos, evento, origem, busca). Recebimentos filtra a lista e o CSV por situação, o botão diz quantos pedidos exporta e a auditoria registra o filtro; a tela diz que o borderô é por sessão. Decisão separada por perfil preservada. Testes: `test_reembolsos.test_contagens_no_mesmo_recorte_da_lista`, `test_recebimentos.test_aguardando_pagamento_aparece_na_lista`. |
| E2 · P1 | **Atendido** | Chargebacks: motivo e próxima ação na lista, com dias em aberto. Conciliação: cada divergência diz a origem (período e quem rodou, ou automática) e o meio da cobrança. Testes: `test_chargeback.test_registra_bloqueia_e_avisa`, `test_conciliacao.test_tela_resolver_e_permissao`. |
| E3 · P0 | **Atendido** | Teste com duas conexões reais ao PostgreSQL: dois aparelhos leem o mesmo QR; o segundo espera o índice único e recebe "Já utilizado"; fica uma entrada. Teste: `test_checkin.LeituraSimultanea`. |
| E4 · P0 | **Atendido** | Chave por formulário gravada na entrada (única no banco): repetir o envio devolve a mesma venda com aviso. Botão "Registrando…" bloqueia o segundo clique. Total a receber ao vivo, troco do dinheiro (não gravado), texto explícito de que registrar libera a entrada, **Suas vendas aqui** por operador. Testes: `test_bilheteria.PlanoUxBilheteria` (3); navegador 390 px com duplo clique real. |

## Decisões de negócio pendentes

1. ~~D3~~ — decidido em 22/12/2026: um cupom por ingresso, à escolha do comprador (HU-165).
2. **B7** — congelar no pedido as regras de arrependimento, reembolso e correção vigentes na compra.

## Validação com pessoas

**Pendente.** A rodada com 3 a 5 produtores, um administrador, compradores e a equipe de entrada ainda não ocorreu. Os itens acima foram verificados por testes automatizados e no navegador com dados fictícios, não por uso real.
