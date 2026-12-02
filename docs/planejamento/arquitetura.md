# Arquitetura

**Decisão (02/12/2026):** aplicação própria em **Django + PostgreSQL**, com **API REST** (Django REST Framework), **sem Oracle**. Pagamentos pela **[Cobranca-API](https://github.com/Maxwbh/cobranca-api)**, projeto da M&S do Brasil.

Segue a linha da [revisão do MVP](revisao-mvp.md): monólito modular, páginas geradas no servidor e JavaScript só onde a tela precisa.

## 1. Visão geral

```mermaid
flowchart LR
  subgraph PUB["Usuários"]
    ADM["Administrador / produtor"]
    COMP["Comprador"]
    PORT["Portaria<br/>PWA de check-in"]
  end
  subgraph GS["Gestão de Shows · Django"]
    WEB["Páginas do servidor<br/>painel, vitrine, checkout"]
    API["API REST (DRF)<br/>mapa, check-in, webhooks"]
    DOM["Módulos de domínio<br/>eventos · capacidade e reservas ·<br/>preços e cupons · kits ·<br/>pedidos e pagamentos · emissão · portaria"]
    WRK["Tarefas assíncronas<br/>expirar reservas, e-mails,<br/>lembretes, cota PCD"]
  end
  DB[("PostgreSQL")]
  RED[("Redis<br/>fila e cache")]
  subgraph COB["Cobranca-API · container próprio"]
    CAPI["Pix · link de cartão (C6) ·<br/>devolução Pix · conciliação"]
  end
  BANCO["Bancos<br/>C6 · Sicoob · Inter"]
  MAIL["E-mail"]
  ADM --> WEB
  COMP --> WEB
  WEB -->|"mapa de assentos"| API
  PORT --> API
  WEB --> DOM
  API --> DOM
  DOM --> DB
  WRK --> DOM
  WRK --> RED
  DOM -->|"criar cobrança<br/>Idempotency-Key"| CAPI
  CAPI --> BANCO
  BANCO -->|"webhook"| CAPI
  CAPI -->|"evento assinado"| API
  WRK --> MAIL
```

## 2. Componentes

| Componente | Tecnologia | Papel |
|---|---|---|
| Aplicação | Django 5.2 LTS, um único projeto com apps por módulo de domínio | Regras de negócio num só lugar |
| Páginas | Templates do Django + HTMX para interações simples | Painel do administrador, vitrine, checkout. Bom para SEO e rápido de construir |
| Telas ricas | JavaScript isolado (ex.: componente do mapa) consumindo a API | Mapa do local, escolha de assento, leitura de QR |
| API REST | Django REST Framework + OpenAPI (drf-spectacular) | Mapa e disponibilidade, PWA de check-in, eventos da Cobranca-API. Base para um app no futuro |
| Banco | PostgreSQL | Fonte de verdade de capacidade, pedidos, cupons e resgates |
| Fila | Celery ou Django-Q + Redis | Expirar reservas, enviar e-mails, lembretes, liberar cota PCD |
| Pagamentos | Cobranca-API (container próprio, self-hosted) | Pix, link de pagamento com cartão, devolução de Pix, conciliação |
| Check-in | PWA (instalável no celular) | Baixa a lista do evento, valida QR assinado sem internet e sincroniza depois |

## 3. Pagamentos com a Cobranca-API

O que a Cobranca-API 3.0 oferece e como o Gestão de Shows usa:

| Necessidade | Recurso da Cobranca-API | Observação |
|---|---|---|
| Pix do pedido (HU-053) | `POST /pix` (cobrança imediata com QR) e consulta por `txid` | C6, Sicoob e Inter |
| Cartão (HU-054) | `POST /checkout`: **link de pagamento hospedado no banco** (crédito/débito, parcelas, Pix no mesmo link) | Hoje só no **C6**. O cartão é digitado no site do banco, então o PCI fica com o banco |
| Confirmação do pagamento (HU-056) | Webhook do banco → Cobranca-API → **evento assinado (HMAC)** para o Gestão de Shows, com fila de reenvio | A Cobranca-API já tira duplicidade do banco; o Gestão de Shows ainda grava a chave do evento para nunca confirmar duas vezes |
| Não cobrar duas vezes | Cabeçalho `Idempotency-Key` | Usar o número do pedido como chave |
| Reembolso Pix (HU-063) | Devolução Pix (`PUT /pix/recebidos/{e2eid}/devolucao/{id}`) | |
| Conciliação e repasse (EP09) | `GET /conciliacao/recebiveis` e `/transacoes`, extrato | |
| Várias produtoras | `tenant_id` + cofre de credenciais por tenant | Ver decisão em aberto 1 |

**Pontos de atenção encontrados**
1. **Prazo do link de cartão × reserva do lugar.** O link expira em 7 dias, mas a reserva do assento dura minutos. Ao expirar a reserva, o Gestão de Shows cancela o link (`DELETE /checkout/{id}`). Pagamento que chegar depois disso vai para tratamento financeiro (já previsto na revisão do MVP).
2. **Estorno de cartão.** Não encontrei rota de estorno de cartão na Cobranca-API, só a devolução de Pix e o cancelamento do link. Precisa existir antes de vender com cartão, por causa do arrependimento em 7 dias (CDC art. 49) e do cancelamento de evento.
3. **Cartão depende do C6.** Sem convênio C6, o MVP vende só com Pix.
4. **Assinantes por variável de ambiente.** A Cobranca-API registra o callback de cada tenant por variável de ambiente (`SUB__<tenant>__URL`); o próprio código indica trocar por banco de dados em produção.

## 4. Decisões técnicas do núcleo

| Tema | Decisão |
|---|---|
| Disputa pelo assento | Restrição única (sessão, assento) para reserva ativa ou ingresso; `select_for_update` na reserva |
| Estoque de área livre e kits | Saldo por sessão e setor com `UPDATE ... SET disponivel = disponivel - n WHERE disponivel >= n` dentro de `transaction.atomic` |
| Reserva no checkout | Expira em 10 min; tarefa assíncrona devolve o saldo e cancela a cobrança pendente |
| Resgate de cupom de kit | Converte o direito em ingresso sem descontar a capacidade de novo; restrição única impede dois resgates do mesmo cupom |
| Eventos de pagamento | Tabela de eventos recebidos com chave única; emissão e e-mail entram na fila na mesma transação que confirma o pedido |
| Códigos de cupom | Aleatórios e únicos; limite de tentativas por IP na API |
| Ingresso | QR com identificador + assinatura HMAC; reemissão invalida o anterior |
| Várias produtoras | Organização em todas as tabelas; filtro obrigatório por organização nas consultas e teste de isolamento |
| Valores | `Decimal` / centavos; nunca ponto flutuante |
| Datas | Com fuso; o evento guarda o fuso do local |
| LGPD | CPF e telefone criptografados no banco; auditoria de acesso e alteração (HU-113) |

## 5. Organização do código

```
gestao_shows/            projeto Django (settings por ambiente)
apps/
  contas/                organizações, usuários, papéis
  eventos/               eventos, sessões, assistente
  locais/                mapa do local, setores, assentos, cota PCD
  vendas/                capacidade, reservas, pedidos
  precos/                ingressos, lotes, cupons
  kits/                  kits, itens, cupons de kit, resgate
  pagamentos/            cliente da Cobranca-API, eventos recebidos
  emissao/               ingressos, QR, entrega por e-mail
  portaria/              check-in e sincronização da PWA
  relatorios/
frontend/                componente do mapa (JS) e PWA de check-in
docker-compose.yml       Django, PostgreSQL, Redis, Cobranca-API
```

- Testes com pytest-django; teste de concorrência do último assento e do resgate duplicado já no MVP.
- CI no GitHub Actions: lint, testes, migrações.
- Ambientes: desenvolvimento, homologação e produção. A Cobranca-API roda no modo offline em desenvolvimento e com bancos em homologação/produção.

## 6. Prova de conceito

1. 500 compras simultâneas do mesmo setor e do último assento, sem venda duplicada.
2. Pedido Pix de ponta a ponta na Cobranca-API (sandbox do banco), com webhook repetido e com o Gestão de Shows fora do ar por alguns minutos.
3. Mapa do local na página do evento consumindo a API.

## 7. Decisões em aberto

1. **Quem recebe o dinheiro.** (a) A plataforma recebe numa conta só e repassa às produtoras (modelo Sympla: precisa de repasse e controle de taxa), ou (b) cada produtora usa a própria conta bancária como tenant da Cobranca-API (sem repasse, mas cada uma precisa de convênio). Isso muda o EP09.
2. **Bancos do MVP:** qual banco para Pix e se haverá convênio C6 para cartão.
3. **Estorno de cartão** na Cobranca-API (ponto de atenção 2).
4. **Hospedagem** do Django, PostgreSQL e Cobranca-API.
5. **Envio de e-mail:** qual serviço.

## Por que não Oracle Database Free

A versão gratuita do Oracle Database limita CPU, memória e volume de dados e não tem suporte. Para venda de ingressos, com picos na abertura das vendas, esses limites são um risco, e o projeto não usaria nada que só o Oracle oferece. PostgreSQL é livre, sem limite de recursos, e é o banco que a Cobranca-API também usa.

## Histórico

A primeira versão deste documento comparava quatro opções (Oracle completo, híbrida Oracle com APEX e ORDS, Odoo 20 e aplicação própria). A decisão ficou com a aplicação própria em Django, sem Oracle.
