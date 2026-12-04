# Administração e cadastros — Gestão de Shows

**Um projeto M&S do Brasil**

[Protótipo navegável](../../prototipo/administracao.html) · [Histórias de usuário](historias-de-usuario.md)

O administrador da produtora prepara os cadastros, publica o evento, abre a venda de kits e depois a de ingressos, e acompanha a operação. Publicar não exige ingresso cadastrado (HU-012, HU-143). As ações de atendimento, financeiro e portaria seguem os perfis da HU-005. O protótipo usa dados fictícios no navegador e apresenta confirmações simuladas.

## Preparação do evento

```mermaid
flowchart TD
  P["Produtora e conta de recebimento"] --> L["Cadastrar local (nome, endereço, capacidade)"]
  L --> E["Criar evento e sessões"]
  T["Tipos de entrada e categorias de evento"] --> E
  E --> I["Configurar o ingresso (Inteira e Meia), lotes e cupons"]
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
| Evento publicado | E01 → E05 → revisar impacto → confirmar → acompanhar avisos e pagamentos | Ação rastreável com motivo, situação e tratamento de participantes. Alteração depois de vendas mostra aviso; o administrador trata os casos fora do sistema (HU-015). |
| Políticas e e-mails | S04/S05 → editar rascunho → prévia → publicar ou testar | Versões anteriores consultáveis e teste separado dos envios reais. |

## Mapa de telas

| Tela | Área | Histórias | Campos mostrados |
|---|---|---|---|
| A01 | Cadastros · Locais | HU-020, HU-177 | Nome, Endereço, Capacidade, Fuso horário |
| A02 | Cadastros · Tipos de entrada | HU-171, HU-032, HU-177 | Nome, Regra de preço, Valor, Documentos, Conferir na portaria |
| A03 | Cadastros · Parceiros | HU-174, HU-177 | Nome, Tipo (Apoio, Mídia, Outro), Contato, E-mail |
| A04 | Cadastros · Clientes e pedidos | HU-175, HU-066, HU-115 | Cliente, Pedido, E-mail mascarado, Situação |
| A07 | Cadastros · Categorias de evento | HU-179 | Nome, Descrição |
| T01 | Eventos · Meus eventos | HU-010, HU-011, HU-012, HU-140 | Evento, Sessões, Local, Estágio |
| E01 | Eventos · Painel do evento | HU-100, HU-167 | Evento, Sessão, Vendidos, Disponíveis |
| E02 | Eventos · Participantes | HU-101 | Participante, Ingresso, Status |
| E03 | Eventos · Cortesias | HU-035, HU-174 | Cupom de cortesia (100%, uso único): Destinatário, E-mail, Parceiro (opcional), Quantidade · ou emitir kit sem cobrança |
| E04 | Eventos · Perguntas de inscrição | HU-016 | Pergunta, Escopo, Obrigatória |
| E05 | Eventos · Adiar ou cancelar | HU-017, HU-018 | Evento, Nova data, Motivo |
| E06 | Eventos · Equipe da portaria | HU-176 | Operador, Evento, Acesso |
| C01 | Cupons · Cupons promocionais | HU-090, HU-130, HU-132, HU-135 | Código, Evento, Tipo, Desconto, Limite |
| K01 | Kits · Kits do evento | HU-160, HU-161, HU-162, HU-167 | Kit, Cada cupom vale, Cupons, Desconto por cupom (%, R$ ou a definir), Preço |
| F01 | Financeiro · Recebimentos (valor pago) | HU-080, HU-081 | Pedido, Meio, Valor pago, Situação |
| F02 | Financeiro · Reembolsos | HU-082 | Pedido, Valor, Motivo, Status |
| F03 | Financeiro · Conciliação | HU-083 | Referência, Valor do pedido, Valor pago no banco, Resultado |
| R01 | Relatórios · Relatórios e exportações | HU-100, HU-101, HU-102, HU-103 | Relatório, Evento, Escopo |
| S01 | Configurações · Produtora | HU-003, HU-055 | Nome público, Contato, Taxa |
| S02 | Configurações · Conta de recebimento | HU-007, HU-053, HU-054, HU-057 | Banco único, dados da conta, credenciais, meios aceitos (separados para kits e para ingressos), parcelas e taxas do C6 |
| S03 | Configurações · Regras de venda | HU-112, HU-050 | Regra, Reserva em minutos, Limite por pedido |
| S04 | Configurações · Políticas e textos | HU-172 | Documento, Versão, Status, Texto |
| S05 | Configurações · Modelos de e-mail | HU-173 | Modelo, Assunto, Corpo |
| S06 | Configurações · Equipe e convites | HU-004 | Nome, E-mail, Perfil |
| S07 | Configurações · Perfis de acesso | HU-005 | Perfil, Escopo |
| S08 | Configurações · Auditoria e privacidade | HU-066, HU-113, HU-114, HU-180 | Solicitação, Tipo, Situação |
| P01 | Portaria · Check-in | HU-070, HU-071, HU-074, HU-176 | Código de teste, Participante, Tipo, Situação |

## Limites da demonstração

Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.

O HTML complementa os quadros de referência do canvas. A reserva concorrente está especificada nos fluxos. Envio de e-mail, reembolso, conciliação, exportação e permissões reais pertencem à implementação. As telas de checkout e comprador permanecem no protótipo e nos fluxos existentes.
