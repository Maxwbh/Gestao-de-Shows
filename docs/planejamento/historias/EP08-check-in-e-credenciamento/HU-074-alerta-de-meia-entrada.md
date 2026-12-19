# HU-074 — Alerta de meia-entrada · M · NV/OD

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** operador, **quero** ser alertado quando o ingresso for meia-entrada, **para** conferir o documento.

> Sem combo (usuário, 04/12/2026): o produto não vende ingresso + produto, então não há itens a entregar na portaria.

<!-- telas -->
**Tela no protótipo:** P02 Portaria: alerta de meia-entrada

<a href="../../../imagens/prototipo/P02.png"><img src="../../../imagens/prototipo/P02.png" alt="P02 · Portaria: alerta de meia-entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): P01 Check-in

<a href="../../../imagens/prototipo-administracao/P01.png"><img src="../../../imagens/prototipo-administracao/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): na leitura de uma meia-entrada, a tela fica laranja com "Meia-entrada · confira o documento" e nada é gravado até o operador escolher `Documento conferido · confirmar entrada` (a entrada guarda o documento conferido) ou `Recusar` (ocorrência Meia recusada). Na busca manual, a meia pede a caixa "Documento da meia-entrada conferido".

<a href="../../../imagens/aplicacao/APP-50-checkin-meia.png"><img src="../../../imagens/aplicacao/APP-50-checkin-meia.png" alt="Alerta de meia-entrada" width="260"></a>
<!-- /app -->

**Critérios de aceite**
- Ingresso de Meia mostra o alerta "Meia-entrada · confira o documento" antes de registrar a entrada, na leitura por QR e na busca manual (revisão da portaria, 04/12/2026).
- O operador escolhe **Documento conferido · confirmar entrada** ou **Recusar**; a presença só muda depois da conferência. A recusa fica em Ocorrências com o motivo.
- Nenhum documento é fotografado ou anexado; fica registrado só quem conferiu e a hora.
