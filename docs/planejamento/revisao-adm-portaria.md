# Revisão das histórias · Administração da portaria

O operador valida ingressos; o responsável pela portaria prepara a equipe, acompanha a entrada e resolve ocorrências. A [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md) prevê perfis fixos no MVP. A sugestão é atribuir a supervisão ao Administrador ou Produtor autorizado no evento, com ações específicas de portaria. Criar um perfil exclusivo depende de decisão de produto.

| Momento | HUs | Lacuna | Critério de aceite proposto |
|---|---|---|---|
| Preparação | [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md), [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | Há atribuição por evento; falta detalhar como selecionar e confirmar a sessão de trabalho. | O responsável vê evento, sessão, operadores ativos e revogados. O operador confirma a sessão; trocar de sessão exige nova seleção explícita. Revogar acesso bloqueia a próxima requisição, inclusive com a tela já aberta. |
| Ensaio | [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | Há ingresso de teste, mas falta distinguir ensaio de operação. | O modo de teste fica identificado e simula válido, usado, sessão errada e meia-entrada. O teste não altera presença nem relatórios reais. |
| Entrada por QR | [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md) | A recusa por outra sessão já está prevista; falta detalhar disputa entre dispositivos. | Duas leituras simultâneas geram uma entrada. A segunda retorna “Já utilizado” e a hora do primeiro uso. Em caso de timeout, consultar o resultado antes de autorizar nova entrada. |
| Busca manual e meia | [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md), [HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md) | O protótipo registra a presença pela ação de busca manual; é preciso conferir se passa pelas mesmas regras do QR. | Mostrar nome, sessão, modalidade e situação antes de confirmar. Aplicar as mesmas regras de sessão e duplicidade. Solicitar a conferência da meia antes do registro. Mascarar CPF nos resultados e registrar operador, horário e origem da validação, sem anexar documento. |
| Supervisão | [HU-075](historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md), [HU-103](historias/EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md) | Painel em tempo real e relatório estão como Should. | Separar emitidos aptos, presentes e ainda não registrados por sessão. Exibir horário da atualização e separar tentativas recusadas de participantes presentes. Portões ficam para a Release 2. |
| Correção | [HU-077](historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md), [HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md) | A história prevê desfazer, mas não define o contexto nem os efeitos. | Mostrar a entrada original, exigir motivo e confirmar com permissão de supervisão. Registrar a reversão sem apagar o histórico. Refletir a correção na contagem e reavaliar a validade do ingresso antes de uma nova entrada. |
| Contingência e encerramento | [HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md), [HU-103](historias/EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md), [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | O check-in offline é evolução. Falta descrever a falha de conexão na operação online. | Exibir “Sem conexão · entrada não confirmada” e orientar o procedimento aprovado. No encerramento, conferir totais por sessão, registrar ocorrências e aplicar a expiração do acesso 24 h após o fim do evento. |

## Decidido (04/12/2026)

1. **Aplicado nas HUs:** os critérios propostos acima estão nas [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md), 070, 071, 072, 074, 075, 077, 103 e 176.
2. **Contagem básica por sessão no MVP:** [HU-075](historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md) passa a M só com válidos, presentes, ainda não entraram, recusas à parte e hora da atualização. Portões e painel completo seguem na Release 2.
3. **Supervisão:** o responsável pela portaria é o Administrador ou o Produtor do evento; não há perfil próprio de supervisor no MVP ([HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)).
4. **Desfazer check-in ([HU-077](historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md)):** fica fora do MVP; os critérios orientam a Release 2.
5. **Um ingresso, uma entrada:** a entrada é registrada pelo par ingresso + leitor. Leituras simultâneas em leitores diferentes: só a primeira vale e o outro leitor vê "Já utilizado" com hora e leitor; nova leitura no mesmo leitor é recusada em vermelho ("Já utilizado neste leitor"); só a consulta do resultado depois de falha de conexão mostra "Entrada confirmada" ([HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md)).
6. **Perfis do MVP:** Administrador, Produtor, Financeiro e Portaria; o perfil Marketing sai do MVP ([HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)).
7. **Falha de conexão:** o MVP segue online; "Sem conexão · entrada não confirmada" e a consulta do resultado antes de repetir estão na [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md). O check-in offline ficou para a versão futura (21/12/2026, [HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md)).

## Menu

| Perfil | Ações principais |
|---|---|
| Operador | **Ler QR** e **Buscar ingresso**, com evento e sessão sempre visíveis. |
| Responsável pela portaria | **Visão geral**, **Equipe** e **Ocorrências**, com atalho para **Testar leitor** antes do evento. Consulta e correção dependem da permissão atribuída. |

## Cenários para homologação

1. No Expressar, abrir a sessão de sábado e tentar usar um ingresso de domingo. Exibir recusa por sessão e manter a presença das duas sessões inalterada.
2. Ler o mesmo ingresso em dois aparelhos, incluindo um teste que combine QR e busca manual. Confirmar uma única entrada.
3. Encontrar um ingresso de meia-entrada pela busca e confirmar que a presença só muda após conferência.
4. Revogar um operador com a tela aberta e testar uma nova leitura. Validar também o vencimento automático de acesso.
5. Simular queda de rede durante o registro e consultar o resultado antes de repetir.
6. Na Release 2, quando a [HU-077](historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md) for implementada, reverter uma entrada com motivo e verificar o log, a contagem e a revalidação do ingresso.

A preparação da equipe, a leitura, a busca manual, a conferência de meia e a contagem básica por sessão integram o MVP. Painel completo, reversão, relatórios avançados e sincronização offline seguem na Release 2.

Revisão baseada nas [HUs](historias/README.md) e no [protótipo P01–P03](../../prototipo/canvas/Portaria.dc.html). Os cenários acima são critérios propostos para homologação funcional.
