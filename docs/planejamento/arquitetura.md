# Arquitetura aprovada — Django

**Decisão de 03/12/2026.** O Gestão de Shows será desenvolvido e operado em **Django + PostgreSQL**, com API REST em Django REST Framework e pagamentos pela [Cobranca-API](https://github.com/Maxwbh/cobranca-api). A aplicação atende uma produtora. O plano anterior de migração para APEX foi encerrado com a aprovação de Django.

## 1. Componentes

| Componente | Tecnologia | Responsabilidade |
|---|---|---|
| Aplicação | Django em monólito modular | Eventos, catálogos, reservas, cupons, kits, pedidos, pagamentos, emissão, portaria e administração |
| Banco | PostgreSQL | Fonte de verdade para estoque, pedidos, cupons de kit e check-in |
| Interface | Templates Django + HTMX | Painel, vitrine e checkout responsivos com a identidade M&S do Brasil |
| API | Django REST Framework com contrato OpenAPI | Check-in móvel e recebimento de eventos de pagamento |
| Tarefas | Worker assíncrono e Redis | Emissão, e-mail, lembretes, limpeza de reservas e abertura e fechamento das vendas por data ([HU-147](historias/EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). **Celery** com Redis, decisão do usuário de 09/12/2026 (worker e beat) |
| Entrega | Docker Compose e GitHub Actions | Ambientes reproduzíveis e verificações automatizadas |

## 2. Fluxo de dados

```mermaid
flowchart TD
  U["Produtor e comprador"] --> W["Telas Django"]
  P["Portaria móvel"] --> R["API REST"]
  W --> D["Serviços de domínio"]
  R --> D
  D --> B[("PostgreSQL")]
  D --> C["Cobranca-API"]
  C -->|"Evento de pagamento"| R
  B --> T["Worker de emissão e e-mail"]
```

As telas e a API chamam os mesmos serviços de domínio. A confirmação do pedido grava, **na mesma transação**, o `Pedido` confirmado, os `UsoCupom` confirmados e um `Ingresso` com `situacao = emitindo` para cada item: esse é o registro durável da emissão. Só depois do commit (`transaction.on_commit`) a tarefa vai para a fila. Se o worker cair ou a fila perder a tarefa, uma varredura periódica retoma os ingressos em `emitindo` ou `falha` (índice em `situacao, atualizado_em`). A emissão é idempotente: cada item tem um só `Ingresso`. Veja [sequência da compra com Pix](uml/svg/sequencia-compra-pix.svg). O e-mail pode ser reenviado independentemente da emissão.

## 3. Pagamentos com a Cobranca-API

**Somente caminho On (API do banco) — decisão do usuário, 03/12/2026.** O Gestão de Shows usa a Cobranca-API online (`provider=on`, OAuth2 + mTLS) com um dos quatro bancos que têm API: **C6 Bank, Sicoob, Inter ou Itaú** (o Itaú vem desligado na instalação da Cobranca-API). Nesse caminho há boleto registrado, Pix dinâmico com confirmação automática por webhook, extrato/conciliação e, só no C6, cartão por link de pagamento. O caminho Off da Cobranca-API (engine sem rede para 19 bancos: boleto em PDF com remessa/retorno CNAB, Pix com QR estático confirmado só por conciliação, sem cartão) fica **fora do produto**.

| Necessidade | Recurso da Cobranca-API | Observação |
|---|---|---|
| Conta e credenciais ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)) | `POST /credenciais`: client ID, client secret e certificado (.crt + .key ou .pfx + senha) enviados **uma vez**; volta um token opaco `bapi_…` e os metadados do certificado (CN/CNPJ, validade, ambiente) | **Banco único** para Pix, cartão e boleto. Cada chamada leva o banco e os dados da conta (C6: agência, conta, convênio, carteira; chave Pix). O Gestão de Shows guarda só o token |
| Pix do pedido ([HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md)) | `POST /pix` (cobrança imediata com QR dinâmico) e consulta por `txid` | No banco único (C6, Sicoob, Inter ou Itaú), caminho On |
| Boleto · Release 2 ([HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md)) | Boleto registrado no caminho On | No banco único. O ingresso fica reservado até a compensação ([HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md)) |
| Meios por venda ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)) | — | Meios aceitos separados para kits e ingressos; mesmo banco e credencial |
| Cartão ([HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)) | `POST /checkout`: **link de pagamento hospedado no banco** (crédito/débito, `parcelas`, `parcelas_fixas`, `juros_por`, Pix no mesmo link) | Hoje só no **C6**. O cartão é digitado no site do banco. O comprador escolhe as parcelas na tela de compra; o link sai sempre com `juros_por` = loja e `parcelas_fixas`. Acima do "sem juros até", o valor do link já inclui o acréscimo calculado pelo Gestão de Shows com as taxas do contrato C6 configuradas em S02 ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). Feito em 18/12/2026 (`pagamentos/cobranca_api.py`): aviso `checkout.atualizado` confirma pelo id do link; `DELETE /checkout/{id}` ao expirar |
| Confirmação ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)) | Webhook do banco → Cobranca-API → **evento assinado (HMAC)**, com fila de reenvio | Cabeçalho `X-Signature: sha256=…`; o gateway reconsulta o banco (`confirmado`). Só `pix.*` com status `liquidado` confirma; a chave `evento:txid:status` impede confirmar duas vezes (feito em 11/12/2026, `pagamentos/views.py`) |
| Não cobrar duas vezes | Cabeçalho `Idempotency-Key` | Usar o número do pedido |
| Reembolso Pix ([HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)) | Devolução Pix (`PUT /pix/recebidos/{e2eid}/devolucao/{id}`) | |
| Conciliação (EP09) | `GET /conciliacao/recebiveis` e `/transacoes` | Confere pedido × pagamento (valor pago e situação); taxas ficam fora do produto |
| Uma única produtora | Um `tenant_id` fixo + o token `bapi_…` da credencial | Dinheiro direto na conta da produtora |

