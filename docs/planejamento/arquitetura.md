# Arquitetura — duas frentes: Oracle e Django

**Situação (02/12/2026):** o projeto segue em **duas frentes** sobre a mesma base de negócio:

- **Frente Oracle:** Oracle Database + PL/SQL + **APEX** + ORDS. Vitrine do conhecimento em APEX da M&S do Brasil.
- **Frente Django:** Django + PostgreSQL + API REST (Django REST Framework).

As duas recebem pela **[Cobranca-API](https://github.com/Maxwbh/cobranca-api)**, atendem **uma única produtora** e não usam licença Oracle paga.

**Porte esperado:** 2 eventos por ano, cerca de 400 pessoas por evento (cerca de 800 ingressos por ano). Nesse volume, qualquer uma das frentes roda folgada em infraestrutura gratuita ou barata.

## 1. Base comum às duas frentes

O que é escrito **uma vez** e vale para as duas:

| Peça | Onde fica | Por que é comum |
|---|---|---|
| Histórias de usuário, fluxos, protótipo | `docs/`, `prototipo/` | O produto é o mesmo |
| Modelo de dados lógico | `docs/planejamento/modelo-de-dados.md` (a criar) | Mesmas entidades e restrições; cada frente gera o seu DDL |
| Regras de negócio com cenários Gherkin | HUs | Os mesmos cenários viram testes nas duas frentes (utPLSQL e pytest) |
| **Contrato da API REST** (OpenAPI) | `api/openapi.yaml` (a criar) | ORDS e DRF implementam o **mesmo contrato**; o mapa de assentos e o check-in funcionam com qualquer back-end |
| Componente do mapa de assentos (JavaScript) | `frontend/mapa/` | Usado dentro do APEX (região) e dentro do Django (template) |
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
  subgraph ORA["Frente Oracle"]
    APEX["APEX<br/>painel, vitrine, checkout"]
    ORDS["ORDS<br/>API REST + webhook"]
    PLSQL["Pacotes PL/SQL<br/>regras de negócio"]
    ODB[("Oracle Database<br/>Free / Always Free")]
  end
  subgraph DJ["Frente Django"]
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

## 2. Frente Oracle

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

## 3. Frente Django

| Componente | Tecnologia | Papel |
|---|---|---|
| Banco | PostgreSQL | Fonte de verdade |
| Regras | Apps de domínio Django (eventos, locais, vendas, preços, kits, pagamentos, emissão, portaria) | Mesmas regras da frente Oracle |
| Telas | Templates do Django + HTMX | Painel, vitrine, checkout |
| API | Django REST Framework + drf-spectacular | Contrato OpenAPI comum + eventos da Cobranca-API |
| Pagamentos | Cliente HTTP da Cobranca-API | Pix, link de cartão, consulta |
| Tarefas | Celery ou Django-Q + Redis | Expirar reservas, e-mails, lembretes |
| Entrega | Docker Compose (Django, PostgreSQL, Redis, Cobranca-API), GitHub Actions | |

## 4. Pagamentos com a Cobranca-API (igual nas duas frentes)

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

## 5. Regras técnicas do núcleo (as duas frentes seguem)

| Tema | Regra | Oracle | Django |
|---|---|---|---|
| Disputa pelo assento | Restrição única (sessão, assento) para reserva ativa ou ingresso | Índice único + `SELECT ... FOR UPDATE` | Constraint única + `select_for_update` |
| Estoque de área livre e kits | Baixa condicional atômica | `UPDATE ... WHERE disponivel >= :n` | `F()` + filtro em `transaction.atomic` |
| Reserva no checkout | Expira em 10 min e devolve o saldo | `DBMS_SCHEDULER` | Tarefa Celery |
| Resgate de cupom de kit | Um cupom vira um ingresso, uma única vez | Índice único | Constraint única |
| Eventos de pagamento | Chave única por evento recebido | Tabela + índice único | Tabela + constraint |
| Ingresso | QR com identificador + assinatura HMAC | `DBMS_CRYPTO` | `hmac` |
| Valores e datas | Decimal/centavos; datas com fuso | `NUMBER`, `TIMESTAMP WITH TIME ZONE` | `Decimal`, `DateTimeField` com fuso |
| LGPD | CPF e telefone protegidos; auditoria | Criptografia/mascaramento + tabela de auditoria | Campo cifrado + auditoria |

## 6. Como conduzir as duas frentes

Três jeitos possíveis; falta escolher:

| Opção | Como funciona | Quando faz sentido |
|---|---|---|
| **A. Prova de conceito nas duas, depois escolher** | Mesmo recorte nas duas (criar evento, setor, venda Pix, check-in); comparar esforço e resultado | Se a dúvida é qual levar para produção |
| **B. Oracle em produção, Django como referência** | APEX vai para a produtora; Django avança devagar, como alternativa aberta | Se o objetivo principal é mostrar APEX |
| **C. As duas completas** | Cada HU é entregue nas duas | Projeto de portfólio ou ensino; dobra o esforço |

Em qualquer opção, a ordem de construção não muda: (1) criar evento, (2) cupons, (3) mapa do local, (4) kits; depois comprador e check-in.

## 7. Organização do repositório

```
docs/                    planejamento comum
prototipo/               protótipo navegável
marca/                   kit de marca M&S
api/openapi.yaml         contrato comum
frontend/                mapa de assentos (JS) e PWA de check-in
oracle/
  db/                    DDL, pacotes, changelog Liquibase
  apex/                  export dividido do APEX
  ords/                  módulos REST
django/
  gestao_shows/          projeto e apps de domínio
  docker-compose.yml
```

## 8. Decisões em aberto

1. Como conduzir as duas frentes (seção 6).
2. Oracle Database Free em servidor próprio ou Always Free na Oracle Cloud (e os termos de cada um).
3. Banco do Pix e convênio C6 para cartão.
4. Taxa de conveniência: cobrar ou não.
5. Hospedagem da frente Django e da Cobranca-API.

## Histórico

1. Primeira versão: quatro opções comparadas (Oracle completo, híbrida Oracle, Odoo 20, aplicação própria), com recomendação da híbrida Oracle.
2. A revisão do MVP recomendou Django + PostgreSQL; decidido Django sem Oracle.
3. Com o porte confirmado (2 eventos por ano, 400 pessoas) e o interesse em mostrar APEX, o projeto passou a ter as duas frentes.
