<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/banner-escuro.svg">
  <img src="docs/assets/readme/banner-claro.svg" alt="Gestão de Shows: venda de ingressos, kits e check-in para uma produtora" width="100%">
</picture>

<p>
  <img alt="Status: implementação" src="https://img.shields.io/badge/status-implementa%C3%A7%C3%A3o-0D1B4B?style=flat-square">
  <img alt="Stack: Django + PostgreSQL" src="https://img.shields.io/badge/stack-Django%20%2B%20PostgreSQL-1D4ED8?style=flat-square">
  <img alt="Interface: HTMX" src="https://img.shields.io/badge/interface-HTMX-0891B2?style=flat-square">
  <img alt="Pagamentos: Cobranca-API" src="https://img.shields.io/badge/pagamentos-Cobranca--API-06B6D4?style=flat-square">
  <img alt="Identidade M&S v0.7" src="https://img.shields.io/badge/identidade-M%26S%20v0.7-0B1533?style=flat-square">
</p>

**Gestão de Shows** é o sistema de venda de ingressos e gestão de eventos de **uma produtora**. O produtor publica o show, vende ingressos (Inteira e Meia, em qualquer lugar), kits e cupons, e faz o check-in na portaria. O pagamento cai **direto na conta da produtora**, sem intermediário e sem repasse. Para comprar kit ou ingresso, o comprador entra com a própria conta.