**Pontos de atenção**
1. **Link de cartão × reserva do ingresso:** o link vale 7 dias e a reserva, minutos. Ao expirar a reserva, cancelar o link (`DELETE /checkout/{id}`); pagamento que chegar depois vai para tratamento financeiro.
2. **Estorno de cartão:** não existe rota na Cobranca-API (só devolução de Pix e cancelamento do link). Necessário para o arrependimento em 7 dias e para evento cancelado.
3. **Cartão depende do C6:** com o banco único em outro banco, só Pix e boleto.
4. **Juros do cartão:** decisão do usuário (03/12/2026): o ADM informa as taxas do contrato C6 (taxa base %, adicional por parcela %, tarifa por venda R$ com opção de repasse) e o sistema calcula o acréscimo na venda: total(N) = (pedido + tarifa) ÷ (1 − (base + adicional × N)). O link sai sempre com `juros_por=loja` (BY_SELLER) e parcelas fixas; não usamos `emissor`, cuja taxa não é publicada nem volta pela API. O produto registra o valor pago; taxas e líquido do banco vêm do extrato do banco, fora do produto (usuário, 04/12/2026). A testar no sandbox do C6: `parcelas_fixas` + `juros_por=loja`.

## 3.1 Serviços públicos de apoio (BrasilAPI)

Avaliados em 11/12/2026, a pedido do usuário. A [BrasilAPI](https://brasilapi.com.br) é gratuita e sem chave, mantida pela comunidade e sem garantia de disponibilidade. Por isso, toda consulta só **ajuda a preencher**: tem tempo limite (`CEP_TIMEOUT`, 4 s), guarda o resultado em cache e nunca impede salvar. Em produção, a rede do servidor precisa alcançar `brasilapi.com.br` e `viacep.com.br`.

| Serviço | Endpoint | Uso no Gestão de Shows | Situação |
|---|---|---|---|
| CEP | `GET /api/cep/v2/{cep}` | Cadastro de locais ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)): preenche endereço, bairro, cidade/UF, fuso (`timezoneName`) e coordenadas do mapa. Reserva: ViaCEP (`/ws/{cep}/json/`), sem fuso nem coordenadas. CEP inexistente (404) não vai para a reserva | **Feito** (11/12/2026) |
| CEP | o mesmo | Endereço da produtora ([HU-003](historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)) | **Feito** (11/12/2026) |
| CNPJ | `GET /api/cnpj/v1/{cnpj}` | Dados da produtora ([HU-003](historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)): preencher razão social, nome fantasia e endereço, e avisar se a situação cadastral não for ativa. A resposta traz o quadro de sócios: guardar só os campos da tela (LGPD) | **Feito** (11/12/2026) |
| Feriados nacionais | `GET /api/feriados/v1/{ano}` | Vencimento do boleto em dias úteis ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). Só traz feriados nacionais: os estaduais e municipais (ex.: aniversário da cidade) ficam fora | Recomendado quando entrar o boleto |
| IBGE (UFs e municípios) | `GET /api/ibge/municipios/v1/{uf}` | Conferir cidade/UF digitadas à mão. O CEP já traz o código IBGE da cidade | Opcional |
| Bancos e participantes do Pix | `GET /api/banks/v1`, `GET /api/pix/v1/participants` | Lista de bancos para um reembolso por Pix fora do banco único. Hoje o recebimento é só pela Cobranca-API, com banco único ([HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)) | Não usar por ora |
| DDD, NCM, ISBN, FIPE, corretoras, taxas, clima (CPTEC), domínios | vários | Sem uso no produto | Descartados |

