# Arquitetura aprovada — Django

**Decisão de 03/12/2026.** O Gestão de Shows será desenvolvido e operado em **Django + PostgreSQL**, com API REST em Django REST Framework e pagamentos pela [Cobranca-API](https://github.com/Maxwbh/cobranca-api). A aplicação atende uma produtora. O plano anterior de migração para APEX foi encerrado com a aprovação de Django.

## 1. Componentes

| Componente | Tecnologia | Responsabilidade |
|---|---|---|
| Aplicação | Django em monólito modular | Eventos, catálogos, reservas, cupons, kits, pedidos, pagamentos, emissão, portaria e administração |
| Banco | PostgreSQL | Fonte de verdade para estoque, pedidos, cupons de kit e check-in |
| Interface | Templates Django + HTMX e JavaScript no mapa | Painel, vitrine e checkout responsivos com a identidade M&S do Brasil |
| API | Django REST Framework com contrato OpenAPI | Mapa, check-in móvel e recebimento de eventos de pagamento |
| Tarefas | Worker assíncrono e Redis | Emissão, e-mail, lembretes e limpeza de reservas. A escolha entre Celery e Django-Q permanece aberta |
| Entrega | Docker Compose e GitHub Actions | Ambientes reproduzíveis e verificações automatizadas |

## 2. Fluxo de dados

```mermaid
flowchart TD
  U["Produtor e comprador"] --> W["Telas Django"]
  P["Portaria móvel e mapa"] --> R["API REST"]
  W --> D["Serviços de domínio"]
  R --> D
  D --> B[("PostgreSQL")]
  D --> C["Cobranca-API"]
  C -->|"Evento de pagamento"| R
  B --> T["Worker de emissão e e-mail"]
```

As telas e a API chamam os mesmos serviços de domínio. A confirmação do pedido registra a tarefa de emissão na mesma transação. O worker reprocessa falhas e mantém uma emissão por ingresso. O e-mail pode ser reenviado independentemente da emissão.

## 3. Pagamentos com a Cobranca-API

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

## 4. Regras técnicas do núcleo

| Tema | Regra | Django |
|---|---|---|
| Disputa pelo assento | Restrição única (sessão, assento) para reserva ativa ou ingresso | Constraint única + `select_for_update` |
| Estoque de área livre e reserva de kits (setor numerado) | Baixa condicional atômica | `F()` + filtro em `transaction.atomic` |
| Reserva no checkout | Expira em 5 min (configurável) e devolve o saldo | Worker assíncrono |
| Compra com cupom de kit | Um cupom dá desconto em uma compra de um ingresso, uma única vez | Constraint única |
| Eventos de pagamento | Chave única por evento recebido | Tabela + constraint |
| Ingresso | QR com identificador + assinatura HMAC | `hmac` |
| Valores e datas | Decimal/centavos; datas com fuso | `Decimal`, `DateTimeField` com fuso |
| LGPD | CPF e telefone protegidos; auditoria | Campo cifrado + auditoria |

A API verifica no servidor a validade da reserva antes de confirmar a venda. O worker faz a limpeza de reservas vencidas. Pagamentos confirmados após a liberação seguem a fila de tratamento financeiro (HU-121).

## 5. Execução

A primeira jornada e as releases estão no [roadmap](roadmap.md). O check-in do MVP funciona online. O comportamento offline está na Release 2 (HU-072). A reserva padrão de 5 minutos é configurável (HU-050 e HU-112). O boleto segue a janela própria da HU-057.

Permanecem em aberto a hospedagem da aplicação e da Cobranca-API, o banco para Pix, o convênio C6 e o fluxo de estorno do cartão. O esforço de Django está na [estimativa](estimativa.md).
