# UML — Gestão de Shows (MVP)

Diagramas em [PlantUML](https://plantuml.com): os fontes ficam em [`puml/`](puml/) e as imagens em [`svg/`](svg/). O estilo comum está em [`puml/estilo.iuml`](puml/estilo.iuml).

Base: [Modelo de dados](../modelo-de-dados/README.md) e [Histórias de usuário](../historias/README.md). Convenções: CPF e celular planos (só dígitos), CNPJ plano e em maiúsculas (numérico ou alfanumérico); sem anonimização no MVP.

## 1. Diagramas de classes

Gerados dos modelos Django (`modelo-de-dados/django`). Não edite à mão: rode o gerador (seção 6).

### Comunicação, auditoria e LGPD

[fonte](puml/classes-comunicacao-lgpd.puml)

<a href="svg/classes-comunicacao-lgpd.svg"><img src="svg/classes-comunicacao-lgpd.svg" alt="Comunicação, auditoria e LGPD"></a>

### Contas e configurações

[fonte](puml/classes-contas.puml)

<a href="svg/classes-contas.svg"><img src="svg/classes-contas.svg" alt="Contas e configurações"></a>

### Evento, sessões e ingressos

[fonte](puml/classes-evento.puml)

<a href="svg/classes-evento.svg"><img src="svg/classes-evento.svg" alt="Evento, sessões e ingressos"></a>

### Kits e cupons

[fonte](puml/classes-kits-cupons.puml)

<a href="svg/classes-kits-cupons.svg"><img src="svg/classes-kits-cupons.svg" alt="Kits e cupons"></a>

### Módulos e dependências

[fonte](puml/classes-pacotes.puml)

<a href="svg/classes-pacotes.svg"><img src="svg/classes-pacotes.svg" alt="módulos e dependências"></a>

### Pedidos, pagamentos e reembolsos

[fonte](puml/classes-pedidos.puml)

<a href="svg/classes-pedidos.svg"><img src="svg/classes-pedidos.svg" alt="Pedidos, pagamentos e reembolsos"></a>

### Portaria

[fonte](puml/classes-portaria.puml)

<a href="svg/classes-portaria.svg"><img src="svg/classes-portaria.svg" alt="Portaria"></a>

## 2. Casos de uso

Atores e casos de uso do MVP, com as HUs de cada caso.

### Administração da produtora (MVP)

[fonte](puml/casos-de-uso-administracao.puml)

<a href="svg/casos-de-uso-administracao.svg"><img src="svg/casos-de-uso-administracao.svg" alt="Administração da produtora (MVP)"></a>

### Comprador (MVP)

[fonte](puml/casos-de-uso-comprador.puml)

<a href="svg/casos-de-uso-comprador.svg"><img src="svg/casos-de-uso-comprador.svg" alt="Comprador (MVP)"></a>

### Portaria e sistemas externos (MVP)

[fonte](puml/casos-de-uso-portaria-sistemas.puml)

<a href="svg/casos-de-uso-portaria-sistemas.svg"><img src="svg/casos-de-uso-portaria-sistemas.svg" alt="Portaria e sistemas externos (MVP)"></a>

## 3. Sequência

Fluxos críticos: concorrência de estoque, aviso de pagamento idempotente e check-in.

### Check-in do mesmo QR em dois leitores ao mesmo tempo (HU-070)

[fonte](puml/sequencia-checkin-dois-leitores.puml)

<a href="svg/sequencia-checkin-dois-leitores.svg"><img src="svg/sequencia-checkin-dois-leitores.svg" alt="Check-in do mesmo QR em dois leitores ao mesmo tempo (HU-070)"></a>

### Compra do kit e geração dos cupons (HU-163, HU-164)

[fonte](puml/sequencia-compra-kit.puml)

<a href="svg/sequencia-compra-kit.svg"><img src="svg/sequencia-compra-kit.svg" alt="Compra do kit e geração dos cupons (HU-163, HU-164)"></a>

### Compra de ingressos com Pix (HU-050, HU-053, HU-056, HU-121)

[fonte](puml/sequencia-compra-pix.puml)

<a href="svg/sequencia-compra-pix.svg"><img src="svg/sequencia-compra-pix.svg" alt="Compra de ingressos com Pix (HU-050, HU-053, HU-056, HU-121)"></a>

### Ingresso com cupom de kit que zera o pedido (HU-165, HU-120)

[fonte](puml/sequencia-cupom-kit-gratuito.puml)

<a href="svg/sequencia-cupom-kit-gratuito.svg"><img src="svg/sequencia-cupom-kit-gratuito.svg" alt="Ingresso com cupom de kit que zera o pedido (HU-165, HU-120)"></a>

### Confirmação e expiração ao mesmo tempo; pago após expirar (HU-121)

[fonte](puml/sequencia-pago-apos-expirar.puml)

<a href="svg/sequencia-pago-apos-expirar.svg"><img src="svg/sequencia-pago-apos-expirar.svg" alt="Confirmação e expiração ao mesmo tempo (HU-121)"></a>

## 4. Estados

Situações de cada entidade, iguais às `choices` dos modelos.

### Conta de recebimento (HU-007)

[fonte](puml/estados-conta-recebimento.puml)

<a href="svg/estados-conta-recebimento.svg"><img src="svg/estados-conta-recebimento.svg" alt="Conta de recebimento (HU-007)"></a>

### Cupom e uso de cupom (HU-130 a HU-135, HU-162, HU-164, HU-183)

[fonte](puml/estados-cupom.puml)

<a href="svg/estados-cupom.svg"><img src="svg/estados-cupom.svg" alt="Cupom e uso de cupom (HU-130 a HU-135, HU-162, HU-164, HU-183)"></a>

### Evento (HU-011, HU-012, HU-015, HU-017, HU-018)

[fonte](puml/estados-evento.puml)

<a href="svg/estados-evento.svg"><img src="svg/estados-evento.svg" alt="Evento (HU-011, HU-012, HU-015, HU-017, HU-018)"></a>

### Ingresso (HU-056, HU-060, HU-070, HU-122)

[fonte](puml/estados-ingresso.puml)

<a href="svg/estados-ingresso.svg"><img src="svg/estados-ingresso.svg" alt="Ingresso (HU-056, HU-060, HU-070, HU-122)"></a>

### Janela de venda de kits ou de ingressos (HU-147, HU-181)

[fonte](puml/estados-janela-venda.puml)

<a href="svg/estados-janela-venda.svg"><img src="svg/estados-janela-venda.svg" alt="Janela de venda de kits ou de ingressos (HU-147, HU-181)"></a>

### Pedido (HU-050, HU-053, HU-063, HU-082, HU-120, HU-121)

[fonte](puml/estados-pedido.puml)

<a href="svg/estados-pedido.svg"><img src="svg/estados-pedido.svg" alt="Pedido (HU-050, HU-053, HU-063, HU-082, HU-120, HU-121)"></a>

### Reembolso (HU-063, HU-082)

[fonte](puml/estados-reembolso.puml)

<a href="svg/estados-reembolso.svg"><img src="svg/estados-reembolso.svg" alt="Reembolso (HU-063, HU-082)"></a>

## 5. Atividades

Decisões de negócio passo a passo.

### Abrir a venda de ingressos (HU-015, HU-162, HU-181)

[fonte](puml/atividade-abrir-venda-ingressos.puml)

<a href="svg/atividade-abrir-venda-ingressos.svg"><img src="svg/atividade-abrir-venda-ingressos.svg" alt="Abrir a venda de ingressos (HU-015, HU-162, HU-181)"></a>

### Check-in na portaria (HU-070, HU-071, HU-074)

[fonte](puml/atividade-checkin.puml)

<a href="svg/atividade-checkin.svg"><img src="svg/atividade-checkin.svg" alt="Check-in na portaria (HU-070, HU-071, HU-074)"></a>

### Pedido de reembolso do comprador (HU-063, HU-082)

[fonte](puml/atividade-reembolso.puml)

<a href="svg/atividade-reembolso.svg"><img src="svg/atividade-reembolso.svg" alt="Pedido de reembolso do comprador (HU-063, HU-082)"></a>

## 6. Como atualizar

No canvas do protótipo, o DER e a UML ficam nas duas últimas linhas, um quadro por tipo de diagrama.


1. Mudou um modelo Django: gere de novo os diagramas de classes.

```bash
python3 docs/planejamento/modelo-de-dados/gerar_uml_classes.py
```

   O gerador precisa do Django instalado e lê os modelos; o banco não é usado.

2. Mudou uma HU: ajuste à mão o `.puml` de casos de uso, sequência, estados ou atividades.

3. Gere as imagens (Java, Graphviz e `plantuml.jar`):

```bash
cd docs/planejamento/uml && java -jar plantuml.jar -tsvg -charset UTF-8 -o ../svg puml/*.puml
```

4. Atualize os quadros do canvas (`prototipo/canvas/DER.dc.html`, `prototipo/canvas/UML*.dc.html` e `prototipo/canvas/canvas.json`):

```bash
python3 docs/planejamento/uml/gerar_quadros.py
```

5. Para publicar no canvas: o canvas só mostra imagens **enviadas como assets**, pelo endereço `/_blob/<id>` que o envio devolve (um caminho de arquivo não carrega). Envie os SVGs e os PNGs do DER que mudaram, anote os endereços novos em [`prototipo/canvas/canvas-assets.json`](../../../prototipo/canvas/canvas-assets.json) e gere as cópias para a publicação:

```bash
python3 docs/planejamento/uml/gerar_quadros.py --canvas <pasta project/ da publicação>
```
