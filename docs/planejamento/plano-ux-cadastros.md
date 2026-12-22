# Plano de UX e cadastros — situação por item

Plano recebido em 21/12/2026, sobre a revisão `f5d18e8` de `planejamento`. Uma linha por ID. Situação: **Atendido** (já existia ou foi feito, com evidência), **Parcial**, **Pendente**, **Bloqueado** (depende de decisão de negócio).

A classificação inicial dos lotes B a E veio da leitura do código e dos testes; cada item corrigido traz o teste novo. Telas no navegador foram conferidas nos itens marcados com "navegador".

Execução de referência: 708 testes. Depois do lote A: **718 testes, OK**. Depois das correções P0: **725 testes, OK** (PostgreSQL 16, suíte completa).

## Lote A — Equipe e perfis

| ID | Perfil e tela | Situação | Mudança ou comportamento preservado | Evidência e teste | Pendência |
|---|---|---|---|---|---|
| A1 · P0 | Administrador · Configurações › Equipe › Convidar / Editar acesso | **Atendido** | Perfis com a descrição curta do plano e a tela inicial (Comprador fora). Convite começa sem perfil e sem eventos. **Todos os eventos** é escolha explícita; Portaria exige evento específico, sem a opção Todos. Envio sem evento para no navegador com "Escolha pelo menos um evento" e é recusado no servidor (vazio nunca vira "todos"). Resumo "Nome · Perfil · Eventos" (mais de 3 eventos: "N eventos") antes de confirmar, no servidor e ao vivo. Resumo de erros no topo com link para cada campo; a seleção é preservada. Edição inválida mantém o acesso anterior. Vínculo com evento cancelado aparece como aviso. Portaria antiga sem eventos é avisada (hoje vê todos). Reativação mostra o acesso salvo que volta a valer e avisa mudanças não salvas (o primeiro clique avisa). Último Administrador, suspensão com histórico e convites expirados, cancelados e reenviados preservados. Bases de demonstração e de homologação agora criam a Portaria com eventos específicos. | `test_equipe.PlanoUxEquipe` (8 testes), `EscolhaDeAcesso`, `Membros`; `test_base_homologacao`. Navegador: com e sem JavaScript, 1280 e 360 px, sem erro de JavaScript. Prints ADM-74, ADM-75. | Validação com um administrador real (convite restrito e reativação). |
| A2 · P1 | Administrador · Equipe (lista e ficha) | **Atendido** | Ação conforme a situação: **Editar acesso**, **Reenviar convite** / Cancelar convite, **Revisar e reativar**. E-mail já cadastrado leva à pessoa ou ao convite. Filtro de eventos por nome (sem acento), contagem de selecionados inclusive fora da busca, **Limpar busca** ≠ **Desmarcar eventos**, **Ver selecionados**. Depois de salvar, volta à mesma busca (guardada na sessão, não em links) e destaca a pessoa; se o filtro passou a escondê-la, um aviso mostra a situação nova. No celular, cartões com nome, perfil, eventos, situação e ação. | `test_a2_*` (3 testes). Navegador 360 px: sem rolagem horizontal. Print ADM-76. | — |
| Padrão · menu | ADM e Produtor · painel no celular | **Atendido** | Botão **Menu · área atual** abre o menu sob demanda; Esc fecha e devolve o foco ao botão; a tarefa da página vem antes da navegação. Sem JavaScript, o menu vem depois do conteúdo. Desktop sem mudança. | Navegador 360 px e 1280 px. | — |
| Docs | Índice, manual ADM, FAQ | **Atendido** | Corrigida a orientação antiga "sem eventos marcados, ela vê todos". Explicada a escolha explícita e a exceção da Portaria. PDFs do índice, do Administrador e da FAQ regerados. | `docs/manuais/README.md`, `administrador.md`, `faq.md`. | — |

## Lote B — Cadastros e configurações

| ID | Situação | Lacuna encontrada (resumo) |
|---|---|---|
| B1 · P1 | Parcial | Reenviar age sem confirmar pedido, sessão e destinatário mascarado; voltar da ficha perde a pesquisa; busca diferencia acento. Correção bloqueada após a entrada e auditoria do motivo: atendidos. |
| B2 · P1 | Parcial | Aviso de cadastro rápido incompleto só na lista; alteração de endereço/fuso não mostra sessões afetadas. 520 de 600 lugares e inativação preservando vínculos: atendidos. |
| B3 · P1 | Parcial | CNPJ duplicado não é verificado (nem entre inativas); mudança de situação sem explicação nem auditoria. Busca sem acento, responsável e CNPJ formatado: atendidos. |
| B4 · P1 | Parcial | **Restaurar texto padrão e Excluir modelo sem confirmação** (perda de texto); variável inválida não aponta o trecho e `{Nome}` passa. |
| B5 · P1 | Parcial | Sem grupos de identificação e contato público, sem indicação do que vai para a página do evento e sem prévia. Digitação manual na falha da consulta: atendida. |
| B6 · P0 | **Atendido** | Resumo do que está salvo: ambiente (Sandbox avisa que não recebe dinheiro de verdade), banco, situação, certificado e último teste, em qualquer estado. **Próximo passo** conforme a situação e o erro (credencial recusada, certificado vencido, API fora do ar, teste com mais de 30 dias). Testar conexão em formulário próprio, sobre os dados salvos, com aviso de mudanças não salvas. Credenciais protegidas e volta a "Não testada" preservadas. Teste: `test_conta_recebimento.test_resumo_proximo_passo_e_teste_em_formulario_proprio`; navegador 1280 px. |
| B7 · P1 | **Bloqueado (decisão)** | Reembolso, arrependimento e correção leem a regra atual, não a do pedido, mas a tela diz "valem para os pedidos novos". Congelar por pedido muda prazo e política comercial. |
| B8 · P1 | Parcial | Versão aceita só no banco; regra de incentivo sem rascunho e histórico; certificado Apple vencido ainda conta como pronto. |

