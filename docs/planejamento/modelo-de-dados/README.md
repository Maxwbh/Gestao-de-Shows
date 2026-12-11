# Modelo de dados — DER e modelos do banco

Modelo de dados do Gestão de Shows para as **75 histórias da Release 1 (MVP)**, em **Django + PostgreSQL** ([arquitetura](../arquitetura.md)). Proposta de 09/12/2026, para validação com o time.

Diagramas UML (classes, casos de uso, sequência, estados e atividades): [UML](../uml/README.md).

| Arquivo | O que é |
|---|---|
| Este README | Convenções, DER geral, DER por domínio, regras, ciclos de vida, HUs × tabelas e o que fica para depois |
| [`app/`](../../../app/) | Código da aplicação (desde o marco 0, 09/12/2026): `models.py` de cada módulo, migrações versionadas e testes das regras do banco no PostgreSQL 16 |
| [`gerar_der.py`](gerar_der.py), [`gerar_uml_classes.py`](gerar_uml_classes.py) | Geradores do DER e dos diagramas de classes, a partir dos modelos de `app/` |
| [`schema.sql`](schema.sql) | Esquema PostgreSQL gerado pelas migrações (tabelas, chaves, índices e constraints) |

Os diagramas abaixo são **gerados a partir dos modelos** ([`gerar_der.py`](gerar_der.py), que lê os modelos de `app/`): mudou o modelo, gere de novo, e o DER acompanha.

## 1. Convenções

- **Uma produtora por instalação** ([HU-003](../historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)): não há chave de organização nas tabelas. Produtora, regras de venda e conta de recebimento são tabelas de linha única (`id = 1`, garantido por constraint).
- **Nomes em português**, no singular. Tabelas no padrão do Django: `<módulo>_<modelo>` (ex.: `pedidos_pedido`).
- **Chave primária** `bigint` gerada (identity). Códigos públicos (nº do pedido, código do cupom, código curto do ingresso, slug) são colunas próprias, únicas.
- **Valores** em `numeric(12,2)`, em reais; percentuais em `numeric(5,2)`. **Datas** sempre com fuso (`timestamptz`); o fuso de exibição vem do evento.
- **Cadastros não são excluídos quando em uso**: ficam inativos (`ativo`), e o nome é único sem diferenciar maiúsculas e acentos (`nome_normalizado`) ([HU-177](../historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)).
- **CPF, CNPJ e celular planos** (usuário, 09/12/2026): guardados sem cifra, só com os dígitos, validados por constraint. A tela mostra o CPF mascarado (`***.456.789-**`), menos na listagem do Financeiro, que mostra o CPF completo para a prestação de contas da Lei Rouanet ([HU-081](../historias/EP09-financeiro-e-recebimentos/HU-081-recebimentos-na-conta-da-produtora.md)). Só o token da Cobranca-API fica cifrado (`text_cifrado`).
- **Sem anonimização** (usuário, 09/12/2026): fica para o futuro, sem release definida ([roadmap](../roadmap.md)).
- **Não existe lote** de ingresso nem de kit: outro preço = outro ingresso ou outro kit ([HU-160](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md)).
- **Uma linha por unidade vendida**: cada ingresso e cada kit do pedido é um `ItemPedido`.

## 2. Módulos

O monólito modular tem um módulo (app Django) por assunto:

