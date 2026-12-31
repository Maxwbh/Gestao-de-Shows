# HU-070 — Check-in por QR Code · M · SY

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** operador de portaria, **quero** ler o QR Code do ingresso pela câmera do celular, **para** validar a entrada em segundos.

<!-- telas -->
**Tela no protótipo:** P01 Portaria: leitura do QR

<a href="../../../imagens/prototipo/P01.png"><img src="../../../imagens/prototipo/P01.png" alt="P01 · Portaria: leitura do QR" width="720"></a>

<a href="../../../imagens/prototipo/P01-outra-sessao.png"><img src="../../../imagens/prototipo/P01-outra-sessao.png" alt="P01-outra-sessao · Ingresso de outra sessão recusado" width="720"></a>

<a href="../../../imagens/prototipo/P01-ja-usado.png"><img src="../../../imagens/prototipo/P01-ja-usado.png" alt="P01-ja-usado · Mesmo ingresso em dois leitores" width="720"></a>

<a href="../../../imagens/prototipo/P01-mesmo-leitor.png"><img src="../../../imagens/prototipo/P01-mesmo-leitor.png" alt="P01-mesmo-leitor · Já utilizado neste leitor" width="720"></a>

<a href="../../../imagens/prototipo/P01-ja-confirmada.png"><img src="../../../imagens/prototipo/P01-ja-confirmada.png" alt="P01-ja-confirmada · Resultado consultado: entrada confirmada" width="720"></a>

<a href="../../../imagens/prototipo/P01-sem-conexao.png"><img src="../../../imagens/prototipo/P01-sem-conexao.png" alt="P01-sem-conexao · Sem conexão · entrada não confirmada" width="720"></a>

<a href="../../../imagens/prototipo/P01-consultando.png"><img src="../../../imagens/prototipo/P01-consultando.png" alt="P01-consultando · Consultando o resultado" width="720"></a>

<a href="../../../imagens/prototipo/P01-revogado.png"><img src="../../../imagens/prototipo/P01-revogado.png" alt="P01-revogado · Acesso revogado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): P01 Check-in

<a href="../../../imagens/prototipo-administracao/P01.png"><img src="../../../imagens/prototipo-administracao/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): tela de check-in em `/portaria/` no celular do operador. Antes da 1ª leitura, confirma a sessão de trabalho; o topo mostra evento, sessão, local e presentes de válidos. O QR (câmera do navegador, leitor Bluetooth ou o código digitado) é conferido pela assinatura e, na ordem: outro evento, outra sessão, cancelado, já utilizado (neste leitor ou em outro, com a hora e o operador da 1ª entrada) e não emitido. Liberado grava a entrada com leitor, operador, hora e origem; o banco aceita uma entrada por ingresso, então duas leituras ao mesmo tempo dão uma liberada e um "Já utilizado". Recusas vão para as ocorrências. Cada leitura leva uma chave: se a conexão cair, `Consultar resultado` (ou reenviar) mostra "Entrada confirmada" em vez de "Já utilizado". Cada celular vira um leitor ("Leitor 1", "Leitor 2") pelo cookie do aparelho. Sem fila offline (Release 2). Revisão de UX, 4ª rodada: `Ler próximo QR Code` no lugar de `Próximo`, devolvendo o foco à leitura; as recusas se distinguem por cor, ícone, selo e orientação: Já utilizado (vermelho), Outra sessão (roxo) e Sem conexão (cinza, com `Tentar de novo`).

<a href="../../../imagens/aplicacao/APP-47-checkin-sessao.png"><img src="../../../imagens/aplicacao/APP-47-checkin-sessao.png" alt="Confirmar a sessão" width="260"></a> <a href="../../../imagens/aplicacao/APP-48-checkin-liberado.png"><img src="../../../imagens/aplicacao/APP-48-checkin-liberado.png" alt="Entrada liberada" width="260"></a> <a href="../../../imagens/aplicacao/APP-49-checkin-ja-utilizado.png"><img src="../../../imagens/aplicacao/APP-49-checkin-ja-utilizado.png" alt="Já utilizado" width="260"></a>
<!-- /app -->

**Critérios de aceite**
```gherkin
Dado um ingresso válido e ainda não utilizado
Quando leio o QR Code
Então vejo tela verde com nome do participante, tipo de ingresso (Inteira ou Meia) e sessão
E o ingresso é marcado como "Presente" com data/hora e operador

Dado um ingresso já utilizado
Quando leio o QR Code
Então vejo tela vermelha "Ingresso já utilizado" com data/hora e portão do primeiro uso
```
- Ingresso de outro evento/sessão ou cancelado é recusado com motivo (ex.: "Ingresso de outra sessão: 20/12/2026 16:30"); a recusa não muda a presença de nenhuma sessão e fica em Ocorrências.
- **Sessão sempre visível:** ao abrir o check-in, o operador confirma a sessão de trabalho; evento, sessão e local ficam no topo de todas as telas. Trocar de sessão exige nova seleção explícita (revisão da portaria, 04/12/2026).
- **Um ingresso = uma pessoa = uma entrada** (usuário, 04/12/2026). A entrada é registrada pelo par **ingresso + leitor** (aparelho identificado e operador logado):
  - Duas leituras ao mesmo tempo em leitores diferentes: o servidor aceita só a primeira, de forma atômica. O outro leitor mostra "Já utilizado · entrada às hh:mm no Leitor 2 (Eva)" e não libera a entrada.
  - Nova leitura no mesmo leitor que registrou: tela vermelha "Já utilizado neste leitor · entrada às hh:mm (Leitor 1 · Eva)", não libera, não conta de novo e vai para Ocorrências como "Já utilizado" (usuário, 04/12/2026). Uma cópia do QR é recusada da mesma forma.
  - Depois de falha de conexão no envio, a consulta do resultado mostra "Entrada confirmada" (verde) se a entrada daquela leitura foi registrada; é o resultado pendente, não uma nova leitura.
  - QR e busca manual seguem a mesma regra; a busca registra o leitor de onde foi feita.
- **Falha de conexão:** se a validação não responde, a tela mostra "Sem conexão · entrada não confirmada" e orienta não liberar a entrada. Se a conexão cair durante o envio, o aparelho consulta o resultado ("Consultando o resultado…") antes de permitir nova tentativa.
- Cada entrada registra ingresso, leitor (aparelho), operador, hora e origem (QR ou busca manual).
- Operador com acesso revogado é bloqueado na próxima leitura, mesmo com a tela aberta: "Seu acesso foi revogado. Fale com o responsável." ([HU-176](../EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md)).
- **Critério de interface (UX-014, revisão de 28/12/2026):** modos `Câmera` e `Leitor ou digitar` separados, lembrados no aparelho. No modo Câmera o campo não recebe foco e o teclado não cobre a câmera; no Leitor, o foco fica no campo para o leitor físico. Com a câmera negada, a tela volta a digitar sem perder a sessão; `Validar`, a mensagem e a próxima leitura continuam ao alcance. A confirmar em iOS e Android reais na [validação com pessoas](../../validacao-com-pessoas.md) (PO3).
