# Arquitetura — Django primeiro, depois APEX

**Decisão (03/12/2026):** entregar **um produto em Django** e, depois, **migrar para Oracle APEX**.

- **Fase 1 — Django:** Django + PostgreSQL + API REST (Django REST Framework). É o produto que vai para a produtora.
- **Fase 2 — APEX:** Oracle Database + PL/SQL + **APEX** + ORDS, sem licença paga. Substitui o Django e serve de vitrine do conhecimento em APEX da M&S do Brasil.

As duas fases usam a mesma base (seção 1) para que a migração troque a tecnologia sem mudar o produto.

As duas fases recebem pela **[Cobranca-API](https://github.com/Maxwbh/cobranca-api)**, atendem **uma única produtora** e não usam licença Oracle paga.

**Porte esperado:** 2 eventos por ano, cerca de 400 pessoas por evento (cerca de 800 ingressos por ano). Nesse volume, qualquer uma das fases roda folgada em infraestrutura gratuita ou barata.

## 1. Base comum às duas fases

O que é escrito **uma vez** e vale para as duas:

| Peça | Onde fica | Por que é comum |
|---|---|---|
| Histórias de usuário, fluxos, protótipo | `docs/`, `prototipo/` | O produto é o mesmo |
| Modelo de dados lógico | `docs/planejamento/modelo-de-dados.md` (a criar) | Mesmas entidades e restrições; cada frente gera o seu DDL |
| Regras de negócio com cenários Gherkin | HUs | Os mesmos cenários viram testes nas duas fases (pytest e utPLSQL) |
| **Contrato da API REST** (OpenAPI) | `api/openapi.yaml` (a criar) | ORDS e DRF implementam o **mesmo contrato**; o mapa de assentos e o check-in funcionam com qualquer back-end |
| Componente do mapa de assentos (JavaScript) | `frontend/mapa/` | Usado no Django (template) e depois no APEX (região) |
| PWA de check-in | `frontend/checkin/` | Fala só com a API REST |
| Pagamentos | Cobranca-API | Mesmas chamadas; Oracle pelo pacote PL/SQL de exemplo, Django por HTTP |
| Identidade visual | `marca/` | Tokens do kit M&S v0.7 no tema do APEX e no CSS do Django |

```mermaid
flowchart TB
  subgraph COMUM["Base comum"]
    HU["HUs + cenários Gherkin"]
    MOD["Modelo de dados lógico"]
    OAS["Contrato OpenAPI"]
    JS["Mapa de assentos (JS)<br/>PWA de check-in"]
  end
  subgraph ORA["Fase 2 · Oracle APEX"]
    APEX["APEX<br/>painel, vitrine, checkout"]
    ORDS["ORDS<br/>API REST + webhook"]
    PLSQL["Pacotes PL/SQL<br/>regras de negócio"]
    ODB[("Oracle Database<br/>Free / Always Free")]
  end
  subgraph DJ["Fase 1 · Django"]
    TPL["Templates + HTMX<br/>painel, vitrine, checkout"]
    DRF["DRF<br/>API REST + webhook"]
    APPS["Apps de domínio<br/>regras de negócio"]
    PG[("PostgreSQL")]
  end
  COB["Cobranca-API<br/>Pix · cartão C6 · conciliação"]
  MOD --> PLSQL
  MOD --> APPS
  OAS --> ORDS
  OAS --> DRF
  JS --> ORDS
  JS --> DRF
  APEX --> PLSQL --> ODB
  ORDS --> PLSQL
  TPL --> APPS --> PG
  DRF --> APPS
  PLSQL --> COB
  APPS --> COB
  COB -->|"evento assinado"| ORDS
  COB -->|"evento assinado"| DRF
```

## 2. Fase 2 — Oracle APEX (destino da migração)

| Componente | Tecnologia | Papel |
|---|---|---|
| Banco | Oracle Database Free (servidor próprio) ou Autonomous Database Always Free (Oracle Cloud) | Sem licença paga |
| Regras | Pacotes PL/SQL (nomenclatura PT-BR + Trivadis) | Estoque, reservas, cupons, kits, pedidos, emissão |
| Telas | APEX 26.2 (Universal Theme com os tokens M&S) | Painel do administrador, vitrine, checkout, relatórios |
| API | ORDS | Contrato OpenAPI comum + recebimento dos eventos da Cobranca-API |
| Pagamentos | Pacote `cobranca_api_pkg` dos exemplos da Cobranca-API (`examples/oracle`, `examples/apex`) | Pix, link de cartão, consulta |
| Tarefas | `DBMS_SCHEDULER` | Expirar reservas, lembretes, liberar cota PCD |
| E-mail | `APEX_MAIL` | Confirmação, ingressos, lembretes |
| Entrega | SQLcl + Liquibase, export do APEX dividido em arquivos, no Git | Promoção entre ambientes |

**A confirmar antes de produção:** se a licença do Oracle Database Free permite uso em produção; e, no Always Free, a política de desligamento por falta de uso (com 2 eventos por ano o banco fica parado por meses).

## 3. Fase 1 — Django (produto entregue primeiro)

| Componente | Tecnologia | Papel |
|---|---|---|
| Banco | PostgreSQL | Fonte de verdade |
| Regras | Apps de domínio Django (eventos, locais, vendas, preços, kits, pagamentos, emissão, portaria) | Mesmas regras da frente Oracle |
| Telas | Templates do Django + HTMX | Painel, vitrine, checkout |
| API | Django REST Framework + drf-spectacular | Contrato OpenAPI comum + eventos da Cobranca-API |
| Pagamentos | Cliente HTTP da Cobranca-API | Pix, link de cartão, consulta |
| Tarefas | Celery ou Django-Q + Redis | Expirar reservas, e-mails, lembretes |
| Entrega | Docker Compose (Django, PostgreSQL, Redis, Cobranca-API), GitHub Actions | |

## 4. Pagamentos com a Cobranca-API (igual nas duas fases)

| Necessidade | Recurso da Cobranca-API | Observação |
|---|---|---|
| Pix do pedido (HU-053) | `POST /pix` (cobrança imediata com QR) e consulta por `txid` | C6, Sicoob e Inter |
| Cartão (HU-054) | `POST /checkout`: **link de pagamento hospedado no banco** (crédito/débito, parcelas, Pix no mesmo link) | Hoje só no **C6**. O cartão é digitado no site do banco |
| Confirmação (HU-056) | Webhook do banco → Cobranca-API → **evento assinado (HMAC)**, com fila de reenvio | Gravar a chave do evento para nunca confirmar duas vezes |
| Não cobrar duas vezes | Cabeçalho `Idempotency-Key` | Usar o número do pedido |
| Reembolso Pix (HU-063) | Devolução Pix (`PUT /pix/recebidos/{e2eid}/devolucao/{id}`) | |
| Conciliação (EP09) | `GET /conciliacao/recebiveis` e `/transacoes` | |
| Uma única produtora | Um `tenant_id` fixo + cofre de credenciais | Dinheiro direto na conta da produtora |

**Pontos de atenção**
1. **Link de cartão × reserva do lugar:** o link vale 7 dias e a reserva, minutos. Ao expirar a reserva, cancelar o link (`DELETE /checkout/{id}`); pagamento que chegar depois vai para tratamento financeiro.
2. **Estorno de cartão:** não existe rota na Cobranca-API (só devolução de Pix e cancelamento do link). Necessário para o arrependimento em 7 dias e para evento cancelado.
3. **Cartão depende do C6:** sem convênio, só Pix.

## 5. Regras técnicas do núcleo (as duas fases seguem)

| Tema | Regra | Oracle | Django |
|---|---|---|---|
| Disputa pelo assento | Restrição única (sessão, assento) para reserva ativa ou ingresso | Índice único + `SELECT ... FOR UPDATE` | Constraint única + `select_for_update` |
| Estoque de área livre e kits | Baixa condicional atômica | `UPDATE ... WHERE disponivel >= :n` | `F()` + filtro em `transaction.atomic` |
| Reserva no checkout | Expira em 5 min (configurável) e devolve o saldo | `DBMS_SCHEDULER` | Tarefa Celery |
| Resgate de cupom de kit | Um cupom vira um ingresso, uma única vez | Índice único | Constraint única |
| Eventos de pagamento | Chave única por evento recebido | Tabela + índice único | Tabela + constraint |
| Ingresso | QR com identificador + assinatura HMAC | `DBMS_CRYPTO` | `hmac` |
| Valores e datas | Decimal/centavos; datas com fuso | `NUMBER`, `TIMESTAMP WITH TIME ZONE` | `Decimal`, `DateTimeField` com fuso |
| LGPD | CPF e telefone protegidos; auditoria | Criptografia/mascaramento + tabela de auditoria | Campo cifrado + auditoria |

## 6. Plano: Django agora, APEX depois

```mermaid
flowchart LR
  F1["Fase 1 · Django<br/>MVP em produção"] --> E1["1º evento<br/>vendido no Django"]
  E1 --> F2["Fase 2 · APEX<br/>construído no intervalo<br/>entre eventos"]
  F2 --> T["Ensaio da migração<br/>dados + testes Gherkin<br/>nas duas"]
  T --> C["Virada<br/>depois de um evento fechado,<br/>antes de abrir as vendas do próximo"]
  C --> E2["Próximo evento<br/>vendido no APEX"]
  E2 --> D["Django desligado<br/>após o evento"]
```

**Por que dá certo com 2 eventos por ano:** há meses sem vendas entre um evento e outro. A virada acontece nesse intervalo, sem rodar os dois sistemas em paralelo com vendas abertas. O Django fica pronto para voltar até o primeiro evento no APEX terminar.

**O que não muda na virada**
- O endereço da vitrine e os links de cupom (mesmo domínio).
- O contrato da API: o mapa de assentos e o check-in no celular continuam iguais; só muda o servidor por trás.
- Os ingressos já emitidos: o QR usa HMAC-SHA256 com a mesma chave, que o `DBMS_CRYPTO` também valida.
- A Cobranca-API: só troca o endereço para onde ela manda os avisos de pagamento.

### 6.1 Regras para o Django já nascer migrável

| Regra | Motivo |
|---|---|
| Modelo de dados lógico documentado antes do código; nomes de tabela e coluna em PT-BR, `snake_case`, definidos explicitamente (`db_table`) | O mesmo modelo vira o DDL Oracle sem tradução |
| Evitar recursos só do PostgreSQL (`ArrayField`, consultas pesadas em `JSONField`, restrições únicas com condição) ou registrar o equivalente Oracle de cada um | Restrição com condição vira índice único baseado em função no Oracle |
| Não diferenciar texto vazio de nulo | O Oracle trata `''` como `NULL` |
| Booleanos como 0/1 | O Oracle 19c não tem `BOOLEAN` em tabela |
| Regras de negócio numa camada de serviços, nunca em views ou templates | Cada serviço vira um procedimento de pacote PL/SQL |
| Cenários Gherkin das HUs como testes automatizados | Os mesmos cenários validam o APEX (utPLSQL) antes da virada |
| Toda chamada à Cobranca-API guarda `txid`, `Idempotency-Key` e o evento recebido | A conciliação continua depois da migração |
| Exportação de dados versionada (script de carga para Oracle) testada a cada release | A virada vira rotina, não projeto |

**Ponto de atenção — senhas.** O Django guarda senhas com PBKDF2. O APEX não valida esse formato por padrão. Opções: esquema de autenticação próprio no APEX que valide PBKDF2 em PL/SQL, ou pedir redefinição de senha no primeiro acesso. Com compras como convidado e login por e-mail, o impacto é pequeno.

Esforço estimado de cada fase em [estimativa.md](estimativa.md).

## 7. Organização do repositório

```
docs/                    planejamento comum
prototipo/               protótipo navegável
marca/                   kit de marca M&S
api/openapi.yaml         contrato comum
frontend/                mapa de assentos (JS) e PWA de check-in
oracle/                  fase 2
  db/                    DDL, pacotes, changelog Liquibase
  apex/                  export dividido do APEX
  ords/                  módulos REST
django/                  fase 1
  gestao_shows/          projeto e apps de domínio
  docker-compose.yml
```

## 8. Decisões em aberto

1. Hospedagem do Django e da Cobranca-API na fase 1.
2. Fase 2: Oracle Database Free em servidor próprio ou Always Free na Oracle Cloud (confirmar os termos de cada um).
3. Banco do Pix e convênio C6 para cartão.
4. Taxa de conveniência: cobrar ou não.
5. Quando começar a fase 2: depois do 1º evento no Django (sugerido) ou já em paralelo.

## Histórico

1. Primeira versão: quatro opções comparadas (Oracle completo, híbrida Oracle, Odoo 20, aplicação própria), com recomendação da híbrida Oracle.
2. A revisão do MVP recomendou Django + PostgreSQL; decidido Django sem Oracle.
3. Com o porte confirmado (2 eventos por ano, 400 pessoas) e o interesse em mostrar APEX, o projeto passou a ter duas frentes.
4. Decidido (03/12/2026): entregar primeiro em Django e depois migrar para APEX.