| Módulo | Tabelas | HUs principais |
|---|---|---|
| `contas` | Usuario, MembroEquipe, ConviteEquipe | [HU-001](../historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), 002, 004, 005 |
| `configuracoes` | Produtora, RegrasVenda, ContaRecebimento | [HU-003](../historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md), 007, 055, 112 |
| `cadastros` | Local, TipoEntrada, CategoriaEvento, VersaoTextoLegal | [HU-020](../historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md), 019, 171, 172, 177 |
| `eventos` | Evento, EventoLocal, Sessao, ImagemEvento, JanelaVenda, HistoricoStatusEvento, Adiamento, AdiamentoSessao | [HU-010](../historias/EP02-gestao-de-eventos/HU-010-criar-evento.md) a 018, 140 a 147, 181 |
| `ingressos` | TipoIngresso, TipoIngressoEntrada, EstoqueSessao | [HU-030](../historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), 032, 144 |
| `kits` | Kit, ItemKit | [HU-160](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a 163, 167, 168 |
| `cupons` | Cupom, UsoCupom | [HU-035](../historias/EP04-ingressos/HU-035-cortesias.md), 052, 130 a 135, 164, 165, 183 |
| `pedidos` | Carrinho, ItemCarrinho, Pedido, ItemPedido, Ingresso | [HU-050](../historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), 051, 056, 060, 120, 122 |
| `pagamentos` | Cobranca, AvisoPagamento | [HU-053](../historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), 054, 121 |
| `financeiro` | Reembolso, ItemReembolso | [HU-063](../historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md), 082 (painéis [HU-080](../historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), 081, 182 são consultas) |
| `portaria` | AcessoPortaria, Leitor, Entrada, Ocorrencia | [HU-070](../historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), 071, 074, 075, 176 |
| `comunicacao` | ModeloEmail, ComunicacaoAgendada, EnvioEmail | [HU-091](../historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md), 122, 173 |
| `privacidade` | RegistroAuditoria, Consentimento, SolicitacaoPrivacidade, HistoricoSolicitacao | [HU-066](../historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md), 113, 114, 180 |

São 44 entidades. Com as tabelas de ligação (muitos-para-muitos) e as do próprio Django (permissões, migrações), o banco tem 55 tabelas.

## 3. DER geral (núcleo)

Só as entidades do núcleo e as ligações de negócio; com o Usuario, só comprador, titular e usuário. Ficam de fora, e aparecem nos diagramas por domínio (seção 4) com os atributos: configurações de linha única (Produtora, RegrasVenda, ContaRecebimento), convites, carrinho, históricos, avisos de pagamento, e-mails, auditoria e LGPD.

<!-- der:geral:inicio -->
```mermaid
erDiagram
    Usuario
    MembroEquipe
    Local
    TipoEntrada
    CategoriaEvento
    VersaoTextoLegal
    Evento
    EventoLocal
    ImagemEvento
    Sessao
    JanelaVenda
    Adiamento
    TipoIngresso
    TipoIngressoEntrada
    EstoqueSessao
    Kit
    ItemKit
    Cupom
    FaixaCupom
    UsoCupom
    Pedido
    AceitePolitica
    ItemPedido
    Ingresso
    Cobranca
    Reembolso
    ItemReembolso
    AcessoPortaria
    Leitor
    Entrada
    Ocorrencia
    Usuario ||--o| MembroEquipe : "usuario"
    MembroEquipe }o--o{ Evento : "eventos_permitidos"
    Evento |o--o{ VersaoTextoLegal : "evento"
    CategoriaEvento |o--o{ Evento : "categoria"
    Evento ||--o{ EventoLocal : "evento"
    Local ||--o{ EventoLocal : "local"
    Evento ||--o{ ImagemEvento : "evento"
    EventoLocal ||--o{ Sessao : "evento_local"
    Evento ||--o{ JanelaVenda : "evento"
    Evento ||--o{ Adiamento : "evento"
    Evento ||--o{ TipoIngresso : "evento"
    TipoIngresso }o--o{ TipoEntrada : "tipos_entrada"
    TipoIngresso ||--o{ TipoIngressoEntrada : "tipo_ingresso"
    TipoEntrada ||--o{ TipoIngressoEntrada : "tipo_entrada"
    TipoIngresso ||--o{ EstoqueSessao : "tipo_ingresso"
    Sessao ||--o{ EstoqueSessao : "sessao"
    Evento ||--o{ Kit : "evento"
    Kit |o--o{ Kit : "duplicado_de"
    Kit ||--o{ ItemKit : "kit"
    ItemPedido |o--o{ Cupom : "kit_vendido"
    ItemKit |o--o{ Cupom : "item_kit"
    Usuario |o--o{ Cupom : "titular"
    Cupom |o--o| Cupom : "substituido_por"
    Cupom }o--o{ Evento : "eventos"
    Cupom }o--o{ TipoIngresso : "tipos_ingresso"
    Cupom ||--o{ FaixaCupom : "cupom"
    Cupom ||--o{ UsoCupom : "cupom"
    Pedido ||--o{ UsoCupom : "pedido"
    ItemPedido |o--o{ UsoCupom : "item"
    Usuario ||--o{ UsoCupom : "usuario"
    FaixaCupom |o--o{ UsoCupom : "faixa"
    Usuario ||--o{ Pedido : "comprador"
    Pedido ||--o{ AceitePolitica : "pedido"
    VersaoTextoLegal ||--o{ AceitePolitica : "versao"
    Pedido ||--o{ ItemPedido : "pedido"
    Sessao |o--o{ ItemPedido : "sessao"
    TipoIngresso |o--o{ ItemPedido : "tipo_ingresso"
    TipoEntrada |o--o{ ItemPedido : "tipo_entrada"
    Kit |o--o{ ItemPedido : "kit"
    ItemPedido ||--o| Ingresso : "item"
    Sessao ||--o{ Ingresso : "sessao"
    Pedido ||--o{ Cobranca : "pedido"
    Pedido ||--o{ Reembolso : "pedido"
    Reembolso ||--o{ ItemReembolso : "reembolso"
    ItemPedido ||--o{ ItemReembolso : "item"
    Evento ||--o{ AcessoPortaria : "evento"
    Usuario ||--o{ AcessoPortaria : "usuario"
    Evento ||--o{ Leitor : "evento"
    Ingresso ||--o| Entrada : "ingresso"
    Sessao ||--o{ Entrada : "sessao"
    Leitor ||--o{ Entrada : "leitor"
    Sessao ||--o{ Ocorrencia : "sessao"
    Ingresso |o--o{ Ocorrencia : "ingresso"
    Leitor |o--o{ Ocorrencia : "leitor"
```
<!-- der:geral:fim -->

## 4. DER por domínio

Notação: `PK` chave primária, `FK` chave estrangeira, `UK` valor único. Entre aspas, os valores possíveis ou "opcional". `criado_em` e `atualizado_em` existem em quase todas as tabelas e não aparecem nos diagramas.

### 4.1 Contas e configurações

Comprador e equipe usam a mesma conta (`Usuario`). Quem é da equipe tem um `MembroEquipe` com o perfil fixo (Administrador, Produtor, Financeiro, Portaria) e, se quiser, os eventos permitidos. As credenciais do banco **não** ficam no banco de dados: só o token opaco da Cobranca-API ([HU-007](../historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)).

<!-- der:contas:inicio -->
```mermaid
erDiagram
    Usuario {
        bigint id PK
        varchar nome
        varchar email UK
        timestamptz email_confirmado_em "opcional"
        varchar cpf UK "opcional"
        varchar celular
        smallint tentativas_login_invalidas
        timestamptz bloqueado_ate "opcional"
        bool is_active
        bool is_staff
    }
    MembroEquipe {
        bigint id PK
        bigint usuario_id FK,UK
        varchar perfil "administrador produtor financeiro portaria"
        varchar situacao "ativo suspenso"
        timestamptz ultimo_acesso_em "opcional"
        timestamptz suspenso_em "opcional"
    }
    ConviteEquipe {
        bigint id PK
        varchar nome
        varchar email
        varchar perfil "administrador produtor financeiro portaria"
        varchar token_hash UK
        timestamptz expira_em
        varchar situacao "pendente aceito cancelado expirado"
        bigint convidado_por_id FK
        timestamptz reenviado_em "opcional"
        bigint aceito_por_id FK "opcional"
    }
    Produtora {
        varchar cep
        varchar logradouro
        varchar numero
        varchar complemento
        varchar bairro
        varchar cidade
        varchar uf
        smallint id PK
        varchar razao_social
        varchar nome_fantasia
        varchar cnpj UK
        varchar inscricao_municipal
        varchar email_contato
        varchar telefone
        varchar site
        jsonb redes_sociais
        arquivo logo
        varchar cor_destaque
        varchar taxa_conveniencia_tipo "nao_cobrar valor percentual"
        numeric taxa_conveniencia_valor
    }
    RegrasVenda {
        smallint id PK
        smallint reserva_minutos "5 10 15 30"
        smallint prazo_pagamento_minutos "10 15 30"
        smallint limite_ingressos_por_pedido
        smallint prazo_arrependimento_dias
        smallint cupons_por_pedido
    }
    ContaRecebimento {
        smallint id PK
        varchar banco "c6 sicoob inter itau"
        varchar agencia
        varchar conta
        varchar convenio
        varchar carteira
        varchar chave_pix
        varchar ambiente "sandbox producao"
        text_cifrado token_cobranca_api
        varchar certificado_cn
        varchar certificado_cnpj
        date certificado_valido_ate "opcional"
        varchar situacao "nao_configurada nao_testada conectada com_erro"
        timestamptz testado_em "opcional"
        text ultimo_erro
        bool kits_pix
        bool kits_cartao
        bool kits_boleto
        bool ingressos_pix
        bool ingressos_cartao
        bool ingressos_boleto
        smallint cartao_parcelas_max
        smallint cartao_sem_juros_ate
        numeric_5_2 cartao_taxa_base
        numeric_5_2 cartao_adicional_por_parcela
        numeric_12_2 cartao_tarifa_por_venda
        bool cartao_repassar_tarifa
        smallint boleto_vencimento_dias_uteis
        smallint boleto_aceitar_ate_dias_antes
    }
    Usuario ||--o| MembroEquipe : "usuario"
    MembroEquipe }o--o{ Evento : "eventos_permitidos"
    Usuario ||--o{ ConviteEquipe : "convidado_por"
    Usuario |o--o{ ConviteEquipe : "aceito_por"
    ConviteEquipe }o--o{ Evento : "eventos_permitidos"
```
<!-- der:contas:fim -->

### 4.2 Evento, sessões e ingressos

Cada sessão tem data e horário e aponta para `EventoLocal` (evento + local), não para Evento e Local separados (usuário, 09/12/2026): o banco garante que toda sessão tem a capacidade do evento no seu local. O mesmo evento pode ter sessões em locais diferentes. A capacidade tem dois níveis (usuário, 09/12/2026): o local tem a capacidade máxima (`Local.capacidade_maxima`, ex.: 600) e `EventoLocal` guarda a capacidade do evento naquele local (ex.: 520), que vale para todas as sessões do evento ali e não passa da do local ([HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). `JanelaVenda` guarda os dois controles independentes, venda de kits e venda de ingressos, manual ou por data ([HU-181](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). A política do evento é uma `VersaoTextoLegal`: sem evento, é o texto padrão da produtora; com evento, o texto próprio dele ([HU-019](../historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)). `EstoqueSessao` conta os ingressos e as meias de cada tipo de ingresso em cada sessão.

<!-- der:evento:inicio -->
```mermaid
erDiagram
    Local {
        bigint id PK
        varchar nome
        varchar nome_normalizado UK
        bool ativo
        varchar cep
        varchar logradouro
        varchar numero
        varchar complemento
        varchar bairro
        varchar cidade
        varchar uf
        varchar fuso_horario
        int capacidade_maxima
        bool tem_rampa
        bool tem_banheiro_adaptado
        varchar estacionamento
        text observacoes
        imagem foto
        numeric latitude "opcional"
        numeric longitude "opcional"
    }
    TipoEntrada {
        bigint id PK
        varchar nome
        varchar nome_normalizado UK
        bool ativo
        varchar regra_preco "percentual valor_fixo gratuito"
        numeric_5_2 percentual_inteira "opcional"
        numeric_12_2 valor_fixo "opcional"
        bool eh_meia_entrada
        varchar grupo_com_direito
        text documentos_aceitos
        bool conta_na_cota_meia
        bool conta_no_maximo_meias
        bool exige_conferencia_portaria
    }
    CategoriaEvento {
        bigint id PK
        varchar nome
        varchar nome_normalizado UK
        bool ativo
        smallint ordem
    }
    VersaoTextoLegal {
        bigint id PK
        varchar tipo "termos privacidade politica_evento"
        bigint evento_id FK "opcional"
        int versao
        varchar titulo
        text texto
        varchar situacao "rascunho publicada substituida"
        timestamptz publicada_em "opcional"
        bigint publicada_por_id FK "opcional"
    }
    Evento {
        bigint id PK
        varchar nome
        varchar slug UK
        text descricao
        bigint categoria_id FK "opcional"
        varchar classificacao "L 10 12 14 16 18"
        varchar fuso_horario
        varchar status "rascunho publicado vendas_encerradas realizado cancelado"
        varchar visibilidade "publico privado"
        timestamptz publicar_em "opcional"
        timestamptz publicado_em "opcional"
        timestamptz data_local_definidos_em "opcional"
        smallint etapa_assistente
        bool usa_politica_padrao
        varchar taxa_conveniencia_tipo
        numeric_12_2 taxa_conveniencia_valor "opcional"
        smallint limite_ingressos_por_pedido "opcional"
        timestamptz cancelado_em "opcional"
        bigint cancelado_por_id FK "opcional"
        text motivo_cancelamento
        bigint criado_por_id FK
    }
    EventoLocal {
        bigint id PK
        bigint evento_id FK
        bigint local_id FK
        int capacidade
    }
    HistoricoStatusEvento {
        bigint id PK
        bigint evento_id FK
        varchar de "rascunho publicado vendas_encerradas realizado cancelado"
        varchar para "rascunho publicado vendas_encerradas realizado cancelado"
        bigint usuario_id FK "opcional"
        timestamptz em
    }
    ImagemEvento {
        bigint id PK
        bigint evento_id FK
        imagem arquivo
        smallint ordem
        varchar texto_alternativo
    }
    Sessao {
        bigint id PK
        bigint evento_local_id FK
        timestamptz inicio
        timestamptz termino "opcional"
        timestamptz abertura_portoes "opcional"
        int ocupados
        bool ativa
    }
    JanelaVenda {
        bigint id PK
        bigint evento_id FK
        varchar tipo "kits ingressos"
        varchar modo "manual por_data"
        timestamptz inicio "opcional"
        timestamptz fim "opcional"
        varchar estado_manual "aberta fechada"
        timestamptz primeira_abertura_em "opcional"
        varchar bloqueio_motivo
    }
    Adiamento {
        bigint id PK
        bigint evento_id FK
        text motivo
        date prazo_reembolso_ate
        bool estender_validade_cupons
        int participantes_avisados
        bigint feito_por_id FK
    }
    AdiamentoSessao {
        bigint id PK
        bigint adiamento_id FK
        bigint sessao_id FK
        timestamptz inicio_anterior
        timestamptz inicio_novo
    }
    TipoIngresso {
        bigint id PK
        bigint evento_id FK
        varchar nome
        varchar descricao
        numeric_12_2 preco_inteira
        int quantidade_por_sessao "opcional"
        smallint limite_por_pedido
        timestamptz venda_inicio "opcional"
        timestamptz venda_fim "opcional"
        bool visivel
        smallint ordem
        bool ativo
        bool tem_meia
        varchar meia_regra "percentual valor_fixo"
        numeric_5_2 meia_percentual
        numeric_12_2 meia_valor "opcional"
        int max_meias_por_sessao "opcional"
    }
    TipoIngressoEntrada {
        bigint id PK
        bigint tipo_ingresso_id FK
        bigint tipo_entrada_id FK
    }
    EstoqueSessao {
        bigint id PK
        bigint tipo_ingresso_id FK
        bigint sessao_id FK
        int ocupados
        int meias_ocupadas
    }
    Evento |o--o{ VersaoTextoLegal : "evento"
    Usuario |o--o{ VersaoTextoLegal : "publicada_por"
    CategoriaEvento |o--o{ Evento : "categoria"
    Usuario |o--o{ Evento : "cancelado_por"
    Usuario ||--o{ Evento : "criado_por"
    Evento ||--o{ EventoLocal : "evento"
    Local ||--o{ EventoLocal : "local"
    Evento ||--o{ HistoricoStatusEvento : "evento"
    Usuario |o--o{ HistoricoStatusEvento : "usuario"
    Evento ||--o{ ImagemEvento : "evento"
    EventoLocal ||--o{ Sessao : "evento_local"
    Evento ||--o{ JanelaVenda : "evento"
    Evento ||--o{ Adiamento : "evento"
    Usuario ||--o{ Adiamento : "feito_por"
    Adiamento ||--o{ AdiamentoSessao : "adiamento"
    Sessao ||--o{ AdiamentoSessao : "sessao"
    Evento ||--o{ TipoIngresso : "evento"
    TipoIngresso }o--o{ TipoEntrada : "tipos_entrada"
    TipoIngresso ||--o{ TipoIngressoEntrada : "tipo_ingresso"
    TipoEntrada ||--o{ TipoIngressoEntrada : "tipo_entrada"
    TipoIngresso ||--o{ EstoqueSessao : "tipo_ingresso"
    Sessao ||--o{ EstoqueSessao : "sessao"
```
<!-- der:evento:fim -->

### 4.3 Kits e cupons

Cupom promocional, de cortesia e de kit ficam na mesma tabela, com a `origem`: o código é único na produtora e a compra trata todos pela mesma regra de uso. O kit vendido é um `ItemPedido` (tipo kit); cada `ItemKit` gera um cupom por kit vendido, com o titular e os usos ([HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)). A regeração liga o código antigo ao novo (`substituido_por`, [HU-183](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)). `FaixaCupom` guarda as faixas opcionais (ex.: 100% nos 2 primeiros usos, depois o desconto do cupom); `UsoCupom.faixa` registra a faixa de cada uso ([HU-132](../historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md)).

<!-- der:kits-cupons:inicio -->
```mermaid
erDiagram
    Kit {
        bigint id PK
        varchar nome
        varchar nome_normalizado
        bool ativo
        bigint evento_id FK
        text descricao
        numeric_12_2 preco
        int quantidade_disponivel
        int ocupados
        timestamptz venda_inicio "opcional"
        timestamptz venda_fim "opcional"
        bool pausado
        varchar prefixo_codigo
        bigint duplicado_de_id FK "opcional"
    }
    ItemKit {
        bigint id PK
        bigint kit_id FK
        smallint ordem
        int usos "opcional"
        varchar tipo_desconto "percentual valor_ingresso a_definir"
        numeric valor_desconto "opcional"
        bool desconto_extra
        varchar validade "ate entre a_partir sem_prazo"
        timestamptz valido_de "opcional"
        timestamptz valido_ate "opcional"
        timestamptz desconto_definido_em "opcional"
        bigint desconto_definido_por_id FK "opcional"
    }
    Cupom {
        bigint id PK
        varchar codigo
        varchar codigo_normalizado UK
        varchar origem "promocional cortesia kit"
        varchar situacao "ativo a_definir pausado cancelado expirado finalizado"
        varchar tipo_desconto "percentual valor_ingresso valor_pedido gratuito a_definir"
        numeric valor_desconto "opcional"
        varchar vale_para "inteira_e_meia so_inteira so_meia"
        int limite_usos "opcional"
        int usos_feitos
        smallint usos_por_cpf "opcional"
        smallint min_ingressos_pedido "opcional"
        smallint max_ingressos_pedido "opcional"
        timestamptz valido_de "opcional"
        timestamptz valido_ate "opcional"
        varchar destinatario_nome
        varchar destinatario_email
        timestamptz enviado_em "opcional"
        bigint kit_vendido_id FK "opcional"
        bigint item_kit_id FK "opcional"
        bigint titular_id FK "opcional"
        bigint substituido_por_id FK,UK "opcional"
        text motivo_regeracao
        bigint regerado_por_id FK "opcional"
        timestamptz regerado_em "opcional"
        bigint criado_por_id FK "opcional"
    }
    FaixaCupom {
        bigint id PK
        bigint cupom_id FK
        smallint ordem
        int quantidade
        varchar tipo_desconto "percentual valor_ingresso valor_pedido gratuito a_definir"
        numeric valor_desconto "opcional"
    }
    UsoCupom {
        bigint id PK
        bigint cupom_id FK
        bigint pedido_id FK
        bigint item_id FK "opcional"
        bigint usuario_id FK
        varchar situacao "reservado confirmado devolvido"
        numeric valor_desconto
        bigint faixa_id FK "opcional"
        timestamptz devolvido_em "opcional"
    }
    Evento ||--o{ Kit : "evento"
    Kit |o--o{ Kit : "duplicado_de"
    Kit ||--o{ ItemKit : "kit"
    Usuario |o--o{ ItemKit : "desconto_definido_por"
    ItemPedido |o--o{ Cupom : "kit_vendido"
    ItemKit |o--o{ Cupom : "item_kit"
    Usuario |o--o{ Cupom : "titular"
    Cupom |o--o| Cupom : "substituido_por"
    Usuario |o--o{ Cupom : "regerado_por"
    Usuario |o--o{ Cupom : "criado_por"
    Cupom }o--o{ Evento : "eventos"
    Cupom }o--o{ TipoIngresso : "tipos_ingresso"
    Cupom ||--o{ FaixaCupom : "cupom"
    Cupom ||--o{ UsoCupom : "cupom"
    Pedido ||--o{ UsoCupom : "pedido"
    ItemPedido |o--o{ UsoCupom : "item"
    Usuario ||--o{ UsoCupom : "usuario"
    FaixaCupom |o--o{ UsoCupom : "faixa"
```
<!-- der:kits-cupons:fim -->

### 4.4 Pedidos, pagamentos e reembolsos

Um pedido é de ingressos **ou** de kits, porque os checkouts e os meios de pagamento são separados ([HU-007](../historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). O pedido de ingressos não tem evento: cada item aponta para a sua sessão, e o pedido pode juntar sessões de eventos diferentes; o aceite da política fica em `AceitePolitica`, um por evento ([HU-050](../historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), usuário, 09/12/2026). O `Ingresso` (para entrada, com QR assinado) nasce de um `ItemPedido` de ingresso na mesma transação da confirmação, com `situacao = emitindo`: é o registro durável que o worker completa e que a varredura retoma se a tarefa se perder. `AvisoPagamento` guarda cada aviso da Cobranca-API com chave única, para nunca confirmar duas vezes ([HU-121](../historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)).

<!-- der:pedidos:inicio -->
```mermaid
erDiagram
    Carrinho {
        bigint id PK
        bigint usuario_id FK,UK "opcional"
        varchar chave_sessao
    }
    ItemCarrinho {
        bigint id PK
        bigint carrinho_id FK
        bigint sessao_id FK
        bigint tipo_ingresso_id FK
        bigint tipo_entrada_id FK
        varchar codigo_cupom
    }
    Pedido {
        bigint id PK
        bigint numero UK
        varchar tipo "ingressos kits"
        varchar origem "online sem_cobranca"
        bigint comprador_id FK
        varchar situacao "reservado aguardando confirmado expirado cancelado reembolsado …"
        timestamptz reserva_expira_em
        timestamptz pagamento_expira_em "opcional"
        numeric_12_2 subtotal
        numeric_12_2 desconto
        numeric_12_2 taxa_conveniencia
        numeric_12_2 total
        varchar meio_pagamento
        timestamptz regras_kit_aceitas_em "opcional"
        timestamptz confirmado_em "opcional"
        timestamptz cancelado_em "opcional"
        bigint emitido_por_id FK "opcional"
        varchar chave_idempotencia UK "opcional"
    }
    AceitePolitica {
        bigint id PK
        bigint pedido_id FK
        bigint versao_id FK
        timestamptz aceito_em
        inet ip "opcional"
    }
    ItemPedido {
        bigint id PK
        bigint pedido_id FK
        varchar tipo "ingresso kit"
        varchar situacao "ativo cancelado reembolsado"
        bigint sessao_id FK "opcional"
        bigint tipo_ingresso_id FK "opcional"
        bigint tipo_entrada_id FK "opcional"
        bool conta_no_maximo_meias
        varchar participante_nome
        varchar participante_email
        bigint kit_id FK "opcional"
        numeric_12_2 preco_unitario
        numeric_12_2 desconto
        numeric_12_2 taxa_conveniencia
        numeric_12_2 valor_final
    }
    Ingresso {
        bigint id PK
        bigint item_id FK,UK
        bigint sessao_id FK
        varchar codigo_curto UK
        varchar qr_token UK
        varchar participante_nome
        varchar participante_email
        bool eh_meia
        varchar situacao "emitindo disponivel usado cancelado falha"
        timestamptz emitido_em "opcional"
        arquivo pdf
        smallint tentativas_emissao
        text erro_emissao
        timestamptz cancelado_em "opcional"
    }
    Cobranca {
        bigint id PK
        bigint pedido_id FK
        varchar meio "pix cartao boleto"
        numeric_12_2 valor
        smallint parcelas
        numeric_12_2 acrescimo
        numeric_12_2 valor_cobrado
        varchar id_externo UK
        text pix_copia_e_cola
        varchar link_pagamento
        varchar linha_digitavel
        timestamptz expira_em
        varchar situacao "criando criada paga expirada cancelada falhou"
        smallint tentativas
        text erro
        timestamptz pago_em "opcional"
        numeric_12_2 valor_pago "opcional"
    }
    AvisoPagamento {
        bigint id PK
        varchar chave_evento UK
        varchar tipo
        bigint cobranca_id FK "opcional"
        jsonb payload
        bool assinatura_valida
        timestamptz recebido_em
        timestamptz processado_em "opcional"
        varchar resultado "pendente processado duplicado divergente apos_expirar assinatura_invalida"
        text detalhe
    }
    Reembolso {
        bigint id PK
        bigint pedido_id FK
        varchar origem "comprador adiamento cancelamento manual pago_apos_expirar"
        varchar situacao "solicitado aprovado processando fazer_no_banco concluido recusado …"
        bool total
        numeric_12_2 valor
        bool dentro_do_arrependimento
        bool inclui_taxa_conveniencia
        bigint solicitado_por_id FK "opcional"
        bigint decidido_por_id FK "opcional"
        timestamptz decidido_em "opcional"
        text motivo_recusa
        varchar id_externo
        arquivo comprovante
        timestamptz concluido_em "opcional"
        text erro
    }
    ItemReembolso {
        bigint id PK
        bigint reembolso_id FK
        bigint item_id FK
        numeric_12_2 valor
        bool uso_cupom_devolvido
    }
    Usuario |o--o{ Carrinho : "usuario"
    Carrinho ||--o{ ItemCarrinho : "carrinho"
    Sessao ||--o{ ItemCarrinho : "sessao"
    TipoIngresso ||--o{ ItemCarrinho : "tipo_ingresso"
    TipoEntrada ||--o{ ItemCarrinho : "tipo_entrada"
    Usuario ||--o{ Pedido : "comprador"
    Usuario |o--o{ Pedido : "emitido_por"
    Pedido ||--o{ AceitePolitica : "pedido"
    VersaoTextoLegal ||--o{ AceitePolitica : "versao"
    Pedido ||--o{ ItemPedido : "pedido"
    Sessao |o--o{ ItemPedido : "sessao"
    TipoIngresso |o--o{ ItemPedido : "tipo_ingresso"
    TipoEntrada |o--o{ ItemPedido : "tipo_entrada"
    Kit |o--o{ ItemPedido : "kit"
    ItemPedido ||--o| Ingresso : "item"
    Sessao ||--o{ Ingresso : "sessao"
    Pedido ||--o{ Cobranca : "pedido"
    Cobranca |o--o{ AvisoPagamento : "cobranca"
    Pedido ||--o{ Reembolso : "pedido"
    Usuario |o--o{ Reembolso : "solicitado_por"
    Usuario |o--o{ Reembolso : "decidido_por"
    Reembolso ||--o{ ItemReembolso : "reembolso"
    ItemPedido ||--o{ ItemReembolso : "item"
```
<!-- der:pedidos:fim -->

### 4.5 Portaria

`Entrada` tem um para um com o ingresso: duas leituras ao mesmo tempo registram só a primeira, garantido pelo banco ([HU-070](../historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md)). Recusas e falhas vão para `Ocorrencia` e não somam na presença. O modo de teste não grava nada ([HU-176](../historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md)).

<!-- der:portaria:inicio -->
```mermaid
erDiagram
    AcessoPortaria {
        bigint id PK
        bigint evento_id FK
        bigint usuario_id FK
        varchar portao
        timestamptz valido_ate
        timestamptz revogado_em "opcional"
        bigint revogado_por_id FK "opcional"
    }
    Leitor {
        bigint id PK
        bigint evento_id FK
        varchar nome
        varchar identificador_aparelho
    }
    Entrada {
        bigint id PK
        bigint ingresso_id FK,UK
        bigint sessao_id FK
        bigint leitor_id FK
        bigint operador_id FK
        varchar origem "qr busca"
        bool documento_conferido
        timestamptz registrada_em
        varchar chave_leitura UK
    }
    Ocorrencia {
        bigint id PK
        bigint sessao_id FK
        bigint ingresso_id FK "opcional"
        varchar codigo_lido
        varchar motivo "outra_sessao outro_evento ja_utilizado cancelado invalido meia_recusada …"
        varchar detalhe
        bigint leitor_id FK "opcional"
        bigint operador_id FK
        varchar origem "qr busca"
        timestamptz ocorrida_em
    }
    Evento ||--o{ AcessoPortaria : "evento"
    Usuario ||--o{ AcessoPortaria : "usuario"
    Usuario |o--o{ AcessoPortaria : "revogado_por"
    Evento ||--o{ Leitor : "evento"
    Ingresso ||--o| Entrada : "ingresso"
    Sessao ||--o{ Entrada : "sessao"
    Leitor ||--o{ Entrada : "leitor"
    Usuario ||--o{ Entrada : "operador"
    Sessao ||--o{ Ocorrencia : "sessao"
    Ingresso |o--o{ Ocorrencia : "ingresso"
    Leitor |o--o{ Ocorrencia : "leitor"
    Usuario ||--o{ Ocorrencia : "operador"
```
<!-- der:portaria:fim -->

### 4.6 Comunicação, auditoria e LGPD

`RegistroAuditoria` só recebe inserções: o usuário da aplicação no PostgreSQL não tem `UPDATE` nem `DELETE` nessa tabela ([HU-113](../historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)). `EnvioEmail` é o log por destinatário, com chave de idempotência para não repetir lembretes.

<!-- der:comunicacao-lgpd:inicio -->
```mermaid
erDiagram
    ModeloEmail {
        bigint id PK
        varchar codigo "confirmacao_pedido aguardando_pagamento pix_expirado boleto_emitido lembrete_evento evento_adiado …"
        varchar nome
        varchar assunto
        text corpo
        text corpo_padrao
        bool sistema
        bool ativo
    }
    ComunicacaoAgendada {
        bigint id PK
        bigint evento_id FK
        bigint modelo_id FK
        varchar gatilho "apos_compra dias_antes horas_antes apos_evento"
        smallint deslocamento
        bool ativa
    }
    EnvioEmail {
        bigint id PK
        bigint modelo_id FK
        varchar destinatario_email
        bigint usuario_id FK "opcional"
        bigint evento_id FK "opcional"
        bigint pedido_id FK "opcional"
        bigint ingresso_id FK "opcional"
        varchar assunto
        varchar situacao "pendente enviado falhou"
        smallint tentativas
        text erro
        timestamptz enviado_em "opcional"
        varchar chave_idempotencia UK
    }
    RegistroAuditoria {
        bigint id PK
        timestamptz em
        bigint usuario_id FK "opcional"
        varchar acao
        varchar objeto_tipo
        varchar objeto_id
        bigint evento_id FK "opcional"
        jsonb antes "opcional"
        jsonb depois "opcional"
        text motivo
        inet ip "opcional"
    }
    Consentimento {
        bigint id PK
        bigint usuario_id FK
        varchar tipo "termos privacidade marketing_email"
        bigint versao_id FK "opcional"
        bool concedido
        timestamptz em
        inet ip "opcional"
    }
    SolicitacaoPrivacidade {
        bigint id PK
        varchar protocolo UK
        varchar tipo "exportacao exclusao correcao acesso"
        bigint titular_id FK "opcional"
        varchar solicitante_nome
        varchar solicitante_email
        bigint responsavel_id FK "opcional"
        varchar situacao "aberta identidade_ok aguardando_evento concluida recusada"
        timestamptz identidade_confirmada_em "opcional"
        timestamptz executar_apos "opcional"
        arquivo arquivo_exportacao
        timestamptz link_expira_em "opcional"
        text resultado
        text retencao
        timestamptz encerrada_em "opcional"
    }
    HistoricoSolicitacao {
        bigint id PK
        bigint solicitacao_id FK
        varchar acao
        bigint usuario_id FK "opcional"
        timestamptz em
        text detalhe
    }
    Evento ||--o{ ComunicacaoAgendada : "evento"
    ModeloEmail ||--o{ ComunicacaoAgendada : "modelo"
    ModeloEmail ||--o{ EnvioEmail : "modelo"
    Usuario |o--o{ EnvioEmail : "usuario"
    Evento |o--o{ EnvioEmail : "evento"
    Pedido |o--o{ EnvioEmail : "pedido"
    Ingresso |o--o{ EnvioEmail : "ingresso"
    Usuario |o--o{ RegistroAuditoria : "usuario"
    Evento |o--o{ RegistroAuditoria : "evento"
    Usuario ||--o{ Consentimento : "usuario"
    VersaoTextoLegal |o--o{ Consentimento : "versao"
    Usuario |o--o{ SolicitacaoPrivacidade : "titular"
    Usuario |o--o{ SolicitacaoPrivacidade : "responsavel"
    SolicitacaoPrivacidade ||--o{ HistoricoSolicitacao : "solicitacao"
    Usuario |o--o{ HistoricoSolicitacao : "usuario"
```
<!-- der:comunicacao-lgpd:fim -->

## 5. Regras

### 5.1 Garantidas pelo banco

Testadas em [`app/tests/test_regras.py`](../../../app/tests/test_regras.py) e [`app/tests/test_pagamento.py`](../../../app/tests/test_pagamento.py) (54 testes, PostgreSQL 16; os de pagamento usam duas conexões em paralelo). [`app/pagamentos/servicos.py`](../../../app/pagamentos/servicos.py) mostra, como referência, a ordem das gravações e as transações de gerar o Pix, processar o aviso e expirar o pedido; [`app/pedidos/servicos.py`](../../../app/pedidos/servicos.py), a reserva do pedido com várias sessões e cupons; [`app/cupons/servicos.py`](../../../app/cupons/servicos.py), a aplicação do cupom com faixas e as regras do cupom.

| Regra | Como | HU |
|---|---|---|
| Nunca vender acima da capacidade da sessão | Baixa condicional atômica em `Sessao.ocupados` e `EstoqueSessao.ocupados`: `UPDATE … SET ocupados = ocupados + n WHERE ocupados + n <= (capacidade do evento no local da sessão)` em `Sessao.objects.reservar_lugares` (0 linhas = sem lugar). A capacidade vem de `Sessao.evento_local` (FK obrigatória para `EventoLocal`) | [HU-050](../historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) |
| Kit não vende acima do estoque | `CHECK (ocupados <= quantidade_disponivel)` | [HU-160](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) |
| Último uso do cupom disputado: só o primeiro leva | `Cupom.objects.reservar_uso`: `UPDATE … SET usos_feitos = usos_feitos + 1 WHERE situacao = 'ativo' AND (limite_usos IS NULL OR usos_feitos < limite_usos)`; 0 linhas = cupom inválido ou esgotado. `CHECK (usos_feitos <= limite_usos)` como rede de segurança; cupom sem limite passa | [HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) |
| Código de cupom único, sem diferenciar maiúsculas | `codigo_normalizado` único | [HU-130](../historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md) |
| Cupom de kit só na Inteira, com kit, item e titular | `CHECK` por origem | [HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) |
| Desconto "a definir" só em cupom de kit | `CHECK` | [HU-162](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md) |
| Cortesia: 100%, uso único e nominal | `CHECK` | [HU-035](../historias/EP04-ingressos/HU-035-cortesias.md) |
| No máximo um cupom por ingresso; cupons diferentes em ingressos diferentes do pedido | Único parcial em `UsoCupom.item` (exceto devolvidos) | [HU-052](../historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md), [HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) |
| Uma política aceita por evento do pedido | Único (`pedido`, `versao`) em `AceitePolitica` | [HU-019](../historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md) |
| Faixa coerente: quantidade positiva, desconto por ingresso | `CHECK` em `FaixaCupom`; único (`cupom`, `ordem`) | [HU-132](../historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md) |
| Total do pedido = subtotal − desconto + taxa; nunca negativo | `CHECK` no pedido e no item | [HU-131](../historias/EP10-marketing-e-comunicacao/HU-131-tipos-de-desconto.md), [HU-165](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) |
| Kit sem taxa de conveniência | `CHECK (tipo = 'ingressos' OR taxa_conveniencia = 0)` | [HU-160](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) |
| Uma entrada por ingresso | `Entrada.ingresso` único | [HU-070](../historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md) |
| Confirmar e expirar ao mesmo tempo: só um vence | `Pedido.objects.confirmar_pagamento` / `expirar`: UPDATE condicional na linha do pedido (`WHERE situacao = …`); a segunda espera o bloqueio e reavalia. A expiração só devolve lugares e cupons se venceu | [HU-121](../historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md) |
| Mesmo aviso de pagamento processado uma vez | `AvisoPagamento.chave_evento` único, gravado na mesma transação da transição do pedido: falha desfaz tudo e o reenvio reprocessa; repetido devolve o resultado gravado | [HU-121](../historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md) |
| Uma cobrança em aberto por pedido, inclusive durante a criação | Único parcial em `Cobranca.pedido` com `situacao IN (criando, criada)`: timeout não abre uma segunda cobrança; a nova tentativa usa o mesmo txid | [HU-053](../historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md) |
| Repetir a confirmação gratuita devolve o mesmo pedido | `Pedido.chave_idempotencia` único | [HU-120](../historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md) |
| Uma versão vigente por texto legal (e por evento) | Único parcial em `VersaoTextoLegal` | [HU-172](../historias/EP15-cadastros-da-administracao/HU-172-politicas-e-textos-legais.md) |
| Arrependimento nunca menor que 7 dias | `CHECK (prazo_arrependimento_dias >= 7)` | [HU-112](../historias/EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md) |
| Cartão só no C6; "sem juros até" ≤ parcelas; um meio ativo em cada venda | `CHECK` na conta de recebimento | [HU-007](../historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) |
| Nomes únicos: local, tipo de entrada, categoria, kit no evento | Único em `nome_normalizado` | [HU-177](../historias/EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md) |
| CPF (11) plano, só dígitos, e único; CNPJ (14) plano e em maiúsculas, numérico ou alfanumérico (12 letras A–Z ou números + 2 dígitos verificadores, IN RFB 2.229/2024; usuário, 11/12/2026) | `CHECK` com expressão regular e único em `Usuario.cpf` | [HU-001](../historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md) |
| Uma capacidade por evento e local, sempre positiva | Único (`evento`, `local`) e `CHECK (capacidade > 0)` em `EventoLocal` | [HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) |
| Toda sessão tem evento, local e capacidade do evento no local | `Sessao.evento_local` obrigatório (FK para `EventoLocal`) | [HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) |
| Sessões sem data e horário repetidos no evento e local | Único (`evento_local`, `inicio`); entre locais diferentes do mesmo evento, a regra é da aplicação | [HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) |

### 5.2 Na aplicação (serviços)

| Regra | Onde | HU |
|---|---|---|
| Capacidade do evento no local não passa da capacidade máxima do local | Serviço do evento e checklist de publicação (regra entre tabelas) | [HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-020](../historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md) |
| Reduzir a capacidade do evento no local, ou trocar o local da sessão, abaixo do vendido é permitido, com aviso importante | Serviço do evento e da sessão; por isso não há `CHECK` contra a capacidade | [HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) |
| Limite do tipo de ingresso por sessão e máximo de Meias, sem contar a meia de idoso | `EstoqueSessao.objects.reservar`: `UPDATE` condicional em `ocupados` e `meias_ocupadas`, com os limites do tipo passados como valor, na mesma transação da reserva (`reservar_pedido`, depois dos lugares da sessão); falha desfaz tudo (`IngressoEsgotado` ou `MeiasEsgotadas`). A expiração devolve com `liberar`. `ItemPedido.conta_no_maximo_meias` guarda a regra da compra | [HU-032](../historias/EP04-ingressos/HU-032-meia-entrada.md) |
| Kit com vendas: só o nome muda | Serviço de edição do kit | [HU-160](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) |
| Venda de ingressos não abre com kit de desconto a definir | Serviço de abertura (`JanelaVenda.bloqueio_motivo` mostra o motivo) | [HU-162](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md) |
| Prazo da reserva (padrão 5 min) e prazo para pagar depois de gerar o Pix ou o link (padrão 15 min), configuráveis em `RegrasVenda`; ao vencer, devolve lugares e usos | Gravados no pedido (`reserva_expira_em`, `pagamento_expira_em`). Worker: `reservado` com `reserva_expira_em < agora` e `aguardando` com `pagamento_expira_em < agora` (índices com `situacao`) |
| Emissão durável: confirmar o pedido nunca perde a emissão | Na mesma transação da confirmação, `Ingresso(situacao = emitindo)` por item; `transaction.on_commit` enfileira; varredura periódica de `emitindo`/`falha` (índice `ingresso_emissao_pendente`) | [HU-121](../historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md), [HU-122](../historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md) |
| Cupom recusado não leva à confirmação gratuita | O total é recalculado no servidor com os `UsoCupom` reservados antes de confirmar; só confirma sem cobrança se der R$ 0,00 | [HU-120](../historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md), [HU-165](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) | [HU-050](../historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) |
| Uso do cupom volta no reembolso só com a venda de ingressos aberta | Serviço de reembolso (`ItemReembolso.uso_cupom_devolvido`) | [HU-082](../historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) |
| Kit só é reembolsado sem nenhum uso | Serviço de reembolso | [HU-082](../historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) |
| Faixa do uso: duas compras não pegam a mesma vaga | `cupons.servicos.aplicar_cupom`: `SELECT … FOR UPDATE` na linha do cupom, conta os usos não devolvidos de cada faixa e escolhe a primeira com vaga; sem vaga, vale o desconto do cupom | [HU-132](../historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md) |
| Regras do cupom no ingresso: evento, validade, só Inteira/só Meia, tipos de ingresso e usos por CPF | `cupons.servicos.validar_para` (no carrinho, só leitura) e de novo em `aplicar_cupom`, com a linha do cupom bloqueada | [HU-132](../historias/EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md) |
| Reserva de várias sessões e cupons sem deadlock | `pedidos.servicos.reservar_pedido` bloqueia as sessões e os cupons em ordem de id, na mesma transação; se uma sessão esgota ou um cupom é recusado, desfaz tudo | [HU-050](../historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) |
| Valores por evento num pedido com vários eventos | Painel financeiro, relatórios e cancelamento do evento somam `ItemPedido` pelo evento da sessão (preço, desconto e taxa são por item); o reembolso do evento cancelado devolve só os itens dele (`ItemReembolso`), e o pedido fica parcialmente reembolsado | [HU-018](../historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md), [HU-080](../historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md) |
| Cupom "Esgotado" | Calculado (`usos_feitos = limite_usos`), porque usos podem voltar | [HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) |
| Até 10 imagens por evento | Validação do formulário | [HU-145](../historias/EP02-gestao-de-eventos/HU-145-imagens-do-evento-e-capa.md) |
| Último Administrador ativo não é suspenso nem rebaixado | Serviço da equipe | [HU-004](../historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md) |

## 6. Ciclos de vida

```mermaid
stateDiagram-v2
    direction LR
    state "Pedido" as P {
        [*] --> reservado: continuar (padrão 5 min)
        reservado --> aguardando: gerar Pix ou link (padrão 15 min)
        reservado --> confirmado: total recalculado R$ 0,00
        reservado --> expirado: prazo da reserva
        aguardando --> confirmado: aviso de pagamento
        aguardando --> expirado: prazo para pagar
        expirado --> pago_apos_expirar: aviso chega depois
        confirmado --> parcial: reembolso de parte
        confirmado --> reembolsado: reembolso total
        parcial --> reembolsado
        confirmado --> cancelado: evento cancelado
    }
```

| Entidade | Situações | HU |
|---|---|---|
| Evento | Rascunho → Publicado → Vendas encerradas → Realizado; Cancelado. Publicado pode estar sem sessão (data e local a definir, `data_local_definidos_em` vazio) | [HU-011](../historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md) |
| Janela de venda | Fechada · Agendada · Aberta (calculada de `modo`, datas e `estado_manual`) | [HU-181](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md) |
| Cupom | Ativo (Disponível/Enviado) · Desconto a definir · Pausado · Cancelado · Expirado · Finalizado; Esgotado calculado | [HU-035](../historias/EP04-ingressos/HU-035-cortesias.md), [HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) |
| Uso de cupom | Reservado → Confirmado; Devolvido | [HU-183](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md) |
| Ingresso | Emitindo → Disponível → Usado; Cancelado; Falha na emissão (reprocessa) | [HU-060](../historias/EP07-area-do-participante/HU-060-meus-ingressos.md), [HU-122](../historias/EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md) |
| Cobrança | Aguardando → Paga; Expirada · Cancelada · Falhou | [HU-053](../historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md) |
| Reembolso | Solicitado → Aprovado → Em processamento → Concluído; Fazer no banco (cartão); Recusado; Falhou | [HU-082](../historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) |
| Conta de recebimento | Não configurada → Configurada, não testada → Conectada; Com erro | [HU-007](../historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) |
| Membro da equipe / convite | Convidado → Ativo ⇄ Suspenso; convite Cancelado ou Expirado | [HU-004](../historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md) |
| Solicitação de privacidade | Aberta → Identidade confirmada → (Aguardando o evento) → Concluída; Recusada | [HU-180](../historias/EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) |

## 7. HUs do MVP × tabelas

| HU | Tabelas |
|---|---|
| [HU-001](../historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), 002 | Usuario, Consentimento, Carrinho |
| [HU-003](../historias/EP01-contas-e-permissoes/HU-003-dados-da-produtora.md), 055 | Produtora; Evento (taxa própria); Pedido e ItemPedido (`taxa_conveniencia`) |
| [HU-004](../historias/EP01-contas-e-permissoes/HU-004-equipe-convite-e-usuarios.md), 005 | MembroEquipe, ConviteEquipe |
| [HU-007](../historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) | ContaRecebimento |
| [HU-010](../historias/EP02-gestao-de-eventos/HU-010-criar-evento.md), 140, 141, 142, 143 | Evento (`etapa_assistente`), Sessao, ImagemEvento, Local |
| [HU-011](../historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md) | Evento (`status`), HistoricoStatusEvento |
| [HU-012](../historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), 147, 181 | Evento (`visibilidade`, `publicar_em`), JanelaVenda |
| [HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md) | Sessao (`evento_local`), EventoLocal (`capacidade`), Local (`capacidade_maxima`), Evento (`data_local_definidos_em`), ModeloEmail (`data_local_definidos`) |
| [HU-017](../historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md) | Adiamento, AdiamentoSessao, EnvioEmail |
| [HU-018](../historias/EP02-gestao-de-eventos/HU-018-cancelar-evento.md) | Evento (`cancelado_em`), Reembolso, Cobranca, EnvioEmail |
| [HU-019](../historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md), 172 | VersaoTextoLegal; AceitePolitica |
| [HU-020](../historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md), 177 | Local (e `ativo`/`nome_normalizado` em todos os cadastros) |
| [HU-030](../historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), 144 | TipoIngresso, EstoqueSessao |
| [HU-032](../historias/EP04-ingressos/HU-032-meia-entrada.md), 171 | TipoEntrada, TipoIngressoEntrada, TipoIngresso (`tem_meia`, `max_meias_por_sessao`) |
| [HU-035](../historias/EP04-ingressos/HU-035-cortesias.md) | Cupom (origem cortesia); Pedido (origem sem cobrança) para o kit |
| [HU-040](../historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md), 042 | Consultas: Evento, Sessao, ImagemEvento, JanelaVenda, Kit, VersaoTextoLegal |
| [HU-050](../historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md), 112 | RegrasVenda; Pedido (`reserva_expira_em`, `pagamento_expira_em`); Sessao e EstoqueSessao |
| [HU-051](../historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md) | ItemPedido (`participante_nome`, `participante_email`) |
| [HU-052](../historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md), 130 a 132, 134, 135 | Cupom, UsoCupom |
| [HU-053](../historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), 054 | Cobranca |
| [HU-056](../historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md), 060, 122 | Ingresso, EnvioEmail |
| [HU-063](../historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md), 082 | Reembolso, ItemReembolso, UsoCupom (devolução) |
| [HU-066](../historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md), 114, 180 | SolicitacaoPrivacidade, HistoricoSolicitacao, Consentimento, Usuario |
| [HU-070](../historias/EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md), 071, 074 | Entrada, Ocorrencia, Leitor |
| [HU-075](../historias/EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md) | Consulta: Ingresso × Entrada por sessão |
| [HU-080](../historias/EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md), 081, 182 | Consultas: Pedido, ItemPedido, Cobranca, Reembolso |
| [HU-091](../historias/EP10-marketing-e-comunicacao/HU-091-comunicacoes-automaticas-agendadas.md), 173 | ModeloEmail, ComunicacaoAgendada, EnvioEmail |
| [HU-100](../historias/EP11-relatorios-e-paineis/HU-100-painel-do-evento.md), 101, 167 | Consultas sobre pedidos, ingressos, cupons e entradas |
| [HU-113](../historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md), 175 | RegistroAuditoria (e as tabelas do cliente: Usuario, Pedido, Ingresso, Cupom) |
| [HU-120](../historias/EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md) | Pedido (`chave_idempotencia`) |
| [HU-121](../historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md) | AvisoPagamento, Pedido (`pago_apos_expirar`), Reembolso |
| [HU-160](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md), 161, 162, 168 | Kit, ItemKit |
| [HU-163](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md), 164, 165, 183 | Pedido e ItemPedido (tipo kit), Cupom (origem kit), UsoCupom |
| [HU-176](../historias/EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md) | AcessoPortaria, Leitor, Ocorrencia |

## 8. Fora do MVP: o que muda no modelo

| Release | HU | Mudança prevista |
|---|---|---|
| 2 | [HU-016](../historias/EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md) Perguntas de inscrição | Novas tabelas Pergunta (do evento) e Resposta (por item ou por pedido) |
| 2 | [HU-057](../historias/EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md) Boleto | Já previsto: `Cobranca.linha_digitavel`, meios `*_boleto` na conta |
| 2 | [HU-061](../historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md) Corrigir nome e e-mail | Contador de correções no ItemPedido e histórico na auditoria; o QR não muda |
| 2 | [HU-072](../historias/EP08-check-in-e-credenciamento/HU-072-consulta-offline-na-portaria.md), 075 completo | Portão em Entrada e Leitor (já há `AcessoPortaria.portao`) |
| 2 | [HU-077](../historias/EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md) Desfazer check-in | `Entrada` passa a aceitar desfeita (`desfeita_em`, `desfeita_por`); o único vira parcial |
| 2 | [HU-179](../historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md) Categorias | Tela sobre CategoriaEvento, que já existe |
| 2 | [HU-093](../historias/EP10-marketing-e-comunicacao/HU-093-promoters-links-e-cupons.md), 094 | Promoter e origem da venda (UTM) no Pedido |
| 3 | [HU-062](../historias/EP07-area-do-participante/HU-062-transferir-ingresso.md) Transferir ingresso | Tabela Transferencia; novo QR (novo Ingresso e o antigo Cancelado) |
| 3 | [HU-038](../historias/EP04-ingressos/HU-038-lista-de-espera.md), 039 | Lista de espera; pacote multi-sessão |
| 3 | Mapa, setores e lugares (branch `release-3-mapa-setores`) | Setor e Lugar no Local; lugar no ItemPedido; estoque por setor |
| Futuro | [HU-066](../historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md) Excluir conta e anonimizar | `Usuario.anonimizado_em` e rotina que troca nome, e-mail, celular e CPF, mantendo pedidos e pagamentos |

## 9. Decisões de modelagem

**Decidido (usuário, 09/12/2026)**

1. **Uso de cupom promocional = 1 ingresso com desconto**, como no cupom de kit ([HU-164](../historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)). O desconto "valor fixo por pedido" conta 1 uso por pedido.
2. **Pedido de ingressos e pedido de kits separados**: o comprador não paga kit e ingresso no mesmo pagamento, como nas telas do protótipo. O pedido de ingressos pode ter sessões de eventos diferentes, e cada ingresso pode ter um cupom diferente (usuário, 09/12/2026).
3. **Categoria "Base" pré-cadastrada no MVP.** Publicar exige categoria ([HU-012](../historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md)); a instalação já cria a categoria **Base**, que o assistente traz escolhida. Outras categorias entram com a tela da Release 2 ([HU-179](../historias/EP15-cadastros-da-administracao/HU-179-manter-categorias-de-evento.md)).
4. **Uma só tabela de cupons** para promocional, cortesia e kit, com `origem`: a tela de compra e a busca por código tratam todos da mesma forma.

5. **CPF, CNPJ e celular planos** (usuário, 09/12/2026), com o CPF completo na listagem do Financeiro (Lei Rouanet). A proteção vem do acesso por perfil ([HU-005](../historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)) e da auditoria das exportações ([HU-113](../historias/EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
6. **Sem anonimização** (usuário, 09/12/2026): "Excluir minha conta" e a anonimização ficam para o futuro; o pedido de exclusão é registrado em `SolicitacaoPrivacidade` e tratado fora do sistema.
7. **O estado do pedido decide o pagamento no limite do prazo** (usuário, 09/12/2026): aviso que chega com o pedido ainda "aguardando" confirma, mesmo segundos depois do prazo; depois de gravada a expiração, o pagamento vai para "pago após expirar" e é resolvido pelo Financeiro ([HU-121](../historias/EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)).

8. **Evento só idealizado na venda dos kits** (usuário, 10/12/2026): o evento pode ser publicado e vender kits sem sessão, local nem capacidade; por isso `Sessao` e `EventoLocal` continuam opcionais para o `Evento`, e a regra "sessão para abrir a venda de ingressos" fica no serviço de publicação. `Evento.data_local_definidos_em` guarda quando a 1ª sessão foi cadastrada com o evento já publicado, para enviar uma só vez o e-mail "Data e local definidos" aos titulares de kit ([HU-015](../historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). Não é adiamento: `Adiamento` só registra mudança de data já divulgada.

**Para validar**

9. **Prazo de guarda** de pedidos e pagamentos: a validar com o jurídico ([requisitos não funcionais](../requisitos-nao-funcionais.md)).

## 10. Como atualizar

O modelo vive em [`app/`](../../../app/). Mudou um `models.py`: gere a migração e rode os testes (com Docker, `make migrations` e `make test` na raiz; sem Docker, na pasta `app/`, com Python 3.13 e um PostgreSQL 16 local):

```bash
pip install -r requirements/dev.txt
```

```bash
python manage.py makemigrations && python manage.py migrate && python manage.py test
```

Depois, na raiz do repositório, gere o DER e o esquema:

```bash
python docs/planejamento/modelo-de-dados/gerar_der.py
```

```bash
pg_dump -s -O -x --no-comments gestao_shows > docs/planejamento/modelo-de-dados/schema.sql
```

As migrações ficam no Git, em `app/<módulo>/migrations/`.

Imagens do DER para o canvas do protótipo (o canvas não desenha Mermaid): gere os PNGs em [`der/`](der/) com Node, Playwright e o pacote `mermaid`, depois atualize os quadros ([UML, passo 5](../uml/README.md#6-como-atualizar)):

```bash
node gerar_der_png.js
```
