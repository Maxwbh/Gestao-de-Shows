# HU-171 — Tipos de entrada e regras de meia-entrada · M · NV

[Índice das HUs](../README.md) · [EP15 — Cadastros da administração](README.md)

**Como** produtor, **quero** cadastrar os tipos de entrada (inteira, meia-entrada e outros), com regra de preço e documentos exigidos, **para** criar ingressos sem repetir regras e cumprir a lei.

<!-- telas -->
**Tela no protótipo:** A02 Tipos de entrada

<a href="../../../imagens/prototipo/A02.png"><img src="../../../imagens/prototipo/A02.png" alt="A02 · Tipos de entrada" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): A instalação cria a Inteira e quatro meias de exemplo (estudante, idoso 60+ fora do máximo de meias, PCD e acompanhante, ID Jovem), editáveis. A tela de cadastro da administração ainda não está pronta.

<a href="../../../imagens/aplicacao/APP-07-ingresso.png"><img src="../../../imagens/aplicacao/APP-07-ingresso.png" alt="Etapa Ingresso com os tipos de entrada" width="720"></a>
<a href="../../../imagens/aplicacao/APP-18-pagina-do-evento.png"><img src="../../../imagens/aplicacao/APP-18-pagina-do-evento.png" alt="Página do evento com Inteira e as meias" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A02 Tipos de entrada

<a href="../../../imagens/prototipo-administracao/A02.png"><img src="../../../imagens/prototipo-administracao/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Campos: nome*, regra de preço (100% da inteira, 50% da inteira, valor fixo, gratuito), **grupo com direito** e **documentos aceitos** (texto exibido na página do evento e no check-in), se entra na **cota de meia-entrada** (40% — Lei 12.933/2013) e se exige conferência na portaria ([HU-074](../EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)).
- Exemplos de configuração: Inteira; Meia-entrada estudante (carteira CIE); Meia-entrada idoso (documento com foto, 60+); Meia-entrada PCD e acompanhante; Meia ID Jovem; Promocional (valor fixo, sem documento).
- Ao criar ingresso no evento ([HU-030](../EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-144](../EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)) o produtor escolhe os tipos de entrada (no assistente, como botões de "Tipos de meia aceitos" no formulário do ingresso); o preço da meia é calculado pela regra. Um evento pode não ter meia (ex.: só inteira, ou evento gratuito).
- Só alerta, sem bloquear, se a soma dos ingressos da cota de meia ficar abaixo de 40% dos disponíveis. O máximo de Meias do ingresso começa vazio ([HU-032](../EP04-ingressos/HU-032-meia-entrada.md)).
- Ao escolher percentual ou valor fixo, mostrar unidade, validar a faixa e pré-visualizar a regra com um valor de inteira. Tipos já utilizados mantêm a regra aplicada no pedido. Mudanças nas regras de meia-entrada dependem de validação antes da publicação.
- O tipo "Idoso (60+)" vem marcado como "não conta no máximo de Meias" (usuário, 09/12/2026) ([HU-032](../EP04-ingressos/HU-032-meia-entrada.md)).