## Lote C — Produção e vendas

| ID | Situação | Lacuna encontrada (resumo) |
|---|---|---|
| C1 · P0 | **Atendido** | Chave por formulário de evento novo: o reenvio (resposta perdida, "Tentar novamente", duplo envio sem JavaScript) retoma o mesmo rascunho com o texto mais novo; envios simultâneos esperam um pelo outro (trava no banco). A criação passa a ir para a auditoria. Teste: `test_rascunho.test_resposta_perdida_ou_duplo_envio_nao_cria_outro_evento`. |
| C2 · P1 | Atendido | — |
| C3 · P0 | Atendido | — |
| C4 · P1 | Atendido | — |
| C5 · P1 | Parcial | Exportar CSV não diz o alcance; Reservados sem número próprio. |
| C6 · P0 | **Atendido** | Adiar trava o evento e as sessões e confere as datas dentro da transação: a segunda confirmação é recusada ("já foi registrado") sem outro e-mail nem nova extensão de cupons. Cancelar já era protegido. Teste: `test_situacao_evento.test_segunda_confirmacao_do_mesmo_adiamento_nao_repete_efeitos`. |

## Lote D — Comprador e checkout

| ID | Situação | Lacuna encontrada (resumo) |
|---|---|---|
| D1 · P1 | Parcial | Escolha de sessão sem o local quando há locais diferentes; vitrine sem preço e disponibilidade. |
| D2 · P0 | Atendido | — |
| D3 · P0 | **Bloqueado (decisão)** | Regra vigente (HU-165): cada código cobre as Inteiras até os usos restantes. No exemplo do plano dá **R$ 128,00 e 5 de 5** (teste `test_dois_cupons_do_kit_no_mesmo_pedido`), não R$ 144,00 e 4 de 5; e não existe remover o desconto de um único ingresso. Mudar altera preço. Meia recusada e "N de M" já existem. |
| D4 · P1 | Atendido | Falta só um teste do erro no 2º participante. |
| D5 · P0 | Atendido | — |
| D6 · P1 | Atendido | Sem comprovante detalhado (meio, data, parcelas). |

## Lote E — Financeiro, portaria e bilheteria

| ID | Situação | Lacuna encontrada (resumo) |
|---|---|---|
| E1 · P0 | **Atendido** | Abas de reembolso contam no mesmo recorte da lista (eventos permitidos, evento, origem, busca). Recebimentos filtra a lista e o CSV por situação, o botão diz quantos pedidos exporta e a auditoria registra o filtro; a tela diz que o borderô é por sessão. Decisão separada por perfil preservada. Testes: `test_reembolsos.test_contagens_no_mesmo_recorte_da_lista`, `test_recebimentos.test_aguardando_pagamento_aparece_na_lista`. |
| E2 · P1 | Parcial | Chargebacks sem motivo e ação pendente na lista; conciliação sem origem e responsável. |
| E3 · P0 | Atendido | Falta um teste de concorrência real (a unicidade está no banco). |
| E4 · P0 | **Atendido** | Chave por formulário gravada na entrada (única no banco): repetir o envio devolve a mesma venda com aviso. Botão "Registrando…" bloqueia o segundo clique. Total a receber ao vivo, troco do dinheiro (não gravado), texto explícito de que registrar libera a entrada, **Suas vendas aqui** por operador. Testes: `test_bilheteria.PlanoUxBilheteria` (3); navegador 390 px com duplo clique real. |

## Decisões de negócio pendentes

1. **D3** — cupom de kit: manter "cobre as Inteiras até os usos restantes" ou passar a "um código por ingresso escolhido", com remoção por ingresso.
2. **B7** — congelar no pedido as regras de arrependimento, reembolso e correção vigentes na compra.

## Validação com pessoas

**Pendente.** A rodada com 3 a 5 produtores, um administrador, compradores e a equipe de entrada ainda não ocorreu. Os itens acima foram verificados por testes automatizados e no navegador com dados fictícios, não por uso real.
