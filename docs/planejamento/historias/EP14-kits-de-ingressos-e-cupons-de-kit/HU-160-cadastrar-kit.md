# HU-160 — Cadastrar kit · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** administrador do evento, **quero** cadastrar kits livremente, combinando itens, descontos e validades, **para** vender pacotes ao público na venda de kits (`/VendaKit/`, [HU-197](HU-197-vitrine-de-kits.md)).

<!-- telas -->
**Tela no protótipo:** K02 Novo kit

<a href="../../../imagens/prototipo/K02.png"><img src="../../../imagens/prototipo/K02.png" alt="K02 · Novo kit" width="720"></a>

<a href="../../../imagens/prototipo/K02-evento.png"><img src="../../../imagens/prototipo/K02-evento.png" alt="K02 · Escolher o evento ao criar kit pela lista" width="720"></a>

<a href="../../../imagens/prototipo/K02-modelo.png"><img src="../../../imagens/prototipo/K02-modelo.png" alt="K02 · Modelo Expressar com X a definir" width="720"></a>

<a href="../../../imagens/prototipo/K02-revisao.png"><img src="../../../imagens/prototipo/K02-revisao.png" alt="K02 · Revisão antes de salvar" width="720"></a>

<a href="../../../imagens/prototipo/K02-editar.png"><img src="../../../imagens/prototipo/K02-editar.png" alt="K02 · Editar kit com vendas: só o nome muda" width="720"></a>

<a href="../../../imagens/prototipo/K02-idealizado.png"><img src="../../../imagens/prototipo/K02-idealizado.png" alt="K02 · Novo kit para evento sem data, local e ingresso" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): K01 Kits do evento

<a href="../../../imagens/prototipo-administracao/K01.png"><img src="../../../imagens/prototipo-administracao/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `+ Novo kit` na aba `Kits` do painel do evento (Administrador e Produtor). Dados (nome, prefixo de 3 a 8 letras ou números, preço, quantidade, descrição), composição com 1 linha por cupom (usos ou ilimitado; %, R$ por ingresso ou a definir), `Usar o modelo Expressar (100% × 5 usos + X% × 10 usos)` e outros exemplos (retirados em 29/12/2026, ver abaixo), período de venda do kit (opcional) e período de uso dos cupons. O resumo ao lado mostra cupons por kit, código de exemplo, preço e potencial, desconto máximo por kit com a Inteira do evento (ou "calculado quando o ingresso for cadastrado"), venda e uso. `Revisar kit` mostra a revisão em três grupos (Preço e quantidade, Cupons e Períodos), com as regras recolhidas em `Como funcionam os cupons` e, acima do botão, o efeito de salvar (a venda do kit segue a definida); `Salvar kit` grava com auditoria; nome repetido é bloqueado. Com vendas, só o nome muda, com o aviso. `Pausar`, `Retomar` e `Duplicar` (a cópia nasce pausada) também ficam na auditoria. Em 18/12/2026 (lote 3): o formulário segue 1. Dados do kit → 2. Cupons → 3. Validade, com um só resumo e uma ação principal; na revisão, o resumo lateral some. Sem a escolha do evento pela lista geral (o kit é criado dentro do evento) e sem o desconto extra.