**Cliente de referência.** Escola de Dança Expressar (Sete Lagoas/MG). O festival de fim de ano vende **kits de cupons** antes dos ingressos: a venda de kits costuma abrir cerca de 90 dias antes e ficar uns 30 dias aberta, e o dinheiro dos kits paga a produção do espetáculo. A **venda de ingressos** costuma abrir 30 a 40 dias antes; as famílias compram os ingressos com os cupons do kit, junto com o público. O administrador abre e fecha cada venda quando quiser, manualmente ou por data. [Detalhes](docs/planejamento/visao-do-produto.md#21-cliente-foco-escola-de-dança-expressar).

> [!NOTE]
> O planejamento está pronto (HUs, arquitetura, estimativa e protótipo navegável) e o **código começou** em [`app/`](app/): o marco 0 (base do projeto) está feito. Próximo: marco 1, venda de ingressos com Pix ([plano de implementação](docs/planejamento/plano-de-implementacao.md)).

---

## Por que existe

O projeto foi dimensionado para uma produtora com dois eventos de duas sessões e cerca de 400 ingressos vendidos por sessão. A operação própria centraliza a venda de ingressos e kits, a gestão de cupons e o check-in. Os pagamentos são destinados diretamente à conta bancária da produtora.

## O que o sistema faz

| | Recurso | Resumo |
|---|---|---|
| 🎫 | **Eventos e ingressos** | Assistente de criação em 4 etapas, carrossel de imagens, várias sessões, meia-entrada configurável, publicação com link próprio |
| 🎟️ | **Ingresso único** | 1 ingresso do espetáculo por sessão, Inteira ou Meia, lugar livre; capacidade por sessão. Mapa, setores e lugares numerados ficam para a Release 3 (branch `release-3-mapa-setores`) |
| 💳 | **Pagamento direto** | Pix e cartão em até 12x (boleto na Release 2) num banco único (C6, Sicoob, Inter ou Itaú; cartão só no C6); o administrador escolhe os meios aceitos para kits e para ingressos, o máximo de parcelas e o "sem juros até" (padrão: 6x) |
| ⏱️ | **Reserva segura** | Ingresso reservado por 5 min (configurável) e 15 min para pagar depois de gerar o Pix ou o link do cartão |
| 🎁 | **Kits e cupons** | Kits vendidos antes dos ingressos, que geram cupons de desconto (R$ ou %, até 100%) usados na compra do ingresso Inteira; cupons de desconto com limites de uso, por tipo de ingresso ou vários eventos |
| 💲 | **Sem taxa de conveniência** | O comprador paga só o preço do ingresso ou do kit, menos os descontos |
| 📱 | **Check-in** | QR Code por ingresso, equipe da portaria por evento, validação contra uso repetido |
| 📊 | **Financeiro e relatórios** | Painel do evento, valor pago (pagos − reembolsos), vendas por tipo (Inteira, Meia, cupom de kit, cortesia) e meio de pagamento |
| 🔒 | **LGPD** | Consentimento de marketing separado dos termos, exportação de dados só para perfis autorizados e trilha de auditoria |

## Como funciona a compra

Para o festival da Escola de Dança Expressar, a família pode começar com um kit ou comprar ingressos diretamente quando a venda abrir.

- **Comprar um kit.** Entre na sua conta, confira os cupons incluídos e quando eles poderão ser usados, e finalize o pedido. Após a confirmação, acesse **Meus kits** para consultar os cupons. O ingresso com QR Code é emitido após a confirmação da compra para uma sessão.
- **Comprar ingressos.** Selecione a sessão e a quantidade. Você pode montar o carrinho como visitante. Ao aplicar um cupom ou continuar, entre na sua conta ou crie uma. O carrinho é preservado e a reserva começa quando você entra na conta e continua a compra.

### Checkout em três etapas

O total fica visível durante a compra, e o botão **Voltar** permite revisar as etapas anteriores.

| Etapa | O que o comprador faz |
|---|---|
| **1. Ingressos** | Escolhe a sessão e a quantidade de ingressos Inteira ou Meia. Se veio de **Meus kits** ou de um link com cupom, encontra o código preenchido. |
| **2. Participantes** | Confere os dados, pode reutilizar os da própria conta e responde às perguntas configuradas para o evento. |
| **3. Pagamento** | Confere ingressos, taxas, descontos e total. Usa **Tenho um cupom** para aplicar um código elegível e escolhe um meio de pagamento habilitado. Se o total for R$ 0,00, seleciona **Confirmar ingresso**. |

O cupom de kit vale para ingressos **Inteira**. Se o código estiver vencido, esgotado ou for incompatível com a compra, o checkout informa o motivo e mostra o total atualizado antes de o comprador decidir se quer prosseguir.

No **Pix**, a mensagem **Aguardando pagamento** aparece com o QR Code, a opção **Copiar código Pix** e o prazo para pagar (15 min). O boleto fica para a Release 2. Quando a compra é confirmada e os ingressos são emitidos, o comprador encontra os QR Codes em **Meus ingressos**.

### Referências para o checkout

| Sistema | O que serviu de referência | Como aparece no Gestão de Shows |
|---|---|---|
| [Sympla](https://ajuda.sympla.com.br/hc/pt-br/articles/204767825-Como-posso-utilizar-c%C3%B3digos-promocionais) | Aplicação de código promocional com atualização dos valores. | A opção **Tenho um cupom** fica junto ao resumo, com o desconto discriminado no total. |
| [Eventbrite](https://www.eventbrite.com/help/en-us/articles/319355/where-are-my-tickets/) | Confirmação por e-mail e acesso aos ingressos pela conta. | A confirmação indica onde encontrar os QR Codes em **Meus ingressos**. |
| [Odoo Eventos](https://www.odoo.com/documentation/20.0/pt_BR/applications/marketing/events/promote_monetize/sell_tickets.html) | A compra começa na página do evento, com seleção de tipos de ingresso. | A página do evento dá acesso às sessões e às opções Inteira e Meia. |

Veja os [wireframes da compra](docs/planejamento/fluxo-de-telas.md) e as [decisões da jornada do comprador](docs/planejamento/revisao-comprador.md).

## Arquitetura

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#F4F7FC','primaryTextColor':'#0B1533','primaryBorderColor':'#1D4ED8','lineColor':'#5F6C88','secondaryColor':'#E6FAFD','tertiaryColor':'#FFFFFF','fontFamily':'Inter, sans-serif'}}}%%
flowchart LR
    C([Comprador]) --> V[Vitrine e checkout]
    A([Administrador]) --> ADM[Administração]
    P([Portaria]) --> CK[Check-in QR]
    V & ADM & CK --> N[Núcleo<br/>eventos · pedidos · ingressos]
    N <--> API[Cobranca-API]
    API <--> B[(Banco da produtora<br/>Pix · Cartão · Boleto)]
    N --> E[E-mail e entrega<br/>do ingresso]
```

**Arquitetura aprovada em 03/12/2026: Django.**

| Componente | Tecnologia |
|---|---|
| Aplicação | Django em monólito modular |
| Banco | PostgreSQL |
| Interface | Templates Django + HTMX |
| API | Django REST Framework com contrato OpenAPI |
| Tarefas | Celery + Redis, worker e beat (emissão, e-mail, limpeza de reservas) |
| Entrega | Docker Compose e GitHub Actions |

Detalhes em [arquitetura.md](docs/planejamento/arquitetura.md).

## Como rodar

Com Docker:

```bash
cp .env.exemplo .env
```

```bash
docker compose up --build
```

A aplicação abre em `http://localhost:8000` (suporte em `/suporte/`, saúde em `/saude/`). Os testes rodam com `make test`; o lint, com `make lint`. Para criar o primeiro usuário da equipe:

```bash
docker compose run --rm web python manage.py createsuperuser
```

Para ver as telas com dados de exemplo (só em desenvolvimento, banco vazio), rode `python manage.py dados_demo` e entre com `ana@expressar.test` / `senha-demo-123`. O que já funciona, com os prints das telas, está em [O que já foi desenvolvido](docs/aplicacao/README.md).

Sem Docker, na pasta `app/`, com Python 3.13 e PostgreSQL 16: `pip install -r requirements/dev.txt`, depois `python manage.py migrate` e `python manage.py runserver`. O CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) roda lint, migrações em dia, checagem de produção e os testes no PostgreSQL 16.

## Roadmap

- [x] Visão do produto, HUs e critérios de aceite
- [x] Arquitetura Django aprovada e integração com a Cobranca-API
- [x] Protótipo navegável da administração (12 quadros no canvas; 27 telas na demonstração `administracao.html`)
- [x] Identidade visual M&S v0.7 aprovada
- [ ] **Release 1 — MVP:** vender e validar ingressos (administração primeiro, depois comprador e check-in)
- [ ] **Release 2 — Operação profissional:** transferência de ingresso, fila virtual, conciliação com o banco
- [ ] **Release 3 — Mapa e diferenciais:** mapa do espaço, setores e lugares numerados (material na branch `release-3-mapa-setores`), lista de espera e outros extras

Lista completa das HUs por release em [roadmap.md](docs/planejamento/roadmap.md).

## Protótipo

O protótipo cobre a administração (eventos, cupons, kits, cadastros, configurações, financeiro, relatórios e portaria) e, do lado do comprador, a compra de kit e de ingresso com cupom (K04–K07). Vitrine e checkout estão em wireframe no [fluxo de telas](docs/planejamento/fluxo-de-telas.md).

- Fluxo principal: [`prototipo/gestao-de-shows-prototipo.html`](prototipo/gestao-de-shows-prototipo.html) (baixe e abra no navegador) · [versão publicada](https://claude.ai/artifact/7fbfYPE63XriGUYJ5hrg5z)
- Administração e cadastros: [`prototipo/administracao.html`](prototipo/administracao.html)
- Fonte das telas e mapa das HUs: [`prototipo/`](prototipo/)

## Documentação

**Produto**

| Documento | Conteúdo |
|---|---|
| [Visão do produto](docs/planejamento/visao-do-produto.md) | Visão, personas, escopo e glossário |
| [Histórias de usuário](docs/planejamento/historias/README.md) | Índice dos épicos e das HUs (um arquivo por HU, com critérios de aceite); mapa da administração (menu × telas × HUs) |
| [Roadmap](docs/planejamento/roadmap.md) | Priorização (MoSCoW) e releases |
| [Plano de implementação](docs/planejamento/plano-de-implementacao.md) | Marcos do código da Release 1, estrutura de `app/` e decisões que travam o começo |
| [O que já foi desenvolvido](docs/aplicacao/README.md) | Telas prontas na aplicação, com prints reais, rotas, testes e dados de exemplo |
| [Fluxo de telas](docs/planejamento/fluxo-de-telas.md) | Wireframes da criação de evento, cupom, compra e kits |
| [Administração](docs/planejamento/administracao.md) | Fluxos administrativos, cadastros e matriz de cobertura do protótipo |

**Técnica**

| Documento | Conteúdo |
|---|---|
| [Arquitetura](docs/planejamento/arquitetura.md) | Django + PostgreSQL + API REST; pagamentos pela Cobranca-API |

**Revisões e histórico**

| Documento | Conteúdo |
|---|---|
| [Revisão do MVP](docs/planejamento/revisao-mvp.md) | Situação das prioridades P0/P1, processo, arquitetura aprovada e identidade visual |
| [Revisão HUs × protótipo](docs/planejamento/revisao-hus-prototipo.md) | Matriz HU × tela do MVP, telas que faltam e decisões que não mudam |
| [Revisão de UX](docs/planejamento/revisao-ux.md) | Prioridades de UX por jornada (feito e pendente) e componentes reutilizáveis em Django |
| [Revisão do cadastro de evento](docs/planejamento/revisao-adm-cadastro-evento.md) | Achados do assistente e do painel (feito e pendente), regras a testar e referência Odoo |
| [Revisão da jornada do comprador](docs/planejamento/revisao-comprador.md) | Comprar kit, usar cupons, ver ingressos e abrir o comprovante: correções e pontos para decidir |
| [Revisão do administrador dos kits](docs/planejamento/revisao-adm-kits.md) | Cadastrar, vender, acompanhar e resolver cupons de kit: correções e pontos para decidir |
| [Revisão das HUs](docs/planejamento/revisao-historias.md) | O que falta e o que não deve entrar, com comparação ao Sympla e ao Odoo Eventos |
| [Requisitos não funcionais](docs/planejamento/requisitos-nao-funcionais.md) | Carga, disponibilidade, backup, segurança, LGPD, acessibilidade e monitoramento (propostas para validar) |
| [Modelo de dados](docs/planejamento/modelo-de-dados/README.md) | DER e modelos do banco (Django + PostgreSQL) das HUs do MVP, com o esquema SQL e as regras garantidas pelo banco |
| [UML](docs/planejamento/uml/README.md) | Diagramas PlantUML do MVP: classes (geradas dos modelos), casos de uso, sequência, estados e atividades |
| [Estimativa](docs/planejamento/estimativa.md) | Esforço do MVP em Django, Odoo e APEX: revisão de 09/12/2026 com o escopo atual e, no histórico, a estimativa original usada na escolha da stack |

## Identidade visual

O produto usa a identidade **M&S do Brasil v0.7**, aprovada em 03/12/2026, em arquitetura endossada: o nome do produto vem primeiro e a assinatura M&S aparece no rodapé ("um projeto").

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/paleta-escuro.svg">
  <img src="docs/assets/readme/paleta-claro.svg" alt="Paleta M&S: marinho #0D1B4B, azul #1D4ED8, ciano #06B6D4, ciano escuro #0891B2, tinta #0B1533, apoio #5F6C88, névoa #F4F7FC; funcionais sucesso, alerta, erro e informação" width="100%">
</picture>

- **Tipografia:** Inter Display (títulos), Inter (texto) e JetBrains Mono (códigos e valores)
- **Ação principal:** azul `#1D4ED8`; as cores funcionais (sucesso, alerta, erro, informação) ficam só na interface
- **Kit completo:** [`marca/`](marca/) — assinaturas, favicon, tokens CSS e manual

## Estrutura do repositório

```text
Gestao-de-Shows/
├── app/                código Django: config/ e os 14 módulos (comum, contas, eventos, pedidos, …), testes em tests/
├── docs/
│   ├── planejamento/   visão, HUs, roadmap, arquitetura, estimativa e revisões
│   ├── aplicacao/      o que já foi desenvolvido e o script dos prints
│   └── assets/
│       ├── readme/     banner e paleta deste README
│       ├── telas/      imagens das telas do protótipo, usadas nas HUs
│       └── app/        prints das telas reais da aplicação
├── prototipo/          telas do protótipo e versões navegáveis (fluxo e administração)
└── marca/              kit de marca M&S do Brasil v0.7
docker-compose.yml      web, PostgreSQL, Redis, worker e beat
```

## Referências

- **[Sympla](https://www.sympla.com.br/)** — experiência do comprador, vitrine, lotes, cupons e check-in por app
- **Odoo — módulo Eventos** — estágios, tipos de ingresso, perguntas de inscrição, comunicações agendadas e crachás
- **[Cobranca-API](https://github.com/Maxwbh/cobranca-api)** — Pix, cartão (link C6) e boleto direto na conta da produtora

## Autoria

Desenvolvido por **[@maxwbh](https://github.com/maxwbh)** — **M&S DO BRASIL LTDA** · [www.msbrasil.inf.br](https://www.msbrasil.inf.br)

---

<p>
  <sub>Gestão de Shows · um projeto</sub><br>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="marca/svg/ms-assinatura-horizontal-fundo-escuro.svg">
    <img src="marca/svg/ms-assinatura-horizontal-fundo-claro.svg" alt="M&amp;S do Brasil" height="28">
  </picture>
</p>

<sub>A marca M&S do Brasil não está coberta pela licença do código; veja [marca/TERMOS-DE-USO.md](marca/TERMOS-DE-USO.md).</sub>
