# Histórias de Usuário — Gestão de Shows

Cada HU fica num arquivo próprio, na pasta do seu épico. Este arquivo é o índice. Depois de criar, renomear ou mover uma HU, rode `python3 docs/planejamento/historias/gerar_indice.py`: ele refaz as tabelas e transforma as menções "HU-NNN" em links.

Formato: **Como** [persona], **quero** [ação], **para** [benefício].
Prioridade (MoSCoW): **M** = Must, **S** = Should, **C** = Could, **W** = Won't (agora).
Origem: **SY** = inspirado no Sympla, **OD** = inspirado no Odoo Eventos, **NV** = necessidade própria/legal.

## Índice de Épicos

| Épico | Nome | HUs |
|---|---|---|
| [EP01](EP01-contas-e-permissoes/README.md) | Contas e Permissões | [HU-001](EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md) a [HU-007](EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) |
| [EP02](EP02-gestao-de-eventos/README.md) | Gestão de Eventos | [HU-010](EP02-gestao-de-eventos/HU-010-criar-evento.md) a [HU-019](EP02-gestao-de-eventos/HU-019-politica-do-evento.md), [HU-140](EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) a [HU-147](EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md) (facilidade de criação) |
| [EP03](EP03-local-do-evento/README.md) | Local do evento | [HU-020](EP03-local-do-evento/HU-020-cadastro-de-locais.md) (mapa, setores e lugares numerados: Release 3, branch `release-3-mapa-setores`) |
| [EP04](EP04-ingressos/README.md) | Ingressos | [HU-030](EP04-ingressos/HU-030-tipos-de-ingresso.md) a [HU-039](EP04-ingressos/HU-039-pacotes-multi-sessao.md) (HU-031 removida) |
| [EP05](EP05-vitrine-e-descoberta/README.md) | Vitrine e Descoberta | [HU-040](EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md) a [HU-045](EP05-vitrine-e-descoberta/HU-045-adicionar-ao-calendario.md) |
| [EP06](EP06-carrinho-checkout-e-pagamento/README.md) | Carrinho, Checkout e Pagamento | [HU-050](EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) a [HU-058](EP06-carrinho-checkout-e-pagamento/HU-058-fila-virtual-em-alta-demanda.md) |
| [EP07](EP07-area-do-participante/README.md) | Área do Participante | [HU-060](EP07-area-do-participante/HU-060-meus-ingressos.md) a [HU-066](EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md) |
| [EP08](EP08-check-in-e-credenciamento/README.md) | Check-in e Credenciamento | [HU-070](EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md) a [HU-072](EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md), [HU-074](EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md) a [HU-077](EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md) |
| [EP09](EP09-financeiro-e-recebimentos/README.md) | Financeiro e Recebimentos | [HU-080](EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md) a [HU-086](EP09-financeiro-e-recebimentos/HU-086-emissao-de-documentos-fiscais.md) |
| [EP10](EP10-marketing-e-comunicacao/README.md) | Marketing e Comunicação | [HU-091](EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md) a [HU-096](EP10-marketing-e-comunicacao/HU-096-pesquisa-e-avaliacao-pos-evento.md), [HU-130](EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a [HU-137](EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md) (cupons) |
| [EP11](EP11-relatorios-e-paineis/README.md) | Relatórios e Painéis | [HU-100](EP11-relatorios-e-paineis/HU-100-painel-do-evento.md) a [HU-104](EP11-relatorios-e-paineis/HU-104-relatorio-consolidado-da-produtora.md) |
| [EP12](EP12-administracao-do-sistema-e-lgpd/README.md) | Administração do sistema e LGPD | [HU-112](EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md) a [HU-116](EP12-administracao-do-sistema-e-lgpd/HU-116-fale-com-o-produtor.md) (HU-110 e HU-111 removidas) |
| [EP13](EP13-confirmacao-emissao-e-entrega/README.md) | Confirmação, emissão e entrega | [HU-120](EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md) a [HU-122](EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md) |
| [EP14](EP14-kits-de-ingressos-e-cupons-de-kit/README.md) | Kits de ingressos e cupons de kit | [HU-160](EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a [HU-165](EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md), [HU-167](EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md), [HU-197](EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md), [HU-181](EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md), [HU-182](EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md), [HU-183](EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md) |
| [EP15](EP15-cadastros-da-administracao/README.md) | Cadastros da administração | [HU-171](EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md) a [HU-177](EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md), [HU-179](EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md), [HU-180](EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) |
| [EP16](EP16-incentivo-a-cultura/README.md) | Incentivo à cultura | [HU-190](EP16-incentivo-a-cultura/HU-190-regras-de-incentivo.md) a [HU-196](EP16-incentivo-a-cultura/HU-196-acoes-formativas-e-lista-de-presenca.md) (Lei Rouanet e outras leis, como configuração) |

## Prioridade 1 — Jornada do administrador

O desenvolvimento começa pelo **administrador do evento**, nesta ordem. A visão do comprador vem depois e consome o que o administrador configurou.

| Passo | O que o administrador faz | HUs |
|---|---|---|
| 0. Configurar a produtora (uma vez) | Dados da produtora, conta de recebimento testada com meios de pagamento (separados para kits e ingressos) e parcelas, regras de venda, equipe e perfis, cadastros base (locais, categorias, tipos de entrada, políticas, modelos de e-mail) | [HU-003](EP01-contas-e-permissoes/HU-003-dados-da-produtora.md), [HU-004](EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), [HU-005](EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md), [HU-007](EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), [HU-020](EP03-local-do-evento/HU-020-cadastro-de-locais.md), [HU-112](EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md), [HU-171](EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md) a [HU-173](EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md), [HU-177](EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md), [HU-179](EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) |
| 1. Criar o evento | Assistente em 4 etapas, com o ingresso do espetáculo (Inteira e Meia, em qualquer lugar) o local de cada sessão e a capacidade do evento em cada local (até a capacidade máxima do local); várias sessões, carrossel de imagens, rascunho automático, pré-visualização, checklist e publicação | [HU-010](EP02-gestao-de-eventos/HU-010-criar-evento.md), [HU-011](EP02-gestao-de-eventos/HU-011-status-do-evento.md), [HU-012](EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-015](EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-016](EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md), [HU-140](EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) a [HU-145](EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md), [HU-147](EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md) |
| 2. Criar os cupons | Cupom rápido, tipos de desconto, regras de uso, link com cupom e gestão | [HU-130](EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a [HU-132](EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md), [HU-134](EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md), [HU-135](EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md) |
| 3. Venda de kits | Kits com vários descontos, gerando um cupom por item com uma quantidade de usos, usados depois na compra do ingresso; abertura e fechamento das vendas; caixa dos kits | [HU-160](EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a [HU-165](EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md), [HU-167](EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md), [HU-197](EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md), [HU-181](EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md), [HU-182](EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md), [HU-183](EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md) |

Observações da ordem:
- O passo 0 é feito uma vez na instalação. Sem a conta de recebimento testada ([HU-007](EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)), o evento pode ser criado e publicado, mas a venda de kits e a venda de ingressos pagos não abrem ([HU-012](EP02-gestao-de-eventos/HU-012-publicar-evento.md), [HU-143](EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md)).
- Os kits (passo 3) dependem dos passos 1 e 2: geram cupons, e cada uso de um cupom vale 1 ingresso do espetáculo, em qualquer lugar.
- Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.

### Mapa da administração (menu × telas × HUs)

Todas as telas do administrador usam o mesmo menu: **Eventos · Cupons · Kits · Cadastros · Financeiro · Relatórios · Configurações**. A tela de cada item está no [protótipo](../../../prototipo/README.md). Cada HU com tela mostra a imagem dela antes dos critérios de aceite ([todas as imagens](../../imagens/prototipo/)).

| Menu | Tela | HUs | Protótipo |
|---|---|---|---|
| Eventos | Meus eventos (estágios) | [HU-011](EP02-gestao-de-eventos/HU-011-status-do-evento.md) | T01 |
| | Assistente de criação, prévia, checklist, publicação | [HU-010](EP02-gestao-de-eventos/HU-010-criar-evento.md), 012, 140 a 145 | T02–T07 |
| | Painel do evento: visão geral e estado das vendas | [HU-100](EP11-relatorios-e-paineis/HU-100-painel-do-evento.md), 167, 181 | E01 |
| | Participantes | [HU-101](EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md) | E02 |
| | Cortesias | [HU-035](EP04-ingressos/HU-035-cortesias.md) | E03 |
| | Perguntas de inscrição (Release 2) | [HU-016](EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) | E04 |
| | Adiar ou cancelar evento | [HU-017](EP02-gestao-de-eventos/HU-017-adiar-evento.md), 018 | E05 |
| | Equipe da portaria do evento | [HU-176](EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | E06 |
| Cupons | Lista, criação e gestão | [HU-130](EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) a 132, 134, 135 | C01–C04 |
| Kits | Kits do evento selecionado | [HU-160](EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a 162, 167 | K01–K03 |
| Cadastros | Locais (nome, endereço, capacidade) | [HU-020](EP03-local-do-evento/HU-020-cadastro-de-locais.md) | A01 |
| | Tipos de entrada e meia-entrada | [HU-171](EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md), 032 | A02 |
| | Categorias de evento (Release 2) | [HU-179](EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) | A07 |
| | Clientes e pedidos | [HU-175](EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md) | A04 |
| Financeiro | Recebimentos e resultado por evento | [HU-080](EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), 081 | F01 |
| | Reembolsos | [HU-082](EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) | F02 |
| | Conciliação | [HU-083](EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md) | F03 |
| Relatórios | Catálogo de relatórios e exportações | [HU-101](EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md), 102, 103 | R01 |
| Configurações | Produtora | [HU-003](EP01-contas-e-permissoes/HU-003-dados-da-produtora.md) | S01 |
| | Conta de recebimento: meios de pagamento (kits e ingressos), parcelas | [HU-007](EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), 053, 054, 057 | S02 |
| | Regras de venda (reserva, limites) | [HU-112](EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md), 050 | S03 |
| | Políticas e textos legais | [HU-172](EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md) | S04 |
| | Modelos de e-mail | [HU-173](EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md) | S05 |
| | Equipe e perfis | [HU-004](EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), 005 | S06, S07 |
| | Auditoria e LGPD | [HU-113](EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md), 114, 180 | S08 |
| Portaria (celular) | Leitura de QR, alertas, busca manual | [HU-070](EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), 074, 071 | P01–P03 |

Regras que valem para todos os cadastros estão na [HU-177](EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md).

## Todas as HUs por épico

<!-- indice:inicio -->
124 HUs ativas.

### [EP01 — Contas e Permissões](EP01-contas-e-permissoes/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-001](EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md) | Cadastro de comprador | M | SY |
| [HU-002](EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md) | Login e recuperação de senha | M | SY |
| [HU-003](EP01-contas-e-permissoes/HU-003-dados-da-produtora.md) | Dados da produtora | M | NV |
| [HU-004](EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md) | Equipe: cadastro de usuários | M | SY |
| [HU-005](EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md) | Perfis de acesso | M | SY/OD |
| [HU-006](EP01-contas-e-permissoes/HU-006-autenticacao-em-dois-fatores.md) | Autenticação em dois fatores | S | NV |
| [HU-007](EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) | Conta de recebimento e meios de pagamento | M | NV |

### [EP02 — Gestão de Eventos](EP02-gestao-de-eventos/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-010](EP02-gestao-de-eventos/HU-010-criar-evento.md) | Criar evento | M | SY/OD |
| [HU-011](EP02-gestao-de-eventos/HU-011-status-do-evento.md) | Status do evento | M | OD |
| [HU-012](EP02-gestao-de-eventos/HU-012-publicar-evento.md) | Publicar evento | M | SY |
| [HU-013](EP02-gestao-de-eventos/HU-013-modelos-de-evento.md) | Modelos de evento | S | OD |
| [HU-014](EP02-gestao-de-eventos/HU-014-duplicar-evento.md) | Duplicar evento | S | SY |
| [HU-015](EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) | Múltiplas sessões | M | SY/OD |
| [HU-016](EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) | Perguntas de inscrição | S | OD |
| [HU-017](EP02-gestao-de-eventos/HU-017-adiar-evento.md) | Adiar evento | M | SY/NV |
| [HU-018](EP02-gestao-de-eventos/HU-018-cancelar-evento.md) | Cancelar evento | M | SY/NV |
| [HU-019](EP02-gestao-de-eventos/HU-019-politica-do-evento.md) | Política do evento | M | SY |
| [HU-140](EP02-gestao-de-eventos/HU-140-assistente-de-criacao-em-etapas.md) | Assistente de criação em etapas | M | SY |
| [HU-141](EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md) | Salvamento automático de rascunho | M | NV |
| [HU-142](EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md) | Pré-visualização da página do evento | M | SY |
| [HU-143](EP02-gestao-de-eventos/HU-143-checklist-de-publicacao.md) | Checklist de publicação | M | NV |
| [HU-144](EP02-gestao-de-eventos/HU-144-criacao-rapida-de-ingressos.md) | Criação rápida de ingressos | M | SY/NV |
| [HU-145](EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md) | Imagens do evento (carrossel) e capa | M | NV |
| [HU-146](EP02-gestao-de-eventos/HU-146-criacao-de-evento-pelo-celular.md) | Criação de evento pelo celular | S | NV |
| [HU-147](EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md) | Agendar publicação e abertura de vendas | M | SY |
| [HU-148](EP02-gestao-de-eventos/HU-148-evento-visivel-so-por-link.md) | Evento visível só por link | C | OD |

### [EP03 — Local do evento](EP03-local-do-evento/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-020](EP03-local-do-evento/HU-020-cadastro-de-locais.md) | Cadastro de locais | M | SY |

### [EP04 — Ingressos](EP04-ingressos/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-030](EP04-ingressos/HU-030-tipos-de-ingresso.md) | Tipos de ingresso | M | SY/OD |
| [HU-032](EP04-ingressos/HU-032-meia-entrada.md) | Meia-entrada | M | NV |
| [HU-034](EP04-ingressos/HU-034-ingresso-oculto-com-codigo.md) | Ingresso oculto / com código | S | SY |
| [HU-035](EP04-ingressos/HU-035-cortesias.md) | Cortesias | M | SY/OD |
| [HU-038](EP04-ingressos/HU-038-lista-de-espera.md) | Lista de espera | C | OD |
| [HU-039](EP04-ingressos/HU-039-pacotes-multi-sessao.md) | Pacotes multi-sessão (passaporte) | C | NV |

### [EP05 — Vitrine e Descoberta](EP05-vitrine-e-descoberta/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-040](EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md) | Página inicial / vitrine | M | SY |
| [HU-041](EP05-vitrine-e-descoberta/HU-041-busca-e-filtros.md) | Busca e filtros | S | SY |
| [HU-042](EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md) | Página do evento | M | SY |
| [HU-043](EP05-vitrine-e-descoberta/HU-043-compartilhar-evento.md) | Compartilhar evento | S | SY |
| [HU-045](EP05-vitrine-e-descoberta/HU-045-adicionar-ao-calendario.md) | Adicionar ao calendário | S | OD |

### [EP06 — Carrinho, Checkout e Pagamento](EP06-carrinho-checkout-e-pagamento/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-050](EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) | Reserva temporária no carrinho | M | SY/NV |
| [HU-051](EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md) | Dados dos participantes | M | SY/OD |
| [HU-052](EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md) | Aplicar cupom | M | SY |
| [HU-053](EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md) | Pagamento via PIX | M | NV |
| [HU-054](EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md) | Pagamento com cartão de crédito | M | SY |
| [HU-055](EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md) | Taxa de conveniência (fora do produto) | W | SY |
| [HU-056](EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md) | Confirmação do pedido e envio do ingresso | M | SY/OD |
| [HU-057](EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md) | Pagamento via boleto | S | SY |
| [HU-058](EP06-carrinho-checkout-e-pagamento/HU-058-fila-virtual-em-alta-demanda.md) | Fila virtual em alta demanda | C | NV |
| [HU-059](EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md) | Compra para várias pessoas | S | NV |

### [EP07 — Área do Participante](EP07-area-do-participante/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-060](EP07-area-do-participante/HU-060-meus-ingressos.md) | Meus ingressos | M | SY |
| [HU-061](EP07-area-do-participante/HU-061-editar-dados-do-participante.md) | Editar dados do participante | S | SY |
| [HU-062](EP07-area-do-participante/HU-062-transferir-ingresso.md) | Transferir ingresso | C | SY |
| [HU-063](EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md) | Solicitar cancelamento/reembolso | M | NV |
| [HU-064](EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md) | Ingresso na carteira digital | S | NV |
| [HU-066](EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md) | Exportar/excluir meus dados | M | NV (LGPD) |
| [HU-067](EP07-area-do-participante/HU-067-ingressos-em-meu-nome.md) | Ingressos em meu nome | S | NV |

### [EP08 — Check-in e Credenciamento](EP08-check-in-e-credenciamento/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-070](EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md) | Check-in por QR Code | M | SY |
| [HU-071](EP08-check-in-e-credenciamento/HU-071-check-in-manual.md) | Check-in manual | M | SY |
| [HU-072](EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md) | Consulta offline na portaria | S | SY/NV |
| [HU-074](EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md) | Alerta de meia-entrada | M | NV/OD |
| [HU-075](EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md) | Painel de entrada em tempo real | M (contagem básica) | SY |
| [HU-076](EP08-check-in-e-credenciamento/HU-076-impressao-de-cracha-pulseira.md) | Impressão de crachá/pulseira | C | OD |
| [HU-077](EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md) | Desfazer check-in | S | NV |

### [EP09 — Financeiro e Recebimentos](EP09-financeiro-e-recebimentos/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-080](EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md) | Painel financeiro do evento | M | SY |
| [HU-081](EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md) | Recebimentos na conta da produtora | M | NV |
| [HU-082](EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) | Gestão de reembolsos | M | NV |
| [HU-083](EP09-financeiro-e-recebimentos/HU-083-conciliacao-com-gateway.md) | Conciliação com gateway | S | NV |
| [HU-084](EP09-financeiro-e-recebimentos/HU-084-chargeback.md) | Chargeback | S | NV |
| [HU-085](EP09-financeiro-e-recebimentos/HU-085-vendas-presenciais.md) | Vendas presenciais (bilheteria) | S | NV |
| [HU-086](EP09-financeiro-e-recebimentos/HU-086-emissao-de-documentos-fiscais.md) | Emissão de documentos fiscais | C | NV |
| [HU-198](EP09-financeiro-e-recebimentos/HU-198-custos-do-evento.md) | Custos do evento | S | NV |
| [HU-199](EP09-financeiro-e-recebimentos/HU-199-resultado-do-evento.md) | Resultado do evento por fonte | S | NV |
| [HU-200](EP09-financeiro-e-recebimentos/HU-200-simulador-de-preco.md) | Simulador de preço do ingresso e do kit | S | NV |

### [EP10 — Marketing e Comunicação](EP10-marketing-e-comunicacao/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-091](EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md) | Comunicações automáticas agendadas | M | OD |
| [HU-092](EP10-marketing-e-comunicacao/HU-092-mensagem-em-massa-aos-participantes.md) | Mensagem em massa aos participantes | S | SY |
| [HU-093](EP10-marketing-e-comunicacao/HU-093-promoters-links-e-cupons.md) | Promoters: links e cupons com comissão | S | SY |
| [HU-094](EP10-marketing-e-comunicacao/HU-094-pixel-e-utm.md) | Pixel e UTM | S | SY |
| [HU-095](EP10-marketing-e-comunicacao/HU-095-notificacoes-por-whatsapp-sms.md) | Notificações por WhatsApp/SMS | C | OD |
| [HU-096](EP10-marketing-e-comunicacao/HU-096-pesquisa-e-avaliacao-pos-evento.md) | Pesquisa e avaliação pós-evento | C | OD |
| [HU-130](EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) | Criação rápida de cupom | M | SY |
| [HU-131](EP10-marketing-e-comunicacao/HU-131-tipos-de-desconto.md) | Tipos de desconto | M | SY |
| [HU-132](EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md) | Regras de uso do cupom | M | SY/NV |
| [HU-133](EP10-marketing-e-comunicacao/HU-133-geracao-de-cupons-em-massa.md) | Geração de cupons em massa | S | SY |
| [HU-134](EP10-marketing-e-comunicacao/HU-134-link-com-cupom-aplicado.md) | Link com cupom aplicado | M | SY |
| [HU-135](EP10-marketing-e-comunicacao/HU-135-gerenciar-cupons.md) | Gerenciar cupons (pausar, duplicar, editar) | M | SY |
| [HU-137](EP10-marketing-e-comunicacao/HU-137-desempenho-do-cupom.md) | Desempenho do cupom | S | SY |

### [EP11 — Relatórios e Painéis](EP11-relatorios-e-paineis/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-100](EP11-relatorios-e-paineis/HU-100-painel-do-evento.md) | Painel do evento (vendas em tempo real) | M | SY |
| [HU-101](EP11-relatorios-e-paineis/HU-101-lista-de-participantes.md) | Lista de participantes | M | SY/OD |
| [HU-102](EP11-relatorios-e-paineis/HU-102-relatorio-de-origem-das-vendas.md) | Relatório de origem das vendas | S | SY |
| [HU-103](EP11-relatorios-e-paineis/HU-103-relatorio-de-check-in.md) | Relatório de check-in | S | SY |
| [HU-104](EP11-relatorios-e-paineis/HU-104-relatorio-consolidado-da-produtora.md) | Relatório consolidado da produtora | C | NV |

### [EP12 — Administração do sistema e LGPD](EP12-administracao-do-sistema-e-lgpd/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-112](EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md) | Regras de venda | M | NV |
| [HU-113](EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md) | Trilha de auditoria | M | NV |
| [HU-114](EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md) | Gestão de consentimentos (LGPD) | M | NV |
| [HU-116](EP12-administracao-do-sistema-e-lgpd/HU-116-fale-com-o-produtor.md) | Fale com o produtor | C | SY |

### [EP13 — Confirmação, emissão e entrega](EP13-confirmacao-emissao-e-entrega/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-120](EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md) | Confirmar pedido gratuito | M | OD/NV |
| [HU-121](EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md) | Confirmar pagamentos de forma consistente | M | NV |
| [HU-122](EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md) | Recuperar falhas de emissão e entrega | M | NV |

### [EP14 — Kits de ingressos e cupons de kit](EP14-kits-de-ingressos-e-cupons-de-kit/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-160](EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) | Cadastrar kit | M | NV |
| [HU-161](EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md) | Regras de desconto e validade por item do kit | M | NV |
| [HU-162](EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md) | Desconto a definir | M | NV |
| [HU-163](EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md) | Vender ou emitir o kit | M | NV |
| [HU-164](EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) | Cupons do kit | M | NV |
| [HU-165](EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) | Aplicar cupons de kit na compra de ingressos | M | NV |
| [HU-167](EP14-kits-de-ingressos-e-cupons-de-kit/HU-167-painel-de-kits.md) | Painel de kits | M | NV |
| [HU-181](EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md) | Abrir e fechar a venda de kits e de ingressos | M | NV |
| [HU-182](EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md) | Caixa antecipado dos kits | M | NV |
| [HU-183](EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md) | Regerar cupom de kit vazado | M | NV |
| [HU-184](EP14-kits-de-ingressos-e-cupons-de-kit/HU-184-pix-automatico-do-kit.md) | Pix Automático do kit | G | NV |
| [HU-197](EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md) | Vitrine de kits (/VendaKit) | M | NV |

### [EP15 — Cadastros da administração](EP15-cadastros-da-administracao/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-171](EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md) | Tipos de entrada e regras de meia-entrada | M | NV |
| [HU-172](EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md) | Políticas e textos legais | M | NV |
| [HU-173](EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md) | Modelos de e-mail | M | OD |
| [HU-175](EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md) | Clientes e pedidos | M | SY |
| [HU-176](EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | Equipe da portaria por evento | M | NV |
| [HU-177](EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md) | Regras gerais dos cadastros | M | NV |
| [HU-179](EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) | Manter categorias de evento | S | NV |
| [HU-180](EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) | Acompanhar solicitações de privacidade | M | NV |

### [EP16 — Incentivo à cultura](EP16-incentivo-a-cultura/README.md)

| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-190](EP16-incentivo-a-cultura/HU-190-regras-de-incentivo.md) | Regras de incentivo | S | NV |
| [HU-191](EP16-incentivo-a-cultura/HU-191-evento-incentivado.md) | Evento incentivado | S | NV |
| [HU-192](EP16-incentivo-a-cultura/HU-192-plano-de-distribuicao-por-cotas.md) | Plano de distribuição por cotas | S | NV |
| [HU-193](EP16-incentivo-a-cultura/HU-193-cortesias-para-entidades.md) | Cortesias para entidades | S | NV |
| [HU-194](EP16-incentivo-a-cultura/HU-194-bordero-por-sessao.md) | Borderô por sessão | S | NV |
| [HU-195](EP16-incentivo-a-cultura/HU-195-relatorio-de-democratizacao-de-acesso.md) | Relatório de democratização de acesso | S | NV |
| [HU-196](EP16-incentivo-a-cultura/HU-196-acoes-formativas-e-lista-de-presenca.md) | Ações formativas e lista de presença | C | NV |
<!-- indice:fim -->
