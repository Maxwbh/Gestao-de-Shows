# Arquitetura — proposta

> **Atenção:** a [revisão do MVP](revisao-mvp.md) recomenda outra arquitetura: **monólito modular em Django + PostgreSQL**. Este documento compara essa opção (D) com a híbrida Oracle (B). Falta decidir entre as duas; a escolha depende principalmente da premissa abaixo.

Proposta para decidir com o time. Parte de uma **premissa a confirmar**: a M&S do Brasil já trabalha com o ecossistema Oracle (Database 19c, APEX, ORDS, SQLcl) e tem convenções próprias para ele (nomenclatura PT-BR + Trivadis, GMUD, deploy por SQLcl/Liquibase).

## 1. O que pesa na escolha

| Requisito | Por que importa | HUs |
|---|---|---|
| Disputa pela última unidade e pelo mesmo assento | Venda duplicada é o pior erro do sistema; exige consistência forte | HU-023, HU-031, HU-166 |
| Pico na abertura das vendas | Muita gente ao mesmo tempo na vitrine e no checkout | HU-050 a HU-056 |
| Vitrine pública com boa busca no Google (SEO) e mapa interativo | É onde o comprador decide | HU-040 a HU-042, HU-028 |
| Pagamento Pix/cartão com retorno do gateway (webhook) | Pedido só confirma quando o gateway avisa; o aviso pode chegar repetido | HU-053 a HU-056 |
| Check-in no celular, inclusive sem internet | Portaria de show costuma ter sinal ruim | HU-070 a HU-074 |
| Backoffice rico: eventos, mapa, cupons, kits, relatórios | É onde o administrador passa o dia | EP02, EP03, EP10, EP14 |
| LGPD, auditoria, várias produtoras na mesma base | CPF e dados de pagamento | EP12 |

## 2. Opções

| | A. Oracle completo | **B. Híbrida Oracle + front web** | C. Odoo 20 customizado | D. Stack própria |
|---|---|---|---|---|
| Composição | Banco + APEX para tudo (admin e vitrine) | Banco + PL/SQL (regras) + APEX (admin) + ORDS (API) + front web para comprador e check-in | Módulos Eventos, Site e Vendas do Odoo + módulos próprios | API (Node/NestJS ou Django) + PostgreSQL + front web + backoffice próprio |
| Domínio do time | Alto | Alto no núcleo; front web a montar | Baixo (Python/Odoo) | Médio, depende do time |
| Backoffice | Rápido (APEX) | Rápido (APEX) | Já pronto em parte | Do zero |
| Vitrine, SEO e mapa interativo | Limitado; mapa exige JS próprio dentro do APEX | Livre (React/Next.js, cache em CDN) | Site do Odoo, pouco flexível | Livre |
| Concorrência (assento e estoque) | Forte (Oracle) | Forte (Oracle) | Média (ORM; exige cuidado) | Forte com PostgreSQL bem usado |
| Pico de acesso | Sessões APEX pesam no pico | Vitrine em CDN; banco só no checkout | Pesado | Escala bem |
| Check-in offline | Difícil | PWA consumindo a API | App próprio | PWA |
| Custo de licença | Oracle | Oracle (ou Autonomous Database) | Odoo Enterprise, se usar | Nenhum |
| Tempo até o MVP | Curto | Médio | Médio (curva de aprendizado) | Longo |

## 3. Recomendação: opção B (híbrida)

**Núcleo no Oracle, com o que o time já domina; experiência do comprador em front web, onde o APEX é mais fraco.**

```mermaid
flowchart LR
  subgraph PUB["Público"]
    COMP["Comprador<br/>navegador / celular"]
    PORT["Portaria<br/>PWA de check-in"]
  end
  subgraph EDGE["Borda"]
    CDN["CDN + sala de espera<br/>nos picos"]
  end
  subgraph WEB["Front web"]
    VIT["Vitrine e checkout<br/>Next.js (SSR, SEO)"]
  end
  subgraph ORA["Oracle"]
    ORDS["ORDS<br/>API REST + OAuth"]
    APEX["APEX 26.2<br/>backoffice do administrador"]
    PKG["Pacotes PL/SQL<br/>estoque, reserva, cupom, kit,<br/>pedido, emissão"]
    DB[("Oracle Database 19c")]
    JOB["DBMS_SCHEDULER<br/>expirar reservas, lembretes,<br/>liberar cota PCD"]
  end
  subgraph EXT["Serviços externos"]
    GW["Gateway de pagamento<br/>Pix / cartão"]
    MAIL["E-mail / WhatsApp"]
  end
  ADM["Administrador"] --> APEX
  COMP --> CDN --> VIT --> ORDS
  PORT --> ORDS
  ORDS --> PKG
  APEX --> PKG
  PKG --> DB
  JOB --> PKG
  GW -->|"webhook"| ORDS
  PKG -->|"cobrança"| GW
  PKG --> MAIL
```

