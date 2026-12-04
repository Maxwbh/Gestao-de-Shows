# Administração e cadastros — Gestão de Shows

**Um projeto M&S do Brasil**

[Protótipo navegável](../../prototipo/administracao.html) · [Histórias de usuário](historias/README.md)

O administrador da produtora prepara os cadastros, publica o evento, abre a venda de kits e depois a de ingressos, e acompanha a operação. Publicar não exige ingresso cadastrado ([HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-143](historias/EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)). As ações de atendimento, financeiro e portaria seguem os perfis da [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md). O protótipo usa dados fictícios no navegador e apresenta confirmações simuladas.

## Preparação do evento

```mermaid
flowchart TD
  P["Produtora e conta de recebimento"] --> L["Cadastrar local (nome, endereço, capacidade)"]
  L --> E["Criar evento e sessões"]
  T["Tipos de entrada e categorias de evento"] --> E
  E --> I["Configurar o ingresso (Inteira e Meia) e cupons"]
  E --> R{"Checklist: para publicar"}
  R -->|Pendência| X["Abrir cadastro de origem"]
  X --> R
  R -->|"Nome, imagem, local e sessões"| A["Publicar evento"]
  A --> K["Criar kits"]
  K -->|"1 kit + conta de recebimento"| VK["Abrir a venda de kits"]
  I -->|"Ao menos 1 ingresso (+ conta, se pago)"| VI["Abrir a venda de ingressos"]
  VK -.->|"vem antes"| VI
```

## Ciclo e exceções dos cadastros

```mermaid
flowchart TD
  L["Lista e busca"] --> D["Novo registro ou detalhe"]
  D --> V{"Dados válidos?"}
  V -->|Não| E["Erro no campo e dados mantidos"]
  E --> D
  V -->|Sim| A["Salvar e registrar auditoria"]
  A --> L
  L --> I["Solicitar inativação"]
  I --> C{"Há vínculos?"}
  C -->|Sim| H["Exibir impacto e preservar histórico"]
  C -->|Não| F["Confirmar inativação"]
  H --> F
  F --> R["Retirar de novas escolhas"]
```

## Atendimento e operação

| Fluxo | Entrada e decisão | Resultado esperado |
|---|---|---|
| Cliente e pedido | A04 → ficha → conferir permissão → confirmar destinatário ou abrir reembolso | Reenvio rastreável. Pedidos e valores têm trilha própria. |
| Privacidade | A04 → S08 → registrar protocolo → conferir identidade → analisar → concluir | Histórico de ação, resultado e retenção aplicável. |
| Financeiro | F01 → F03 → verificar divergência; F02 → conferir pagamento e motivo → confirmar | Situação do pedido, devolução e conciliação ficam distinguíveis. |
| Equipe | S06 → S07 → perfil e convite → E06 → atribuir evento | Convite e revogação auditáveis. |
| Portaria | E06 → P01 → validar código ou buscar participante → conferir documento quando exigido | Aceite único, indicação de ingresso inválido ou já utilizado. |
| Evento publicado | E01 → E05 → revisar impacto → confirmar → acompanhar avisos e pagamentos | Ação rastreável com motivo, situação e tratamento de participantes. Alteração depois de vendas mostra aviso; o administrador trata os casos fora do sistema ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). |
| Políticas e e-mails | S04/S05 → editar rascunho → prévia → publicar ou testar | Versões anteriores consultáveis e teste separado dos envios reais. |

## Mapa de telas