## 4. Regras técnicas do núcleo

| Tema | Regra | Django |
|---|---|---|
| Estoque da sessão | Baixa condicional atômica contra a capacidade do evento no local da sessão (`EventoLocal.capacidade`, até a capacidade máxima do local; ingresso sem lugar marcado). O máximo de Meias é um limite dentro da capacidade da sessão e não reservam lugares | `F()` + filtro em `transaction.atomic` |
| Reserva no checkout | Dois prazos de `RegrasVenda`, configuráveis: reserva (padrão 5 min) e pagamento após gerar o Pix ou o link do cartão (padrão 15 min). Gravados no pedido (`reserva_expira_em`, `pagamento_expira_em`); ao vencer, devolve lugares e usos de cupom | Worker assíncrono |
| Uso de cupom | Reserva atômica do uso: `limite_usos IS NULL OR usos_feitos < limite_usos`; 0 linhas = cupom recusado, e o total é recalculado antes de confirmar | `Cupom.objects.reservar_uso` |
| Compra com cupom de kit | Um cupom dá desconto em uma compra de um ingresso, uma única vez | Constraint única |
| Eventos de pagamento | Chave única por evento recebido, gravada na mesma transação da confirmação; reenvio devolve o resultado gravado | Tabela + constraint |
| Confirmar × expirar | Transição do pedido por UPDATE condicional na linha (`WHERE situacao = …`): concorrentes se serializam e só uma vence; quem decide é o estado gravado | `Pedido.objects` + `transaction.atomic` |
| Criação do Pix | Cobrança `criando` com txid próprio gravada antes da chamada; timeout repete com o mesmo txid; o pedido só passa a aguardando quando o QR chega | Único parcial + idempotência por txid |
| Ingresso | QR com identificador + assinatura HMAC | `hmac` |
| Valores e datas | Decimal/centavos; datas com fuso | `Decimal`, `DateTimeField` com fuso |
| LGPD | CPF, CNPJ e celular guardados planos (usuário, 09/12/2026); máscara nas telas, menos na listagem do Financeiro (Lei Rouanet); acesso por perfil e auditoria | Campos de texto + permissões + auditoria |

O [modelo de dados](modelo-de-dados/README.md) (DER, modelos Django e esquema SQL) detalha essas regras em tabelas e constraints.

A API verifica no servidor a validade da reserva antes de confirmar a venda. O worker faz a limpeza de reservas vencidas. Pagamentos confirmados após a liberação seguem a fila de tratamento financeiro ([HU-121](historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)).

## 5. Execução

A primeira jornada e as releases estão no [roadmap](roadmap.md); os marcos do código, no [plano de implementação](plano-de-implementacao.md). O check-in do MVP funciona online. O comportamento offline da portaria ficou para a versão futura ([HU-072](historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md)). A tela "Ingresso para entrada" do comprador funciona offline já no MVP ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)): a vitrine é um PWA com service worker e grava os ingressos emitidos no aparelho (IndexedDB), apagados ao sair da conta. A reserva padrão de 5 minutos é configurável ([HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) e [HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)). O boleto segue a janela própria da [HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md).

Permanecem em aberto a hospedagem da aplicação e da Cobranca-API, o convênio C6 (banco único recomendado, por ser o único com cartão), o teste de parcelas fixas com `juros_por=loja` no sandbox do C6, a conferência das taxas reais do contrato C6 da produtora (inclusive a tarifa do Pix) e o fluxo de estorno do cartão. O esforço está na [estimativa](estimativa.md), com a revisão de 09/12/2026 e o histórico da escolha da stack.
