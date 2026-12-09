# HU-066 — Exportar/excluir meus dados · M · NV (LGPD)

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** usuário, **quero** baixar meus dados e solicitar exclusão da conta, **para** exercer meus direitos pela LGPD.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): A04 Clientes e pedidos · S08 Auditoria e privacidade

<a href="../../../assets/telas/adm/A04.png"><img src="../../../assets/telas/adm/A04.png" alt="A04 · Clientes e pedidos (administracao.html)" width="720"></a>

<a href="../../../assets/telas/adm/S08.png"><img src="../../../assets/telas/adm/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite** (revisão do comprador, 09/12/2026)
- Em "Minha conta", **Baixar meus dados** gera um arquivo (JSON e CSV) com conta, pedidos, ingressos, kits, cupons e consentimentos, enviado por link que expira em 24 h.
- **Excluir minha conta** pede a senha e mostra o efeito: com ingresso válido para sessão futura ou cupom de kit com usos, a exclusão só é feita depois do evento (ou o comprador pede reembolso antes); a tela explica isso.
- Na exclusão, nome, e-mail, celular e CPF são anonimizados; pedidos e pagamentos ficam pelo prazo legal, sem identificar a pessoa (prazo a validar com o jurídico, [requisitos não funcionais](../../requisitos-nao-funcionais.md)).
- A solicitação entra no acompanhamento da [HU-180](../EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) e fica na auditoria.