**Por quê**
1. **Uma única fonte das regras.** Estoque, reserva de assento, cupom, kit e cota PCD ficam em pacotes PL/SQL. O APEX e a API chamam os mesmos pacotes; nenhuma regra fica duplicada no front.
2. **Consistência onde dói.** Reserva de assento com restrição única por evento + assento e baixa de estoque com `UPDATE ... WHERE disponivel >= :qtd` (atômico). Sem venda duplicada mesmo no pico.
3. **Backoffice rápido.** Eventos, mapa do local, cupons, kits e relatórios em APEX, que o time já conhece.
4. **Vitrine leve no pico.** Páginas dos eventos servidas pelo CDN; o banco só entra quando a pessoa vai reservar. Estoque e assentos nunca ficam em cache.
5. **Check-in offline.** PWA baixa a lista de ingressos do evento; o QR Code é assinado (HMAC), então a portaria valida sem internet e sincroniza depois.

**Quando escolher outra:** se o custo da licença Oracle não couber no negócio, vá de **D** (PostgreSQL + API própria), mantendo o mesmo desenho (regras num só lugar, vitrine em CDN, PWA). **A** só faz sentido para um piloto interno, sem venda aberta ao público.

## 4. Decisões técnicas do núcleo

| Tema | Decisão proposta |
|---|---|
| Reserva durante o checkout | Segura o assento/quantidade por 10 min; job do `DBMS_SCHEDULER` devolve o que expirar |
| Webhook do pagamento | Idempotente: chave do gateway gravada com restrição única; aviso repetido não confirma duas vezes |
| Códigos de cupom e de kit | Aleatórios (ex.: `KIT5-7KD9Q`), únicos, sem sequência; tentativas limitadas por IP na API |
| Ingresso | QR Code com identificador + assinatura; reemissão invalida o anterior |
| Várias produtoras | Coluna de organização em todas as tabelas + VPD (Virtual Private Database) ou filtro obrigatório nos pacotes |
| LGPD | CPF e telefone criptografados ou mascarados; auditoria de quem vê e altera (HU-113) |
| Valores | Sempre em centavos (`NUMBER`), sem ponto flutuante |
| Datas | `TIMESTAMP WITH TIME ZONE`; evento guarda o fuso do local |

## 5. Organização do código e entrega

- Repositório único com pastas `db/` (DDL, pacotes, changelog Liquibase), `apex/` (export dividido pelo SQLcl), `ords/` (módulos REST), `web/` (vitrine) e `checkin/` (PWA).
- Nomenclatura PT-BR + Trivadis e regras do time (ex.: APEX não dá `COMMIT`; regra em pacote, não em processo de página).
- Ambientes: desenvolvimento, homologação e produção; promoção por pipeline com aprovação em homologação e produção.
- Testes: pacotes PL/SQL com utPLSQL; teste de carga do checkout (disputa pelo último assento) antes do piloto.

## 6. Primeiro passo sugerido: prova de conceito

Antes de construir o MVP, provar o que tem mais risco:
1. Reserva de assento com 500 compras simultâneas no mesmo setor, sem venda duplicada.
2. Checkout Pix de ponta a ponta com webhook repetido.
3. Uma página de evento no Next.js consumindo a API do ORDS, com o mapa de setores.

## 7. Decisões em aberto

1. Confirmar a premissa Oracle e o modelo de licença/hospedagem (Oracle Cloud Autonomous Database, que já traz APEX e ORDS, ou servidor próprio).
2. Framework do front: Next.js (sugerido) ou outro que o time domine.
3. Gateway de pagamento (Mercado Pago, Pagar.me, Asaas, Stripe…).
4. Envio de e-mail e WhatsApp: serviço externo ou `APEX_MAIL`.
5. Banco 19c ou 26ai (o 26ai traz reservas sem bloqueio, úteis para estoque, mas só se a versão for adotada).