<a href="../../../imagens/aplicacao/APP-53-kit-formulario.png"><img src="../../../imagens/aplicacao/APP-53-kit-formulario.png" alt="Novo kit em três etapas" width="720"></a>
<a href="../../../imagens/aplicacao/APP-53-kit-novo.png"><img src="../../../imagens/aplicacao/APP-53-kit-novo.png" alt="Novo kit na aplicação" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Campos do kit: nome, **prefixo dos cupons** (3 a 8 letras ou números, ex.: EXPR26 gera EXPR26-G4T7K, [HU-164](HU-164-cupons-do-kit.md)), descrição, evento, **preço do kit** (R$ 0,00 ou mais), quantidade de kits disponíveis e período de venda do kit (a venda de kits do evento abre e fecha manualmente ou por data, [HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md)). O kit é sempre **público** (aparece na venda de kits, `/VendaKit/`, fora da página do evento, [HU-197](HU-197-vitrine-de-kits.md)).
- O kit tem um ou mais **itens**. Cada item gera um cupom e define os usos (quantidade ou ilimitado, cada uso = 1 Inteira), a regra de desconto e a validade ([HU-161](HU-161-regras-de-desconto-e-validade-por-item.md)). O cupom vale só na Inteira.
- Não há quantidade fixa de kits nem modelos obrigatórios: qualquer combinação dos elementos configuráveis é aceita, desde que passe nas validações.
- O cadastro precisa montar o **Kit Expressar** (item 100% com 5 usos + item X% com 10 usos, com X informado ou a definir) e os 5 exemplos adicionais.
- **Não existe lote, nem de kit nem de ingresso** (usuário, 04/12/2026): cada kit tem um preço e uma quantidade disponível. Para vender em outra condição (ex.: outro preço), o administrador cria **outro kit**.
- **Editar kit com vendas** (usuário, 04/12/2026): **só o nome** muda. Preço, quantidade disponível, descrição, período de venda, itens, usos, desconto e período de uso dos cupons ficam travados, com o aviso "Kit com vendas: só o nome muda. … Para outra condição, crie um novo kit." Abrir e fechar a venda do kit ([HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md)) continua permitido. Os cupons já gerados mantêm a regra. A exceção é definir o desconto a definir ([HU-162](HU-162-desconto-a-definir.md)). Toda edição vai para a auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
- ~~Botão opcional "Preencher com um exemplo"~~ (retirado em 29/12/2026, a pedido do usuário: sem modelos prontos, o produtor monta todos os cupons; o Kit Expressar continua sendo o caso que o cadastro precisa aceitar).
- Resumo em linguagem natural antes de salvar (ex.: "2 cupons por kit: 100% com 5 usos + 20% com 10 usos; cada uso vale 1 Inteira, em qualquer sessão" ou "… + desconto a definir com 10 usos").
- Kit pode ser duplicado e pausado; kit com vendas não pode ter itens removidos.
- **Evento selecionado** (matriz de UX, 04/12/2026): aberto pelo painel do evento, o cabeçalho já traz o evento (data, local, situação e preço da Inteira). Sem sessão nem ingresso, mostra "Data e local a definir" e "Ingresso ainda não cadastrado" (usuário, 10/12/2026). Pelo "+ Criar kit" da lista, a primeira pergunta é "Para qual evento é este kit?", e o formulário só libera depois da escolha ("Trocar evento").
- **Composição e resumo lado a lado:** formulário à esquerda; à direita o resumo recalculado a cada mudança (cupons por kit, preço, desconto máximo por kit com a Inteira do evento, período de venda e uso dos cupons). Cada linha da composição mostra a prévia (ex.: "Inteira R$ 80,00 → paga R$ 64,00") e tem botão para remover. ~~Botão "Usar modelo Expressar (100% × 5 usos + X% × 10 usos)"~~ (retirado em 29/12/2026 com os demais modelos prontos).
- **Kit sem data, local e ingresso** (usuário, 10/12/2026): o kit pode ser cadastrado e vendido com o evento só idealizado. Sem ingresso cadastrado, a prévia em reais não aparece: o resumo mostra o desconto em percentual ou em R$ por ingresso (ex.: "100% com 5 usos + 20% com 10 usos") e "Valor em reais calculado quando o ingresso for cadastrado". Desconto em R$ maior que a Inteira só é avisado depois que o ingresso existe.
- Nome de kit repetido no mesmo evento é bloqueado.
- **Revisão antes de salvar:** resumida em três grupos: Preço e quantidade, Cupons e Períodos (sessões, venda e uso). As regras detalhadas ficam em `Como funcionam os cupons`, recolhido. Sem sessão, a linha Sessões diz "Data e local a definir; os cupons valem em qualquer sessão cadastrada depois". Dois botões: `Salvar com venda fechada` e `Salvar e abrir venda de kits`; este fica desativado, com o motivo, quando o evento ainda é rascunho.
