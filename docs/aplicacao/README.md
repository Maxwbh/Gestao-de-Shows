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
| 1 | Imagens do carrossel no Básico ([HU-145](../planejamento/historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)): até 10, capa, ordem, texto alternativo, recusa com motivo, compressão para a web | Feito, sem arrastar e soltar e sem recorte |
| 1 | Etapa 4 Revisar e publicar: resumo, checklist em dois grupos com correção que volta direto à revisão ([HU-143](../planejamento/historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)), publicar agora ou agendar ([HU-012](../planejamento/historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-147](../planejamento/historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md)), público ou só por link ([HU-148](../planejamento/historias/EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md)), venda de kits e venda de ingressos separadas, fechadas, abertas ou por data ([HU-181](../planejamento/historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito |
| 1 | Cupom de lançamento ([HU-130](../planejamento/historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)), prévia Computador/Celular ([HU-142](../planejamento/historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md)), tela "Seu evento está no ar!" e página pública do evento, ainda sem compra | Feito |
| 1 | Tipos de entrada iniciais ([HU-171](../planejamento/historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)): Inteira e quatro meias de exemplo, editáveis | Feito |
| 1 | Salvamento automático, conta de recebimento, painel do evento com Abrir/Fechar venda, compra com Pix, entrega do QR | A fazer |

São 148 testes automáticos, todos passando no CI.

## Telas

### Entrar

Login da equipe pelo e-mail. A sessão dura 8 horas.

![Tela de entrada do painel](../assets/app/APP-01-entrar.png)

### Meus eventos

Lista os eventos que o perfil pode ver, com sessões, local e status. O rascunho mostra a etapa em que parou e leva de volta a ela em `Continuar rascunho`; o agendado mostra quando será publicado; o publicado abre a revisão e as vendas. A busca procura por evento ou local.

![Meus eventos com rascunhos e um evento publicado](../assets/app/APP-02-meus-eventos.png)

### Assistente — 1. Básico

Nome, classificação, descrição e as imagens do carrossel. Ao salvar, o evento nasce como rascunho e o assistente avança.

As imagens: até 10, JPG, PNG ou WebP, até 5 MB, mínimo 1200×600. Arquivo recusado aparece com o motivo (ex.: "8,4 MB, acima de 5 MB") e os botões `Enviar outra versão` e `Descartar`; os outros são enviados. Cada imagem tem `Definir como capa`, setas ↑ ↓, `Excluir` e texto alternativo. O sistema reduz e regrava em WebP.

![Etapa Básico com três imagens](../assets/app/APP-03-basico.png)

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

### Assistente — 4. Revisar e publicar

À esquerda, o resumo (capa, sessões, local, preços com o cupom de lançamento só no tipo em que ele vale) e os atalhos de edição. À direita, o checklist em dois grupos: **Para publicar** (nome e categoria, ao menos 1 imagem, sessões e local) desativa `Publicar evento`; **Para abrir as vendas** (conta de recebimento, kit, ingresso) não bloqueia a publicação. Abaixo, publicar agora ou agendar, visibilidade e as duas vendas, cada uma fechada, aberta ou por data, com o motivo quando não pode abrir. As datas vêm sugeridas a partir da 1ª sessão: kits 90 dias antes por 30 dias, ingressos 39 dias antes.

![Etapa Revisar e publicar](../assets/app/APP-12-revisar.png)

`Corrigir em …` abre a etapa com o campo marcado e a faixa "Corrigindo a partir da revisão"; `Salvar e voltar à revisão` volta direto ao ⓸.

![Básico aberto pelo checklist, com o erro da imagem](../assets/app/APP-16-corrigir-pela-revisao.png)

### Cupom de lançamento

Código (com `Gerar código`), desconto em % ou R$ por ingresso e **Vale para**. Limite de usos e validade ficam em "Mais opções". O resumo mostra o efeito em cada preço antes de salvar; salvar ou fechar volta à revisão.

![Novo cupom com o efeito nos preços](../assets/app/APP-13-cupom.png)

### Pré-visualização

`Pré-visualizar` fica no topo de todas as etapas. A prévia tem a faixa "Pré-visualização — não publicado", o link para a equipe, carrossel, sessões com lugares, estado das vendas e preços com o cupom; não permite compra. No modo Celular, a página aparece numa moldura de 390 px.

![Prévia no computador](../assets/app/APP-14-previa.png)

<img src="../assets/app/APP-15-previa-celular.png" alt="Prévia no modo celular" width="300">

### Evento publicado

Depois de publicar: link do evento, compartilhar no WhatsApp e próximos passos. Se a publicação foi agendada, a tela mostra a data e `Cancelar agendamento`; o worker publica na hora, se o checklist ainda deixar.

![Seu evento está no ar](../assets/app/APP-17-publicado.png)

A página pública (`/e/<slug>/`) abre o evento publicado, público ou só por link. A compra on-line entra na próxima entrega.

![Página pública do evento](../assets/app/APP-18-pagina-do-evento.png)

### No celular

O painel e o assistente se ajustam à largura do celular; tabelas largas rolam na horizontal.

<p>
<img src="../assets/app/APP-10-celular-meus-eventos.png" alt="Meus eventos no celular" width="300">
<img src="../assets/app/APP-11-celular-ingresso.png" alt="Etapa Ingresso no celular" width="300">
<img src="../assets/app/APP-19-celular-revisar.png" alt="Etapa Revisar e publicar no celular" width="300">
</p>

## Rotas

| Rota | Tela |
|---|---|
| `/entrar/`, `/sair/` | Entrar e sair do painel |
| `/painel/eventos/` | Meus eventos |
| `/painel/eventos/novo/` | Assistente, etapa 1 de um evento novo |
| `/painel/eventos/<id>/assistente/1/` a `4/` | Etapas Básico, Data e local, Ingresso e Revisar e publicar; `?revisao=1` abre a etapa para corrigir e voltar à revisão |
| `/painel/eventos/<id>/assistente/4/cupom/` | Novo cupom de lançamento (`cupom/<id>/` edita) |
| `/painel/eventos/<id>/previa/` | Prévia, só para a equipe (`?modo=celular`) |
| `/painel/eventos/<id>/publicado/` | Evento publicado ou agendado |
| `/e/<slug>/` | Página pública do evento publicado |
| `/saude/` | Situação da aplicação, para o monitoramento |
| `/suporte/` | Admin do Django, só para suporte técnico |

As telas funcionam sem JavaScript: cada botão envia o formulário com a sua ação. O HTMX já está incluído para as melhorias de interação.

O worker publica os eventos agendados a cada minuto (`eventos.tasks.publicar_agendados`, no beat). A abertura das vendas por data é calculada na hora, sem tarefa. As imagens enviadas ficam em `MEDIA_ROOT`; em produção, o servidor web ou um armazenamento externo precisa servi-las (a definir no marco 2).

## Dados de exemplo

Em desenvolvimento (`DEBUG` ligado) e com o banco vazio, na pasta `app/`:

```bash
python manage.py migrate
```

```bash
python manage.py dados_demo
```

Cria a usuária Ana (Administradora, `ana@expressar.test` / `senha-demo-123`), os locais UNIFEMM (600 lugares) e Sede da Expressar (120) e três eventos: Festival Expressar 2026 em rascunho na etapa ⓸, com duas sessões, ingresso Inteira + Meia, três imagens e o cupom EXPR10-K7P2 (10%, só Inteira); Recital Infantil Expressar 2026 publicado, com ingresso gratuito e venda aberta; e Festival Expressar 2027, só com a etapa Básico. As imagens são desenhadas pelo próprio comando (sem arte de terceiros).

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
| [`test_publicacao.py`](../../app/tests/test_publicacao.py) | Imagens (recusa com motivo, máximo, capa e ordem), checklist, publicar e agendar com o worker, janelas de venda (requisitos, por data, fechamento manual, auditoria), cupom de lançamento, telas da etapa 4, prévia e página pública |

## Como atualizar os prints

Com o servidor rodando sobre um banco recém-criado com `dados_demo` (o script altera os dados):

```bash
node docs/aplicacao/capturar.js http://localhost:8000 /tmp/prints
```

```bash
python3 prototipo/capturas/otimizar.py /tmp/prints docs/assets/app
```

O script ([`capturar.js`](capturar.js)) usa o Playwright em pt-BR e gera `APP-01` a `APP-19`; o segundo comando reduz os PNGs.