| Tela | Área | Histórias | Campos mostrados |
|---|---|---|---|
| A01 | Cadastros · Locais | [HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md), [HU-177](historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md) | Nome, Endereço, Capacidade, Fuso horário |
| A02 | Cadastros · Tipos de entrada | [HU-171](historias/EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md), [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), [HU-177](historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md) | Nome, Regra de preço, Valor, Documentos, Conferir na portaria |
| A04 | Cadastros · Clientes e pedidos | [HU-175](historias/EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md), [HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md), [HU-115](historias/EP12-administracao-do-sistema-e-lgpd/HU-115-suporte-ao-comprador.md) | Cliente, Pedido, E-mail mascarado, Situação |
| A07 | Cadastros · Categorias de evento | [HU-179](historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) | Nome, Descrição |
| T01 | Eventos · Meus eventos | [HU-010](historias/EP02-gestao-de-eventos/HU-010-criar-evento.md), [HU-011](historias/EP02-gestao-de-eventos/HU-011-estagios-do-evento.md), [HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-140](historias/EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) | Evento, Sessões, Local, Estágio |
| E01 | Eventos · Painel do evento | [HU-100](historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md), [HU-167](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md) | Evento, Sessão, Vendidos, Disponíveis |
| E02 | Eventos · Participantes | [HU-101](historias/EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md) | Participante, Ingresso, Status |
| E03 | Eventos · Cortesias | [HU-035](historias/EP04-ingressos/HU-035-cortesias.md) | Cupom de cortesia (100%, uso único): Destinatário, E-mail · ou kit sem cobrança para a conta do comprador |
| E04 | Eventos · Perguntas de inscrição | [HU-016](historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) | Pergunta, Escopo, Obrigatória |
| E05 | Eventos · Adiar ou cancelar | [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), [HU-018](historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md) | Evento, Nova data, Motivo |
| E06 | Eventos · Equipe da portaria | [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | Operador, Evento, Acesso |
| C01 | Cupons · Cupons promocionais | [HU-090](historias/EP10-marketing-e-comunicacao/HU-090-cupons-de-desconto.md), [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), [HU-132](historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md), [HU-135](historias/EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md) | Código, Evento, Tipo, Desconto, Limite |
| K01 | Kits · Kits do evento | [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), [HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-167](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md) | Kit, Cupons e usos por item, Desconto por cupom (%, R$ ou a definir), Preço |
| F01 | Financeiro · Recebimentos (valor pago) | [HU-080](historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), [HU-081](historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md) | Pedido, Meio, Valor pago, Situação |
| F02 | Financeiro · Reembolsos | [HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) | Pedido, Valor, Motivo, Status |
| F03 | Financeiro · Conciliação | [HU-083](historias/EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md) | Referência, Valor do pedido, Valor pago no banco, Resultado |
| R01 | Relatórios · Relatórios e exportações | [HU-100](historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md), [HU-101](historias/EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md), [HU-102](historias/EP11-relatorios-e-paineis/HU-102-relatorio-de-origem-das-vendas.md), [HU-103](historias/EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md) | Relatório, Evento, Escopo |
| S01 | Configurações · Produtora | [HU-003](historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md), [HU-055](historias/EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md) | Nome público, Contato, Taxa |
| S02 | Configurações · Conta de recebimento | [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), [HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-054](historias/EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md), [HU-057](historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md) | Banco único, dados da conta, credenciais, meios aceitos (separados para kits e para ingressos), parcelas e taxas do C6 |
| S03 | Configurações · Regras de venda | [HU-112](historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md), [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) | Regra, Reserva em minutos, Limite por pedido |
| S04 | Configurações · Políticas e textos | [HU-172](historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md) | Documento, Versão, Status, Texto |
| S05 | Configurações · Modelos de e-mail | [HU-173](historias/EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md) | Modelo, Assunto, Corpo |
| S06 | Configurações · Equipe e convites | [HU-004](historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md) | Nome, E-mail, Perfil |
| S07 | Configurações · Perfis de acesso | [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md) | Perfil, Escopo |
| S08 | Configurações · Auditoria e privacidade | [HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md), [HU-113](historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md), [HU-114](historias/EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md), [HU-180](historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) | Solicitação, Tipo, Situação |
| P01 | Portaria · Check-in | [HU-070](historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), [HU-071](historias/EP08-check-in-e-credenciamento/HU-071-check-in-manual.md), [HU-074](historias/EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md), [HU-176](historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | Código de teste, Participante, Tipo, Situação |

## Limites da demonstração

Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.

O HTML complementa os quadros de referência do canvas. A reserva concorrente está especificada nos fluxos. Envio de e-mail, reembolso, conciliação, exportação e permissões reais pertencem à implementação. As telas de checkout e comprador permanecem no protótipo e nos fluxos existentes.
