# Plano de implementação — Release 1

Criado em 09/12/2026 para começar o código do MVP. Segue a [arquitetura aprovada](arquitetura.md), o [roadmap](roadmap.md), a [estimativa](estimativa.md) e os [requisitos não funcionais](requisitos-nao-funcionais.md).

## Decisões de partida (usuário, 09/12/2026)

| Tema | Decisão |
|---|---|
| Onde fica o código | Neste repositório, na pasta nova `app/` da raiz. `docs/` continua sendo o planejamento |
| Primeiro marco | Venda de ingressos com Pix, de ponta a ponta |
| Interface | Templates Django + HTMX, no mesmo projeto (sem SPA) |
| Stack | Django 5.2 LTS, Python 3.13 e PostgreSQL 16, as mesmas versões dos testes do [modelo de dados](modelo-de-dados/README.md) |
| Worker | Celery com Redis: worker e beat (usuário, 09/12/2026) |

**Ordem das entregas.** A escola vende os kits antes dos ingressos, por isso a [estimativa](estimativa.md#entregas-na-ordem-da-escola) põe a venda de kits como a primeira entrega **em produção**. O primeiro marco de código é a venda de ingressos com Pix porque é a [primeira entrega de ponta a ponta](roadmap.md#release-1--mvp-vender-e-validar-ingressos) do roadmap e monta o núcleo que o kit também usa: pedido, reserva, Pix, confirmação e emissão. Esse marco fica em homologação e **não abre venda ao público**. O que vai para produção primeiro é a entrega A (marcos 1 e 2 juntos), antes da abertura da venda de kits.

## Estrutura do código

```
app/
  manage.py
  config/             settings (base, dev, test, prod), urls, celery.py
  comum/ contas/ configuracoes/ cadastros/ eventos/ ingressos/ kits/ cupons/
  pedidos/ pagamentos/ financeiro/ portaria/ comunicacao/ privacidade/
    models.py         vindo do planejamento
    servicos.py       regras de negócio: as telas e a API só chamam os serviços
    views.py, urls.py, templates/<app>/, tests/
  integracoes/cobranca_api/   cliente da Cobranca-API, com implementação falsa para dev e testes
  templates/          base, componentes HTMX e identidade M&S
  static/
  requirements/       base.in (dependências diretas), base.txt (versões fixas), dev.txt
docker-compose.yml    web, db (PostgreSQL 16), redis, worker e beat do Celery
.github/workflows/    lint, testes no PostgreSQL e checagem de migrações
```

**Reaproveitamento do planejamento (feito no marco 0).** Os 14 módulos saíram de `modelo-de-dados/django/` e foram para [`app/`](../../app/) com os `models.py`, os serviços (`pedidos/servicos.py`, `cupons/servicos.py`, `pagamentos/servicos.py`) e os 54 testes, agora em `app/tests/`. As migrações **entram no Git**. O código vive só em `app/`; os geradores do DER e dos diagramas de classes ficaram em [`modelo-de-dados/`](modelo-de-dados/) e leem os modelos de `app/`.

## Marcos

As durações vêm da [estimativa](estimativa.md) (Django, 1 desenvolvedor sênior). A estimativa não separa os marcos 1 e 2 dentro da entrega A; por isso só a soma aparece.

| Marco | Entrega da estimativa | Dias |
|---|---|---:|
| 0. Base | parte da A | 6 |
| 1. Venda de ingressos com Pix (homologação) | parte da A | 58 (marcos 1 e 2) |
| 2. Kits, cupons de kit e cartão — **vai para produção** | parte da A | |
| 3. Venda de ingressos completa | B | 33 |
| 4. Dia do evento | C | 18 |

### Marco 0 — Base (feito em 09/12/2026)

- Projeto em `app/` com os 14 módulos, settings por ambiente e segredos só por variável de ambiente.
- `docker compose up` sobe web, PostgreSQL 16, Redis e worker; `make test` roda os testes.
- GitHub Actions: lint (ruff), testes no PostgreSQL 16, `makemigrations --check`.
- Modelos, serviços e testes movidos do planejamento; migrações iniciais geradas e versionadas.
- Login com `contas.Usuario` (e-mail) em `/entrar/`, Django Admin em `/suporte/` só para a equipe, layout base com os tokens da M&S e HTMX 2.0.4 servido pela própria aplicação.
- `/saude/` consulta o banco (healthcheck do Compose e do monitor externo); tarefa `comum.tasks.ping` confere o worker.
- Produção: HTTPS obrigatório, cookies seguros, HSTS, `check --deploy` no CI.
- Log em uma linha por evento, sem dados pessoais. Registro de erros: ferramenta a escolher (marco 2).

**Pronto quando:** os 54 testes passam no CI e um ambiente novo sobe com um comando.

**Resultado:** 61 testes (os 54 do modelo e 7 do esqueleto) passam localmente e dentro do contêiner; `docker compose up` sobe os cinco serviços com o web saudável, e o worker executou a tarefa de teste. O CI roda na primeira subida desta branch.

### Marco 1 — Venda de ingressos com Pix

Fluxo da [primeira entrega de ponta a ponta](roadmap.md#release-1--mvp-vender-e-validar-ingressos), sem kits e sem cartão:

1. **Administrador** — cadastro de local e evento pelo assistente ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md), [HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md)), sessões ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)), ingresso Inteira e Meia ([HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md), [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md)), cupom simples ([HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)), publicar e abrir a venda ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)), conta de recebimento ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)) e regras de venda ([HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)).
2. **Comprador** — conta e login ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)), página do evento ([HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md)), carrinho com reserva ([HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)), participantes ([HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)), cupom ([HU-052](historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md)), Pix ([HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md)), pedido gratuito ([HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md)).
3. **Confirmação e entrega** — aviso assinado da Cobranca-API, idempotente ([HU-121](historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)), emissão do QR e e-mail ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)), varredura de falhas ([HU-122](historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md)), "Meus ingressos" ([HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md)).
4. **Worker** — expirar reservas e pagamentos vencidos, abrir e fechar a venda por data.

