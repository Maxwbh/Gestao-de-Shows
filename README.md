<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/imagens/readme/banner-escuro.svg">
  <img src="docs/imagens/readme/banner-claro.svg" alt="Gestão de Shows: venda de ingressos, kits e check-in para uma produtora" width="100%">
</picture>

# Gestão de Shows

**Publique eventos, venda ingressos e organize o check-in em um só lugar.**

O Gestão de Shows é desenvolvido pela **M&S do Brasil** para escolas de dança e produtoras. A plataforma reúne divulgação de eventos, vendas online e credenciamento do público.

[**Veja os recursos**](#recursos-por-perfil) · [**Rode localmente**](#rode-localmente)

![MVP em desenvolvimento](https://img.shields.io/badge/status-MVP%20em%20desenvolvimento-0D1B4B?style=flat-square)
![Django e PostgreSQL](https://img.shields.io/badge/stack-Django%20%2B%20PostgreSQL-1D4ED8?style=flat-square)
![HTMX](https://img.shields.io/badge/interface-HTMX-0891B2?style=flat-square)

> [!NOTE]
> A branch `planejamento` já inclui a aplicação Django com cadastro e publicação de eventos, venda de kits, checkout, emissão de ingresso e check-in. O Pix funciona com banco simulado na demonstração. A integração com a Cobranca-API tem cliente implementado e a configuração do sandbox bancário segue pendente.

## Recursos por perfil

| Perfil | O que encontra |
|---|---|
| **Produtora** | Assistente de criação, publicação imediata ou agendada, vendas de kits e ingressos com controles separados, cupons, cortesias e acompanhamento por sessão. |
| **Comprador** | Carrinho, checkout em três etapas, aplicação de cupom por ingresso, **Meus kits** e **Meus ingressos** com PDF e QR Code. |
| **Portaria** | Validação por sessão, leitura do QR Code, busca manual e registro de ocorrências. |

O projeto integra pagamentos pela [Cobranca-API](https://github.com/Maxwbh/cobranca-api), com recebimento na conta da produtora. 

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

Sem Docker, use Python 3.13 e PostgreSQL 16. Na pasta `app/`, instale `requirements/dev.txt`, configure o ambiente e execute `python manage.py migrate` e `python manage.py runserver`. Na raiz, `make test` executa os testes e `make lint` verifica o código.

## Produção

Numa VPS com Docker: Caddy com HTTPS automático, gunicorn, worker e beat do Celery, PostgreSQL e Redis, backup diário e erros no Sentry sem dados pessoais. O passo a passo está em [`deploy/`](deploy/README.md).

## Arquitetura e próximos passos

O backend é um **monólito modular em Django**, com PostgreSQL, templates Django e HTMX, API REST com Django REST Framework e Celery + Redis para tarefas em segundo plano. O Docker Compose reúne os serviços de desenvolvimento e o GitHub Actions verifica código, migrações e testes.

| Release | Escopo |
|---|---|
| **1 · MVP em desenvolvimento** | Cadastro, venda de kits e ingressos, pagamentos, emissão e portaria. |
| **2 · Operação profissional** | Boleto, transferência de ingresso, fila virtual e conciliação bancária. |
| **3 · Mapa e setores** | Mapa do espaço, setores, lugares numerados e lista de espera. |

## Estrutura do repositório

| Pasta | O que é |
|---|---|
| [`app/`](app/) | A aplicação Django (código, templates, testes) |
| [`deploy/`](deploy/README.md) | Produção numa VPS: Compose, Caddy, deploy, backup e restauração |
| [`docs/planejamento/`](docs/planejamento/) | Visão do produto, HUs, requisitos, arquitetura, modelo de dados, UML, plano, revisões e [roteiro de homologação](docs/planejamento/homologacao.md) |
| [`docs/aplicacao/`](docs/aplicacao/README.md) | O que já foi desenvolvido, com as telas reais e o script que as captura |
| [`docs/manuais/`](docs/manuais/README.md) | Manual do usuário de cada perfil (Administrador, Produtor, Financeiro, Portaria, Bilheteria e Cliente) e o FAQ |
| [`docs/imagens/`](docs/imagens/README.md) | Todas as imagens: telas reais (`aplicacao/`), telas do protótipo (`prototipo/`, `prototipo-administracao/`) e as do README |
| [`prototipo/`](prototipo/README.md) | Os três protótipos (canvas navegável, assistente autônomo e demonstração da administração) e os scripts de captura |
| [`marca/`](marca/) | Kit de marca M&S do Brasil v0.7 |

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
