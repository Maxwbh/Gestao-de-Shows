# HU-074 — Alerta de meia-entrada · M · NV/OD

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** operador, **quero** ser alertado quando o ingresso for meia-entrada, **para** conferir o documento.

> Sem combo (usuário, 04/12/2026): o produto não vende ingresso + produto, então não há itens a entregar na portaria.

<!-- telas -->
**Tela no protótipo:** P02 Portaria: alerta de meia-entrada

<a href="../../../assets/telas/P02.png"><img src="../../../assets/telas/P02.png" alt="P02 · Portaria: alerta de meia-entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): P01 Check-in

<a href="../../../assets/telas/adm/P01.png"><img src="../../../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Ingresso de Meia mostra o alerta "Meia-entrada · confira o documento" antes de registrar a entrada, na leitura por QR e na busca manual (revisão da portaria, 04/12/2026).
- O operador escolhe **Documento conferido · confirmar entrada** ou **Recusar**; a presença só muda depois da conferência. A recusa fica em Ocorrências com o motivo.
- Nenhum documento é fotografado ou anexado; fica registrado só quem conferiu e a hora.