**Andamento**

| Parte | Situação |
|---|---|
| Perfis de acesso do painel ([HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)): Administrador e Produtor criam eventos; Financeiro, Portaria, suspensos e compradores recebem 403; restrição a eventos permitidos | Feito (09/12/2026) |
| Meus eventos (T01): lista, busca por evento ou local, rascunho com a etapa em que parou e `Continuar rascunho` | Feito (09/12/2026) |
| Assistente, etapa 1 Básico (T02): nome, classificação, descrição; categoria Base criada na instalação | Feito, sem as imagens do carrossel ([HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)) |
| Assistente, etapa 2 Data e local (T03): sessões com `Adicionar`, `Duplicar` e `Remover`, local por sessão, capacidade do evento em cada local, novo local no próprio assistente, avisos de mudança depois de vendas ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) | Feito (09/12/2026) |
| Assistente, etapa 3 Ingresso (T04): modelos Gratuito, Inteira + Meia e Só inteira ([HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)); criar, editar, duplicar, excluir e reordenar; meia por % ou valor fixo, tipos de meia aceitos, máximo de meias por sessão; quantidade limitada à capacidade; período de vendas; visível ou oculto; resumo por sessão ([HU-030](historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md)) | Feito (09/12/2026) |
| Tipos de entrada iniciais ([HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)): Inteira e quatro meias de exemplo (estudante, idoso 60+, PCD e acompanhante, ID Jovem), editáveis no cadastro | Feito (09/12/2026) |
| Imagens do carrossel no Básico ([HU-145](historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md)): até 10, capa, ordem, texto alternativo, recusa com motivo, compressão em WebP | Feito (09/12/2026), sem arrastar e soltar e sem recorte |
| Assistente, etapa 4 Revisar e publicar (T05): checklist em dois grupos com correção que volta à revisão ([HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)); publicar agora ou agendar, com o worker publicando na hora ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md)); público ou só por link ([HU-148](historias/EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md)); venda de kits e de ingressos fechadas, abertas ou por data, com requisitos e auditoria ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito (09/12/2026) |
| Cupom de lançamento ([HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)), prévia Computador/Celular ([HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md)), "Seu evento está no ar!" (T07) e página pública do evento | Feito (09/12/2026) |
| Painel do evento ([HU-100](historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md)): cartões de venda com abrir e fechar, indicadores, vendas por dia, ocupação e vendas por ingresso | Feito (16/12/2026) |
| Participantes ([HU-101](historias/EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md)): busca, filtros, reenvio do ingresso e CSV com auditoria | Feito (16/12/2026), sem perguntas, corrigir nome, cancelar e XLSX |
| Cortesias via cupom ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md)): emitir e enviar, nominal na compra, reenviar, pausar, retomar e cancelar com auditoria | Feito (17/12/2026) |
| Kits do evento ([HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-167](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md)): cadastro, aba Kits, definir desconto, emitir sem cobrança e geração dos cupons | Feito (17/12/2026) |
| Venda do kit na página do evento e Meus kits ([HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md)): Kits e pacotes, compra com aceite das regras, Pix, cupons e Meus kits | Feito (17/12/2026); cartão em 18/12/2026 |
| Portaria do evento ([HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md), [HU-075](historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md)): equipe por evento com validade e revogação, entrada por sessão e ocorrências | Feito (17/12/2026) |
| Tela de check-in ([HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md), [HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)): sessão de trabalho, leitura do QR, recusas com motivo, meia, busca manual, consultar resultado e teste do leitor | Feito (17/12/2026), sem fila offline |
| Onde servir as imagens em produção | A fazer |
| Comprador ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)): criar conta com CPF validado e aceites, confirmação do e-mail, bloqueio após 5 erros, redefinir senha | Feito (10/12/2026), sem login social |
| Vitrine sem busca, página do evento com compra, carrinho do visitante e da conta, cupom por ingresso, reserva, participantes e política, Pix com QR e aviso assinado, expiração no worker, pedido gratuito, Meus ingressos ([HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md), [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md), [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) a [HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md), [HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md), [HU-121](historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)) | Feito (10/12/2026), com o cliente falso da Cobranca-API |
| Emissão do ingresso com QR assinado e PDF, um e-mail por participante, retomada de falhas pelo worker e tela Ingresso para entrada ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md), [HU-122](historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md)) | Feito (10/12/2026) |
| Revisão de UX do assistente, T04 e T05: Ingresso começa com Configurar ingressos ou Configurar depois, modelos dizem o que carregam, essencial + Mais opções, `Salvar ingresso e continuar`; Revisar com pendências por ação e o efeito da publicação junto ao botão ([HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md), [HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md), [HU-144](historias/EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md)) | Feito (10/12/2026) |
| Revisão de UX do assistente, T02 e T03: Básico com nome e capa primeiro, classificação em Mais opções e carrossel só com mais de uma imagem; Data e local começando com uma sessão (data, horário, local) e o limite do local com `Alterar limite` ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)) | Feito (17/12/2026) |
| Fale com a produtora pelo WhatsApp na página do evento, com o Telefone/WhatsApp da Produtora e mensagem com o link do evento ([HU-116](historias/EP12-administracao-do-sistema-e-lgpd/HU-116-fale-com-o-produtor.md)) | Feito (17/12/2026) |
| Evento só idealizado na venda dos kits (usuário, 10/12/2026): publicar e vender kits sem data, local nem capacidade; `Definir depois` na etapa Data e local; "Data e local a definir" na página; sessões passam a ser exigidas só para abrir a venda de ingressos; público esperado pelos kits ao escolher o local; e-mail "Data e local definidos" aos titulares; `Evento.data_local_definidos_em` e o e-mail `data_local_definidos` (10/12/2026; aplicação em 11/12/2026); e-mail "Venda de ingressos aberta" na 1ª abertura e nova tentativa dos avisos pelo worker (11/12/2026) ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito |
| Cliente real da Cobranca-API (`COBRANCA_API=on`): `POST /pix`, cancelamento por `PATCH /pix/{txid}`, evento do gateway com `X-Signature`; o sandbox do C6 é configuração (URL, tenant, token `bapi_`, chave Pix e segredo do evento), não código (usuário, 11/12/2026) | Feito (11/12/2026) |
| Cadastros › Locais com busca pelo CEP ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) e Configurações › Produtora com busca pelo CNPJ ([HU-003](historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)) | Feito (11/12/2026) |
| Configurações › Conta de recebimento ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)): credenciais por `POST /credenciais` (fica só o token `bapi_`), meios, cartão do C6, senha para salvar, `Testar conexão` e auditoria; o token e a chave Pix da tela têm prioridade sobre `COBRANCA_API_TOKEN` e `COBRANCA_CHAVE_PIX` do ambiente | Feito (15/12/2026) |
| Configurações › Equipe ([HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)): convite por e-mail com perfil e eventos, link de uso único por 7 dias, reenviar e cancelar; aceite com conta nova ou existente; mudar perfil e eventos, suspender e reativar; sempre um Administrador ativo; último acesso; auditoria | Feito (18/12/2026) |
| Cartão de crédito pelo link do C6 ([HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)): parcelas com valor, total e acréscimo antes de pagar (CDC), link `POST /checkout` com `juros_por=loja` e parcelas fixas, retorno ao site, confirmação pelo aviso `checkout.atualizado`, link cancelado ao expirar; ingressos e kits | Feito (18/12/2026); a testar no sandbox do C6 |
| Cupons no painel ([HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), [HU-131](historias/EP10-marketing-e-comunicacao/HU-131-tipos-de-desconto.md), [HU-132](historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md), [HU-134](historias/EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md), [HU-135](historias/EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md)): lista com busca e filtros, novo e editar com os quatro tipos, Mais opções (validade, limites, mínimo e máximo de ingressos, tipos, faixas), código e link para divulgar, pausar, retomar e duplicar com auditoria; R$ por pedido e mínimo/máximo na compra | Feito (18/12/2026); geração em massa ([HU-133](historias/EP10-marketing-e-comunicacao/HU-133-geracao-de-cupons-em-massa.md)) também feita; falta o desempenho do cupom ([HU-137](historias/EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md)) |
| Cancelar e reembolsar ([HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md), [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)): o comprador cancela ingressos ou o kit (sem uso dos cupons); até 7 dias da compra e 48 horas antes da sessão é na hora, fora disso vai para análise; Financeiro › Reembolsos com fila, aprovar, recusar com motivo, cartão "Fazer no banco" com comprovante, devolução do Pix pela Cobranca-API com worker e reembolso manual | Feito (19/12/2026) |
| Status, adiar e cancelar evento ([HU-011](historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md), [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), [HU-018](historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md)): status com transições validadas, histórico e beat de Realizado; adiar com nova data por sessão, motivo, prazo do reembolso, cupons estendidos e e-mail; cancelar com nome digitado, vendas bloqueadas, reservas canceladas, reembolso de todos os pagos (Pix automático, cartão na fila), kit só sem uso, e-mail e acompanhamento | Feito (19/12/2026) |
| Registro das HUs que já funcionavam: cartão pelo link do C6 ([HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)), cupons de kit na compra ([HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md), com teste de ponta a ponta) e regras gerais dos cadastros ([HU-177](historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md); falta o formulário em painel lateral) | Feito (19/12/2026) |
| Financeiro › Recebimentos ([HU-080](historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), [HU-081](historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md), [HU-182](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md)): resultado do evento por período (bruta, descontos, pagos, reembolsos, valor pago), por meio e por tipo, recebimentos por pedido com CPF completo e CSV, caixa dos kits por data com público esperado e CSV | Feito (19/12/2026) |
| Configurações de venda ([HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md), [HU-172](historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md), [HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)): regras de venda herdadas pelos eventos, políticas e textos com versões (rascunho, prévia, publicar, histórico), política própria do evento e páginas /termos/ e /privacidade/ | Feito (19/12/2026) |
| E-mails ([HU-173](historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md), [HU-091](historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md)): modelos editáveis com variáveis, prévia, teste, restaurar padrão e personalizados; log de envios por destinatário; e-mails automáticos do evento pelo beat | Feito (19/12/2026) |
| Clientes e pedidos ([HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)): busca, ficha com contato mascarado, consentimentos e pedidos; reenviar ingresso ou cupons, corrigir nome com motivo e abrir reembolso, tudo na auditoria | Feito (19/12/2026) |
| Borderô por sessão ([HU-194](historias/EP16-incentivo-a-cultura/HU-194-bordero-por-sessao.md)): aba Borderô no painel do evento, por sessão ou consolidado; ingressos válidos por tipo e preço, cortesias, reembolsos, resultado da bilheteria e público pelo check-in; PDF para assinar e CSV; Parcial antes do fim da sessão | Feito (19/12/2026) |
| Regerar cupom de kit vazado ([HU-183](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)): buscar cupom de kit na aba Kits; regerar com motivo finaliza o código antigo e manda ao titular um novo com os usos restantes; uso reservado que volta passa para o novo; e-mail "Cupom de kit substituído" e auditoria | Feito (19/12/2026) |
| Compra para várias pessoas e ingressos em meu nome ([HU-059](historias/EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md), [HU-067](historias/EP07-area-do-participante/HU-067-ingressos-em-meu-nome.md)): regras de nome e e-mail, pedido por pessoa (envio, abertura, reenviar), ingressos em nome da participante com e-mail confirmado, convite no e-mail do ingresso e portaria sem acento | Feito (20/12/2026) |
| Corrigir dados do participante ([HU-061](historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md)): nome e e-mail da mesma pessoa com limite e prazo em Regras de venda, QR Code igual, ingresso reenviado, link antigo invalidado com e-mail novo, histórico no pedido | Feito (20/12/2026) |
| Agenda e Carteira ([HU-045](historias/EP05-vitrine-e-descoberta/HU-045-adicionar-ao-calendario.md), [HU-064](historias/EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md)): .ics e links do Google Agenda e do Outlook no e-mail e nas telas, .ics no adiamento e no cancelamento; Carteira do Google e Apple Wallet com o mesmo QR, credenciais cifradas em Configurações › Carteira digital; falta atualizar o passe já salvo | Feito (20/12/2026) |
| Pix Automático do kit ([HU-184](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-184-pix-automatico-do-kit.md)): até 6x mensais no C6, 1ª parcela no QR que autoriza as próximas (Jornada 3), cupons após a 1ª, parcelas agendadas no banco, parcela em atraso suspende os cupons com Pix avulso para pagar; QR composto do C6 ainda não comprovado | Feito (21/12/2026) |
| Desfazer entrada e relatório de check-in ([HU-077](historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md), [HU-103](historias/EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md)): desfazer com motivo pela ocorrência ou busca, ingresso validado de novo, histórico e auditoria; relatório por sessão com pico, faixas de 15 min, recusas à parte e CSV | Feito (21/12/2026) |
| Lote do produtor ([HU-014](historias/EP02-gestao-de-eventos/HU-014-duplicar-evento.md), [HU-013](historias/EP02-gestao-de-eventos/HU-013-modelos-de-evento.md), [HU-034](historias/EP04-ingressos/HU-034-ingresso-oculto-com-codigo.md), [HU-137](historias/EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md)): duplicar evento sem datas, modelos de evento, ingresso oculto com código ou link, desempenho por cupom com CSV | Feito (21/12/2026) |
| Infraestrutura de produção ([deploy](../../deploy/README.md)): VPS com Docker (decisão do usuário); Caddy com HTTPS automático e só a mídia pública; gunicorn, worker e beat com healthcheck; deploy com backup, `check --deploy` e migrações; backup diário conferido e restauração; Sentry sem dados pessoais; log de acesso sem IP e sem query string; CI valida scripts, Compose, Caddyfile e imagem | Feito (19/12/2026) |
| Token `bapi_` cifrado em repouso: Fernet com `DJANGO_CHAVES_CIFRA` (várias chaves para a troca), `recifrar_segredos`, migração que cifra o token já gravado e aviso na checagem de produção | Feito (17/12/2026) |
| Telas reais em todas as HUs desenvolvidas: cada HU com a aplicação feita mostra os prints da aplicação (novos: Esqueci minha senha, Acesso negado, Publicação agendada e Só por link, Pedido gratuito) | Feito (17/12/2026) |
| Revisão de UX, lote 1 — Painel da produtora: cabeçalho próprio sem a área do comprador, topo do evento fixo com seletor de sessão e as abas Visão geral, Sessões e ingressos, Kits e cupons, Participantes e Portaria; faixa vendidos/disponíveis/aguardando/valor pago; abrir e fechar vendas com confirmação do efeito; números alinhados à direita ([HU-100](historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito (17/12/2026) |
| Revisão de UX, 3ª rodada, P0: compra confirmada com a situação real de cada ingresso e agrupada por sessão; falha ao salvar o rascunho com aviso no alto do formulário e estado em cor no topo; Revisar e publicar com "Agora" e "Ao publicar", datas só com "Por data" e botão que diz o que faz ([HU-141](historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito (17/12/2026) |
| Data e hora em dd/mm/aaaa hh:mm (24 h) em todas as telas, e-mails, PDFs, exportações e HUs; campos de texto com máscara no lugar dos campos nativos do navegador ([requisitos não funcionais](requisitos-nao-funcionais.md), [HU-177](historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)) | Feito (17/12/2026) |
| Revisão de UX, 3ª rodada, P1: Entrar e Criar conta como um fluxo que volta à compra (cartão com evento, sessão e quantidade, cupom guardado aplicado ao voltar, recuperar senha sem perder o carrinho, CPF explicado no campo, Mostrar senha, novidades opcional) ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)) | Feito (17/12/2026) |
| Revisão de UX, 4ª rodada, P0: falha ao salvar o rascunho com o erro num só lugar (aviso do alto com Tentar novamente, "⚠ Não salvo" no topo); `Salvar e continuar` grava antes e só avança com a gravação confirmada, senão fica na etapa; protótipo com o mesmo estado (`T02-falha`) ([HU-141](historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Data e local: sessão pronta numa linha com Editar; "Locais deste evento" separa a capacidade máxima do local do limite de venda do evento, editável ao lado do local; no protótipo, a escolha do local fica dentro da sessão aberta (`T03`, `T03-editar`, `T03-novo-local`) ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Revisar e publicar: "Agendar abertura" no lugar de "Por data"; botão com o efeito também para vendas agendadas ("Publicar e agendar venda de ingressos"); no protótipo, o mesmo verbo no botão, o resumo do efeito logo acima dele e sem referência a HU na tela (`T05`) ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Revisar kit: revisão em Preço e quantidade, Cupons e Períodos, com as regras em `Como funcionam os cupons`; no protótipo, `Salvar com venda fechada`; na aplicação, o efeito de `Salvar kit` logo acima do botão (`K02-revisao`) ([HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Vitrine e prévia no celular: `Escolher ingressos` como ação principal na vitrine (protótipo e aplicação); no celular, sessões (uma por linha) e preços logo após título e local; política em `Ver política de cancelamento`, com o aceite na compra (`B01`, `T06-celular`) ([HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md), [HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Compra com cupom: "4 de 5 ingressos com desconto" junto ao total, desconto abaixo de cada ingresso e códigos e saldo em `Ver cupons aplicados` (protótipo e carrinho da aplicação); no celular, `Continuar com 5 ingressos` logo abaixo do total (`K06-cinco`, `K06-cinco-celular`) ([HU-052](historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Ingresso gratuito: com total R$ 0,00, a 3ª etapa e o título passam a Confirmação; no protótipo, `Confirmar ingresso` vem logo após o aceite, na ordem de leitura e de teclado (`K06-gratuito`, `APP-64`) ([HU-120](historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P1 Portaria: `Ler próximo QR Code` devolve o foco à leitura; Já utilizado, Outra sessão e Sem conexão com cor, ícone, selo e orientação próprios (protótipo `P01-ja-usado`, `P01-outra-sessao`, `P01-sem-conexao` e aplicação) ([HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, P2 Compra confirmada e Meus ingressos: `Abrir ingresso` como ação principal por participante e `Baixar PDF` secundária (protótipo `B08`, `K06-confirmado` e aplicação `APP-27`, `APP-28`); e-mail que falhou diz "Tentaremos enviar novamente" ou "Não vamos tentar de novo", conforme a varredura automática ([HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md)) | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, Identidade e ícones: "Gestão de Shows" no cabeçalho com a área (Painel da produtora, Portaria) ou o nome da produtora, M&S no rodapé; ícones Lucide nos menus sempre com texto (Eventos, Meus kits, Meus ingressos, Carrinho, Meus eventos, Portaria, Locais, Produtora, Conta de recebimento); em formulários, ícones só em Falha ao salvar, Tentar novamente e Ingresso disponível | Feito (18/12/2026) |
| Revisão de UX, 4ª rodada, ícones no protótipo: menus do administrador (com o link Portaria) e do comprador e título da Portaria com os mesmos ícones da aplicação, sempre com texto | Feito (18/12/2026) |
| Revisão de UX, 3ª rodada, P1 Participantes: "Quem vai ao evento?", 1º ingresso marcado como dados da conta, `Ir para pagamento` depois do aceite e junto ao total, resumo de erros que aponta o ingresso e o campo (`APP-24`, `APP-24-participantes-erro`) ([HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)) | Feito (18/12/2026) |
| Revisão de UX, 3ª rodada, P1 Local por CEP: grupos Identificação, Endereço, Capacidade e fuso horário e Informações para o público; retorno "Endereço preenchido. Confira os dados e informe o número." junto ao CEP; busca que falha segue para o preenchimento à mão (`APP-39`, `APP-39-local-cep-nao-encontrado`) ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)) | Feito (18/12/2026) |
| Revisão de UX, lote 2 — Meus eventos: próxima sessão + quantidade ("Sessão única", última quando todas passaram), filtros de situação e período (a partir de hoje, próximos 30 dias, só passadas, data a definir), busca e filtros guardados ao voltar de um evento, `Limpar filtros` (`APP-02`, `APP-02-meus-eventos-filtros`; protótipo `T01`, `T01-periodo`) | Feito (18/12/2026) |
| Revisão de UX, lote 3 — Cadastros: sessões resumidas, limite mostra as sessões afetadas, ingresso salvo primeiro com ações agrupadas e resumo com capacidade, limite de venda e limite de meia, kits em Dados → Cupons → Validade com resumo único, lista com situação, preço, vendidos e pendência e `Resolver pendência` junto do motivo | Feito (18/12/2026) |
| Revisão de UX, lote 4 — Comprador no celular: vitrine com busca por evento, local ou cidade; página com `Escolher ingressos` e o menor preço logo abaixo do título; cupom dentro do resumo, com o erro junto do campo; Meus ingressos por evento e sessão, passadas recolhidas e pedidos em andamento no alto (`APP-20-celular-vitrine-busca`, `APP-21-celular-pagina-topo`, `APP-23-celular-carrinho-cupom`, `APP-28-celular-meus-ingressos`) | Feito (18/12/2026) |
| Protótipo com os lotes 3 e 4: `T03` com as sessões afetadas pelo limite, `T04-lista` com ações agrupadas e o resumo dos três limites, `K01` com Pendência e `Resolver pendência`, `K02` em etapas, `B01-busca`, cupom no resumo (`B10`, `K06`) e `B08` por sessão | Feito (18/12/2026) |
| Informações do local na página do evento: Acessibilidade, Estacionamento e Observações do cadastro do local, no bloco Local, só as preenchidas; o cadastro avisa onde aparecem ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md), [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md)) | Feito (18/12/2026) |
| Página do evento comparada com o exemplo do Sympla (usuário, 15/12/2026): total na caixa de compra, botões − e +, política do evento, local com `Ver no mapa`, "Sobre o produtor" e formas de pagamento da Conta de recebimento, com só o maior número de parcelas ([HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md)) | Feito (15/12/2026) |
| Salvamento automático do rascunho nas etapas Básico, Data e local e Ingresso ([HU-141](historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md)): "Salvo às", falha com `Tentar novamente`, publicado não salva sozinho | Feito (15/12/2026) |
| `Tenho um cupom` também no Pagamento | Feito (17/12/2026), antes de gerar o Pix |

Os cenários Gherkin da [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) viraram testes em [`app/tests/test_eventos.py`](../../app/tests/test_eventos.py) (27 testes); os da etapa Ingresso, em [`app/tests/test_ingressos.py`](../../app/tests/test_ingressos.py). A etapa 4 e as imagens, em [`app/tests/test_publicacao.py`](../../app/tests/test_publicacao.py); a compra, em [`app/tests/test_compra.py`](../../app/tests/test_compra.py); o cliente da Cobranca-API, em [`app/tests/test_cobranca_api.py`](../../app/tests/test_cobranca_api.py). A conta de recebimento, em [`app/tests/test_conta_recebimento.py`](../../app/tests/test_conta_recebimento.py). A página do evento, em [`app/tests/test_pagina_evento.py`](../../app/tests/test_pagina_evento.py). O salvamento automático, em [`app/tests/test_rascunho.py`](../../app/tests/test_rascunho.py). São 302 testes no total. Os prints das telas prontas estão em [O que já foi desenvolvido](../aplicacao/README.md).

**Pronto quando:** em homologação, um pedido com duas sessões e cupom é pago no sandbox do banco e o QR chega por e-mail; os testes de disputa pela última vaga, aviso repetido e reprocessamento da entrega passam.

**Sem o sandbox do banco:** o cliente falso da Cobranca-API simula o QR e o aviso assinado, para o marco não parar. O cliente real já existe; ligar o sandbox é configuração (`COBRANCA_API=on` e as variáveis do `.env.exemplo`), e o teste real nele continua sendo condição de pronto.

### Marco 2 — Kits, cupons de kit e cartão (entrega A, produção)

EP14 do MVP ([HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a [HU-183](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)), cartão pelo link do C6 ([HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)), equipe e perfis ([HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)), cadastros do EP15, auditoria ([HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)), consentimentos ([HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md)), backup, monitoramento e ambiente de produção.

**Pronto quando:** a escola vende kits em produção, antes da data de abertura da venda de kits.

### Marco 3 — Venda de ingressos completa (entrega B)

Cupons promocionais completos (EP10), vitrine ([HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md)), cortesias ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md)), cancelamento e reembolsos ([HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md), [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)), financeiro (EP09), painéis (EP11) e comunicações agendadas ([HU-091](historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md)).

**Pronto quando:** está em produção antes da abertura da venda de ingressos.

### Marco 4 — Dia do evento (entrega C)

Check-in por QR e manual ([HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md), [HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md), [HU-075](historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md)), equipe da portaria ([HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md)), teste de carga com 300 usuários, acessibilidade WCAG 2.1 AA e ensaio no local.

## Definição de pronto de cada HU

- Os cenários Gherkin da HU viram testes automatizados.
- Regras de estoque, cupom e pagamento têm teste de concorrência no PostgreSQL (duas conexões, como em `tests_pagamento.py`).
- A tela segue o protótipo e funciona em 360 px de largura.
- Migração versionada; o CI passa.
- Se a regra mudou, a HU, o modelo de dados e a UML são atualizados no mesmo PR.

## Fluxo de trabalho

- Uma branch e um PR por HU ou por grupo pequeno de HUs; revisão antes do merge na `main`.
- Ambientes: local (Docker Compose), homologação (sandbox do banco) e produção.
- Versões das dependências fixas; atualizações de segurança revistas a cada mês.

## Decisões que travam o começo

| Decisão | Precisa estar decidida antes de | Situação |
|---|---|---|
| ~~Worker: Celery ou Django-Q~~ | Marco 1 (expiração e emissão) | Decidido: Celery com Redis (09/12/2026) |
| ~~Hospedagem da aplicação~~ | Homologação do marco 1 | Decidido: VPS com Docker (19/12/2026, [deploy](../../deploy/README.md)) |
| Hospedagem da Cobranca-API | Homologação do marco 1 | Em aberto |
| Convênio e sandbox do banco (C6 recomendado) | Pronto do marco 1 | Em aberto (item 2) |
| Domínio de e-mail com SPF, DKIM e DMARC | Homologação do marco 1 | Em aberto |
| ~~Ferramenta de registro de erros~~ | Marco 2 (produção) | Decidido: Sentry, sem dados pessoais (19/12/2026) |
| Monitor externo do `/saude/` | Marco 2 (produção) | Em aberto |
| Prazo de guarda dos dados (jurídico) | Marco 2 (produção) | Em aberto |

## Primeiros passos

Como rodar: veja o [README](../../README.md#como-rodar).

1. ~~Criar `app/` com o esqueleto do marco 0 e o Docker Compose.~~ Feito.
2. ~~Copiar os modelos, serviços e testes do planejamento; gerar e versionar as migrações.~~ Feito.
3. ~~Ligar o CI e confirmar os testes verdes.~~ Feito.
4. Começar o marco 1 pelo cadastro do evento (o administrador vem primeiro, como no [roadmap](roadmap.md)).
5. Pedir já o acesso ao sandbox do banco: é o maior risco de prazo ([estimativa](estimativa.md#riscos-que-mexem-no-número)).
