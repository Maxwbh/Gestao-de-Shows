# HU-032 — Meia-entrada · M · NV

[Índice das HUs](../README.md) · [EP04 — Ingressos](README.md)

**Como** produtor, **quero** criar ingressos de meia-entrada vinculados ao ingresso inteiro, **para** cumprir a Lei 12.933/2013.

<!-- telas -->
**Tela no protótipo:** A02 Tipos de entrada

<a href="../../../imagens/prototipo/A02.png"><img src="../../../imagens/prototipo/A02.png" alt="A02 · Tipos de entrada" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Meia-entrada no formulário do ingresso: percentual da inteira ou valor fixo, tipos de meia aceitos, máximo de meias por sessão (a de idoso fica fora) e alerta dos 40% só como aviso. A comprovação na compra e na portaria ainda não está pronta.

<a href="../../../imagens/aplicacao/APP-08-ingresso-modelo.png"><img src="../../../imagens/aplicacao/APP-08-ingresso-modelo.png" alt="Etapa Ingresso com meia-entrada" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A02 Tipos de entrada

<a href="../../../imagens/prototipo-administracao/A02.png"><img src="../../../imagens/prototipo-administracao/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- A meia-entrada é **configurável por evento** (usuário, 03/12/2026): o administrador escolhe se o ingresso tem meia, quais tipos de meia valem ([HU-171](../EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)), a regra de preço e a quantidade.
- No assistente, a meia é configurada **no formulário do ingresso** (T04): liga/desliga, tipos de meia aceitos (ex.: estudante, idoso, PCD e acompanhante, ID Jovem), regra de preço e meias por sessão.
- Regra de preço configurável: percentual da inteira (padrão 50%, calculado automaticamente) ou valor fixo.
- Máximo de Meias por sessão configurável. O campo começa **vazio** (sem limite) (usuário, 04/12/2026). Se o máximo informado ficar abaixo de 40% dos ingressos disponíveis (Lei 12.933/2013), o sistema só alerta, sem bloquear; o 40% nunca é valor padrão.
- Os grupos com direito e os documentos aceitos vêm do cadastro de tipos de entrada ([HU-171](../EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)) e aparecem na página do evento.
- No check-in o operador é alertado a conferir o documento ([HU-074](../EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)).
- **Meia de idoso fora do máximo** (usuário, 09/12/2026): o máximo de Meias não limita a meia de idoso (60+), porque a cota de 40% da Lei 12.933/2013 não alcança o Estatuto da Pessoa Idosa. As outras meias continuam limitadas.
