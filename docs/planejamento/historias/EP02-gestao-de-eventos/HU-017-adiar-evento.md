# HU-017 — Adiar evento · M · SY/NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** alterar a data de um evento com vendas, **para** remarcá-lo comunicando os compradores.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Adiar evento` no painel, só para sessões com data divulgada e futuras. Nova data e hora por sessão, motivo (vai no e-mail), prazo para pedir reembolso (15, 30 ou 60 dias; 30 padrão) e opção de estender a validade dos cupons que vencem antes da nova data. A revisão mostra quantos participantes, pedidos e titulares de kit serão avisados antes de `Adiar e avisar`. Ingressos e cupons de kit seguem valendo; até o prazo, o cancelamento em Meus ingressos é na hora com reembolso integral. Auditado.

<a href="../../../imagens/aplicacao/APP-87-adiar-evento.png"><img src="../../../imagens/aplicacao/APP-87-adiar-evento.png" alt="Adiar evento" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** E05 Adiar evento

<a href="../../../imagens/prototipo/E05.png"><img src="../../../imagens/prototipo/E05.png" alt="E05 · Adiar evento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): E05 Adiar ou cancelar

<a href="../../../imagens/prototipo-administracao/E05.png"><img src="../../../imagens/prototipo-administracao/E05.png" alt="E05 · Adiar ou cancelar (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só vale para sessão com data já divulgada. Informar a data e o local pela primeira vez, num evento só idealizado, não é adiamento ([HU-015](HU-015-multiplas-sessoes.md)) (usuário, 10/12/2026).
- Informar nova data e horário, motivo (vai no e-mail) e prazo para pedir reembolso (padrão 30 dias, conforme a política do evento, [HU-172](../EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md)).
- Antes de confirmar, a tela mostra quantos participantes e pedidos serão avisados.
- Todos os participantes recebem o modelo de e-mail "Evento adiado" ([HU-173](../EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md)) com a nova data e o link de reembolso.
- Ingressos emitidos e cupons de kit continuam válidos para a nova data; validades de cupom que terminariam antes da nova data são estendidas na mesma proporção, se o produtor marcar a opção.
- Ao salvar a nova data, vale o aviso de alterações depois de vendas ([HU-015](HU-015-multiplas-sessoes.md)). O sistema não remaneja nem reembolsa sozinho; o administrador trata os casos fora do sistema.
- Fica na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
