# O que já foi desenvolvido

Telas que já funcionam na aplicação Django (`app/`), com prints reais. Os dados são fictícios e vêm do comando `dados_demo`. Atualizado em 09/12/2026.

A ordem do trabalho e o que falta estão no [plano de implementação](../planejamento/plano-de-implementacao.md). O protótipo navegável continua sendo a referência de como as telas devem ficar.

## Resumo

| Marco | Parte | Situação |
|---|---|---|
| 0 | Base do projeto: Django 5.2, PostgreSQL 16, Celery + Redis (worker e beat), Docker Compose, CI (lint, migrações em dia, checagem de produção e testes) | Feito |
| 0 | Entrar e sair do painel, rota de saúde `/saude/`, suporte técnico em `/suporte/` | Feito |
| 1 | Perfis de acesso do painel ([HU-005](../planejamento/historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)) | Feito |
| 1 | Meus eventos: lista, busca e `Continuar rascunho` | Feito |
| 1 | Assistente de criação ([HU-140](../planejamento/historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md)), etapas 1 Básico ([HU-010](../planejamento/historias/EP02-gestao-de-eventos/HU-010-criar-evento.md)), 2 Data e local ([HU-015](../planejamento/historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-020](../planejamento/historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) e 3 Ingresso ([HU-030](../planejamento/historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-032](../planejamento/historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-144](../planejamento/historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)) | Feito |
| 1 | Tipos de entrada iniciais ([HU-171](../planejamento/historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)): Inteira e quatro meias de exemplo, editáveis | Feito |
| 1 | Etapa 4 Revisar e publicar, imagens do carrossel, salvamento automático, compra com Pix, entrega do QR | A fazer |

São 110 testes automáticos, todos passando no CI.

## Telas

### Entrar

Login da equipe pelo e-mail. A sessão dura 8 horas.

![Tela de entrada do painel](../assets/app/APP-01-entrar.png)

### Meus eventos

Lista os eventos que o perfil pode ver, com sessões, local e status. O rascunho mostra a etapa em que parou e leva de volta a ela em `Continuar rascunho`. A busca procura por evento ou local.

![Meus eventos com três rascunhos](../assets/app/APP-02-meus-eventos.png)

### Assistente — 1. Básico

Nome, classificação e descrição. Ao salvar, o evento nasce como rascunho e o assistente avança.

![Etapa Básico do assistente](../assets/app/APP-03-basico.png)

### Assistente — 2. Data e local

Cada sessão tem data, horário e local próprios; `Duplicar` copia a sessão e `Remover` só é aceito se ela não tiver vendas. Abaixo, a capacidade do evento em cada local, limitada à do local.

![Etapa Data e local com duas sessões](../assets/app/APP-04-data-e-local.png)

Os erros aparecem junto do campo: sessão com mesma data e horário de outra, data ou horário faltando, capacidade acima da do local.

![Etapa Data e local com erros](../assets/app/APP-05-data-e-local-erros.png)

Um local novo pode ser cadastrado sem sair do assistente.

![Cadastro rápido de local](../assets/app/APP-06-novo-local.png)

### Assistente — 3. Ingresso

Começa por um modelo (Gratuito, Inteira + Meia ou Só inteira), que só preenche o formulário: nada é salvo sem `Salvar ingresso`. O resumo mostra, por sessão, quantos ingressos ficam à venda.

![Etapa Ingresso com um ingresso salvo](../assets/app/APP-07-ingresso.png)

Com o modelo Inteira + Meia: meia por percentual ou valor fixo, tipos de meia aceitos, máximo de meias por sessão (a meia de idoso fica fora do máximo), quantidade por sessão limitada à capacidade, período de vendas e visibilidade. Ingressos salvos podem ser editados, duplicados, excluídos (se não tiverem vendas) e reordenados.

![Etapa Ingresso com o modelo Inteira + Meia](../assets/app/APP-08-ingresso-modelo.png)

Erros de preço e de quantidade acima da capacidade. O alerta de 40% de meias da lei é só aviso: não impede salvar.

![Etapa Ingresso com erros](../assets/app/APP-09-ingresso-erros.png)

### No celular

O painel e o assistente se ajustam à largura do celular; tabelas largas rolam na horizontal.

<p>
<img src="../assets/app/APP-10-celular-meus-eventos.png" alt="Meus eventos no celular" width="300">
<img src="../assets/app/APP-11-celular-ingresso.png" alt="Etapa Ingresso no celular" width="300">
</p>

## Rotas

| Rota | Tela |
|---|---|
| `/entrar/`, `/sair/` | Entrar e sair do painel |
| `/painel/eventos/` | Meus eventos |
| `/painel/eventos/novo/` | Assistente, etapa 1 de um evento novo |
| `/painel/eventos/<id>/assistente/1/` a `4/` | Etapas Básico, Data e local, Ingresso e Revisar e publicar (esta ainda é um aviso de "em breve") |
| `/saude/` | Situação da aplicação, para o monitoramento |
| `/suporte/` | Admin do Django, só para suporte técnico |

As telas funcionam sem JavaScript: cada botão envia o formulário com a sua ação. O HTMX já está incluído para as melhorias de interação.

## Dados de exemplo

Em desenvolvimento (`DEBUG` ligado) e com o banco vazio, na pasta `app/`:

```bash
python manage.py migrate
```

```bash
python manage.py dados_demo
```

Cria a usuária Ana (Administradora, `ana@expressar.test` / `senha-demo-123`), os locais UNIFEMM (600 lugares) e Sede da Expressar (120) e três eventos em rascunho: Festival Expressar 2026, com duas sessões e ingresso; Recital Infantil Expressar 2026; e Festival Expressar 2027, só com a etapa Básico.

## Testes

Na pasta `app/`, com PostgreSQL:

```bash
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py test
```

| Arquivo | O que cobre |
|---|---|
| [`test_regras.py`](../../app/tests/test_regras.py) | Regras que o banco garante: restrições, baixa atômica do estoque, vários cupons num pedido, reserva do pedido, kits, limites do ingresso por sessão, máximo de meias e limite por pedido |
| [`test_pagamento.py`](../../app/tests/test_pagamento.py) | Confirmação × expiração, aviso de pagamento e criação do Pix, com disputa entre conexões ([HU-050](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), [HU-053](../planejamento/historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md)) |
| [`test_eventos.py`](../../app/tests/test_eventos.py) | Perfis, Meus eventos, etapas Básico e Data e local (cenários da HU-015) |
| [`test_ingressos.py`](../../app/tests/test_ingressos.py) | Tipos de entrada iniciais, dinheiro em pt-BR, modelos, validação e lista de ingressos, etapa Ingresso na tela |

## Como atualizar os prints

Com o servidor rodando sobre um banco recém-criado com `dados_demo` (o script altera os dados):

```bash
node docs/aplicacao/capturar.js http://localhost:8000 /tmp/prints
```

```bash
python3 prototipo/capturas/otimizar.py /tmp/prints docs/assets/app
```

O script ([`capturar.js`](capturar.js)) usa o Playwright em pt-BR e gera `APP-01` a `APP-11`; o segundo comando reduz os PNGs.
