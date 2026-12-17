<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/banner-escuro.svg">
  <img src="docs/assets/readme/banner-claro.svg" alt="Gestão de Shows: venda de ingressos, kits e check-in para uma produtora" width="100%">
</picture>

# Gestão de Shows

**Venda kits para financiar o espetáculo, comercialize ingressos e organize a entrada do público em um só lugar.**

O Gestão de Shows é desenvolvido pela **M&S do Brasil** para escolas de dança e produtoras que organizam seus próprios eventos. A escola pode abrir a venda de kits enquanto o espetáculo ainda está em planejamento e usar a procura para escolher um espaço adequado antes de abrir a venda de ingressos.

[**Conheça o protótipo navegável**](https://claude.ai/artifact/7fbfYPE63XriGUYJ5hrg5z) · [**Veja as telas da aplicação**](docs/aplicacao/README.md) · [**Rode localmente**](#rode-localmente) · [**Consulte o roadmap**](docs/planejamento/roadmap.md)

![MVP em desenvolvimento](https://img.shields.io/badge/status-MVP%20em%20desenvolvimento-0D1B4B?style=flat-square)
![Django e PostgreSQL](https://img.shields.io/badge/stack-Django%20%2B%20PostgreSQL-1D4ED8?style=flat-square)
![HTMX](https://img.shields.io/badge/interface-HTMX-0891B2?style=flat-square)

> [!NOTE]
> A branch `planejamento` já inclui a aplicação Django com cadastro e publicação de eventos, venda de kits, checkout, emissão de ingresso e check-in. O Pix funciona com banco simulado na demonstração. A integração com a Cobranca-API tem cliente implementado e a configuração do sandbox bancário segue pendente. [Status da implementação](docs/aplicacao/README.md)

## Do primeiro kit à entrada do público

1. **Publique o espetáculo pelo nome.** A página pode exibir **Data e local a definir** enquanto a escola apresenta o projeto e vende kits para financiar a produção.
2. **Planeje com base na procura.** Acompanhe kits vendidos e usos de cupons disponíveis para estimar o público, escolher o local e cadastrar as sessões.
3. **Abra a venda de ingressos.** O comprador escolhe a sessão, informa os participantes e confere o total. Os cupons de kit são aplicados à Inteira e podem cobrir até 100% do preço. A compra do kit gera cupons para uso futuro, sem reserva de lugar.
4. **Receba o público.** Após a confirmação do pedido, o ingresso fica disponível com QR Code. A equipe da portaria pode ler o código, consultar o participante manualmente e identificar ingressos já utilizados.

O festival da **Escola de Dança Expressar**, em Sete Lagoas (MG), é o caso de referência para essa jornada. [Visão do produto](docs/planejamento/visao-do-produto.md)

## Veja o produto

| Painel da produtora | Página do evento |
|---|---|
| ![Painel com indicadores de venda e ocupação por sessão](docs/assets/app/APP-43-painel-do-evento.png) | ![Oferta de kits na página pública do evento](docs/assets/app/APP-57-kits-na-pagina.png) |
| Acompanhe vendas, ocupação por sessão e operações da portaria. | Apresente o preço do kit, os cupons e as condições de uso antes da compra. |

As imagens são da aplicação Django com dados fictícios. A galeria também mostra o assistente de cadastro, o checkout Pix e as telas de entrada. [Galeria da aplicação](docs/aplicacao/README.md)

Se preferir testar o protótipo sem instalar o ambiente Django, baixe o HTML e abra no navegador. [Fluxo principal](prototipo/gestao-de-shows-prototipo.html) · [Painel administrativo](prototipo/administracao.html)

## Recursos por perfil

| Perfil | O que encontra |
|---|---|
| **Produtora** | Assistente de criação, publicação imediata ou agendada, vendas de kits e ingressos com controles separados, cupons, cortesias e acompanhamento por sessão. |
| **Comprador** | Carrinho, checkout em três etapas, aplicação de cupom por ingresso, **Meus kits** e **Meus ingressos** com PDF e QR Code. |
| **Portaria** | Validação por sessão, leitura do QR Code, busca manual e registro de ocorrências. |

O projeto integra pagamentos pela [Cobranca-API](https://github.com/Maxwbh/cobranca-api), com recebimento na conta da produtora. Confira os meios disponíveis e o estágio da integração no [guia da aplicação](docs/aplicacao/README.md).

## Rode localmente

Na raiz da branch `planejamento`, com Docker e Docker Compose:

```bash
cp .env.exemplo .env
docker compose up --build
```

Depois que o serviço `web` iniciar, carregue os dados de demonstração em um banco de desenvolvimento vazio:

```bash
docker compose exec web python manage.py dados_demo
```

Abra [localhost:8000](http://localhost:8000). Para criar um usuário local da equipe, use `docker compose exec web python manage.py createsuperuser`.

Sem Docker, use Python 3.13 e PostgreSQL 16. Na pasta `app/`, instale `requirements/dev.txt`, configure o ambiente e execute `python manage.py migrate` e `python manage.py runserver`. Na raiz, `make test` executa os testes e `make lint` verifica o código. [Rotas e dados de demonstração](docs/aplicacao/README.md)

## Arquitetura e próximos passos

O backend é um **monólito modular em Django**, com PostgreSQL, templates Django e HTMX, API REST com Django REST Framework e Celery + Redis para tarefas em segundo plano. O Docker Compose reúne os serviços de desenvolvimento e o GitHub Actions verifica código, migrações e testes. [Arquitetura](docs/planejamento/arquitetura.md)

| Release | Escopo |
|---|---|
| **1 · MVP em desenvolvimento** | Cadastro, venda de kits e ingressos, pagamentos, emissão e portaria. |
| **2 · Operação profissional** | Boleto, transferência de ingresso, fila virtual e conciliação bancária. |
| **3 · Mapa e setores** | Mapa do espaço, setores, lugares numerados e lista de espera. |

Veja os critérios por release no [roadmap](docs/planejamento/roadmap.md) e a ordem de entrega no [plano de implementação](docs/planejamento/plano-de-implementacao.md).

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

O projeto usa a identidade **M&S do Brasil v0.7**. [Kit de marca](marca/)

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

<sub>Os termos de uso da marca M&S do Brasil estão em [marca/TERMOS-DE-USO.md](marca/TERMOS-DE-USO.md).</sub>
