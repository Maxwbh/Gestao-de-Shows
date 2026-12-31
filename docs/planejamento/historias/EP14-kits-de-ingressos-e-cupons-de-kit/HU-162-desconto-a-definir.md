# HU-162 — Desconto a definir · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** administrador, **quero** vender um kit com o desconto ainda **a definir**, **para** informar o valor depois, antes de abrir a venda de ingressos.

Caso principal: o **X%** dos 10 cupons do Kit Expressar, quando não é informado no cadastro.

<!-- telas -->
**Tela no protótipo:** K03 Definir desconto pendente

<a href="../../../imagens/prototipo/K03.png"><img src="../../../imagens/prototipo/K03.png" alt="K03 · Definir desconto pendente" width="720"></a>

<a href="../../../imagens/prototipo/K03-vazio.png"><img src="../../../imagens/prototipo/K03-vazio.png" alt="K03 · Diálogo recém-aberto, sem valor" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): K01 Kits do evento

<a href="../../../imagens/prototipo-administracao/K01.png"><img src="../../../imagens/prototipo-administracao/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): item com desconto a definir só é aceito com a venda de ingressos fechada ("Desconto a definir: a venda de ingressos deste evento já está aberta; informe o %."). O kit aparece com o selo "Desconto pendente" e a venda de ingressos não abre. `Definir desconto` (K03) mostra o prazo, o que muda e o que não muda, opções 10, 15, 20 e 25% ou outro de 1 a 100, a prévia na Inteira e a confirmação; os cupons do item passam a Disponível com o valor, cada titular recebe um e-mail e a mudança vai para a auditoria. Desde 30/12/2026, o lembrete de 7 e 1 dia antes da abertura agendada da venda de ingressos vai para o e-mail de contato da produtora (ou para quem criou o evento), com os kits e cupons pendentes e o link da aba Kits filtrada em "Desconto pendente"; uma vez por prazo e data agendada; sem data agendada, sem pendência ou com a venda já aberta, não envia. O texto é o modelo "Lembrete de desconto de kit a definir" em Configurações › E-mails.

<a href="../../../imagens/aplicacao/APP-55-kit-definir-desconto.png"><img src="../../../imagens/aplicacao/APP-55-kit-definir-desconto.png" alt="Definir desconto na aplicação" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- O item com desconto "a definir" gera os cupons normalmente, com status **"Desconto a definir"** (ex.: o cupom de X% com 10 usos do Kit Expressar; o de 100% fica "Disponível").
- **Enquanto algum kit do evento tiver desconto a definir, a venda de ingressos não abre** (usuário, 04/12/2026). Vale para a abertura manual e para a agendada ([HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md)): o botão "Abrir venda" de ingressos fica desativado com o motivo ("Não pode abrir: Kit Expressar 2026 com desconto a definir — defina em Kits") e, na data agendada, a venda não abre e o painel avisa o administrador.
- O prazo para definir o desconto é sempre a abertura da venda de ingressos do evento; o cadastro do kit não tem data própria para isso (evento sem data de ingressos mostra "ainda sem data"). O bloqueio vale desde o cadastro: até a definição, a abertura manual também fica travada.
- Com a venda de ingressos já aberta, o cadastro não aceita item com desconto "a definir": mostra "Desconto a definir: a venda de ingressos deste evento já está aberta; informe o %" (usuário, 04/12/2026). Como a venda só abre com todos os descontos definidos, nenhuma compra usa cupom com desconto a definir: não há compra sem desconto nem desconto retroativo.
- O painel do kit mostra o alerta "Desconto pendente" com a data agendada da venda de ingressos e quantos cupons estão aguardando.
- Ao informar o desconto (ex.: X = 20%), todos os cupons do item passam a "Disponível" com o valor definido, o titular do kit é avisado por e-mail e a alteração fica na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
- Lembrete automático ao administrador 7 dias e 1 dia antes da abertura agendada da venda de ingressos se o valor ainda não estiver definido.
- Definido o último desconto pendente, a abertura agendada volta a valer. Se a data agendada já passou, a confirmação oferece "Abrir a venda de ingressos agora".
- O desconto definido não pode ser alterado depois que algum cupom do item foi usado.
- O diálogo "Definir desconto" (K03) mostra o prazo (abertura da venda de ingressos, ex.: "A venda de ingressos (agendada para 10/11/2026 10:00) só abre depois que este desconto for definido") e os dias que faltam, quantos cupons e usos mudam (só os do item a definir), a prévia na Inteira (ex.: R$ 80,00 → R$ 64,00), o que **não muda** (cupons de 100%, outros kits, Meia) e opções rápidas (10, 15, 20, 25%) ou outro valor de 1 a 100%. O diálogo abre **sem valor** escolhido; a prévia e o botão de confirmar só aparecem depois da escolha (usuário, 04/12/2026).
