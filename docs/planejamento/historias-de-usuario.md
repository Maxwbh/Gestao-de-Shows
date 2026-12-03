# Histórias de Usuário — Gestão de Shows

Formato: **Como** [persona], **quero** [ação], **para** [benefício].
Prioridade (MoSCoW): **M** = Must, **S** = Should, **C** = Could, **W** = Won't (agora).
Origem: **SY** = inspirado no Sympla, **OD** = inspirado no Odoo Eventos, **NV** = necessidade própria/legal.

## Índice de Épicos

| Épico | Nome | HUs |
|---|---|---|
| EP01 | Contas e Permissões | HU-001 a HU-007 |
| EP02 | Gestão de Eventos | HU-010 a HU-019, HU-140 a HU-147 (facilidade de criação) |
| EP03 | Local, Setores e Mapa de Assentos | HU-020 a HU-029 |
| EP04 | Ingressos, Lotes e Combos | HU-030 a HU-039 |
| EP05 | Vitrine e Descoberta | HU-040 a HU-045 |
| EP06 | Carrinho, Checkout e Pagamento | HU-050 a HU-059 |
| EP07 | Área do Participante | HU-060 a HU-066 |
| EP08 | Check-in e Credenciamento | HU-070 a HU-077 |
| EP09 | Financeiro e Recebimentos | HU-080 a HU-086 |
| EP10 | Marketing e Comunicação | HU-090 a HU-096, HU-130 a HU-137 (cupons) |
| EP11 | Relatórios e Painéis | HU-100 a HU-104 |
| EP12 | Administração do sistema e LGPD | HU-110 a HU-116 |
| EP13 | Confirmação, emissão e entrega | HU-120 a HU-122 |
| EP14 | Kits de ingressos e cupons de kit | HU-160 a HU-168, HU-181, HU-182 |
| EP15 | Cadastros da administração | HU-170 a HU-180 |

## Prioridade 1 — Jornada do administrador

O desenvolvimento começa pelo **administrador do evento**, nesta ordem. A visão do comprador vem depois e consome o que o administrador configurou.

| Passo | O que o administrador faz | HUs |
|---|---|---|
| 0. Configurar a produtora (uma vez) | Dados da produtora e taxa de conveniência, conta de recebimento testada com meios de pagamento e parcelas, regras de venda, equipe e perfis, cadastros base (locais com o mapa do espaço, tipos de entrada, políticas, modelos de e-mail) | HU-003, HU-004, HU-005, HU-007, HU-020, HU-112, HU-170 a HU-173, HU-177 |
| 1. Criar o evento | Assistente em 4 etapas, rascunho automático, pré-visualização, checklist e publicação | HU-010, HU-011, HU-012, HU-016, HU-140 a HU-144 |
| 2. Criar os cupons | Cupom rápido, tipos de desconto, regras de uso, link com cupom e gestão | HU-090, HU-130 a HU-132, HU-134, HU-135 |
| 3. Definir os espaços | Mapa do local com setores (área livre ou assentos numerados), categorias de ingresso e cota PCD do evento | HU-020, HU-021, HU-022, HU-025, HU-026, HU-029 |
| 4. Venda de kits | Kits com vários ingressos e descontos, gerando cupons individuais usados depois na compra do ingresso | HU-160 a HU-168 |

Observações da ordem:
- O passo 0 é feito uma vez na instalação. Sem a conta de recebimento testada (HU-007), o evento pode ser criado, mas não publicado com ingressos pagos (HU-012, HU-143).
- No passo 2 os cupons podem ser criados antes dos espaços; a restrição de cupom por setor/categoria (HU-132) fica disponível assim que o passo 3 existir.
- Os kits (passo 4) dependem dos passos 2 e 3: geram cupons e podem limitar cada cupom a um setor (ex.: VIP, Setor Norte).

### Mapa da administração (menu × telas × HUs)

Todas as telas do administrador usam o mesmo menu: **Eventos · Cupons · Kits · Cadastros · Financeiro · Relatórios · Configurações**. A tela de cada item está no [protótipo](../../prototipo/README.md). Cada HU com tela mostra a imagem dela antes dos critérios de aceite ([todas as imagens](../assets/telas/)).

| Menu | Tela | HUs | Protótipo |
|---|---|---|---|
| Eventos | Meus eventos (estágios) | HU-011 | T01 |
| | Assistente de criação, prévia, checklist, publicação | HU-010, 012, 140 a 144 | T02–T05, T07 |
| | Mapa do evento (cópia do mapa do espaço) e assentos | HU-021, 022, 025, 026, 029 | T03b, T03c |
| | Painel do evento: visão geral | HU-100, 167, 166 | E01 |
| | Participantes | HU-101 | E02 |
| | Cortesias | HU-035 | E03 |
| | Perguntas de inscrição | HU-016 | E04 |
| | Adiar ou cancelar evento | HU-017, 018 | E05 |
| | Equipe da portaria do evento | HU-176 | E06 |
| Cupons | Lista, criação e gestão | HU-090, 130 a 132, 134, 135 | C01–C04 |
| Kits | Kits do evento selecionado | HU-160 a 162, 166, 167 | K01–K03 |
| Cadastros | Locais e mapa do espaço (setores e categorias desenhados no mapa) | HU-020, 170, 025, 026 | A01, T03b |
| | Tipos de entrada e meia-entrada | HU-171, 032 | A02 |
| | Parceiros e patrocinadores | HU-174 | A03 |
| | Clientes e pedidos | HU-175 | A04 |
| Financeiro | Recebimentos e resultado por evento | HU-080, 081 | F01 |
| | Reembolsos | HU-082 | F02 |
| | Conciliação | HU-083 | F03 |
| Relatórios | Catálogo de relatórios e exportações | HU-101, 102, 103 | R01 |
| Configurações | Produtora e taxa de conveniência | HU-003, 055 | S01 |
| | Conta de recebimento: meios de pagamento, parcelas | HU-007, 053, 054, 057 | S02 |
| | Regras de venda (reserva, limites) | HU-112, 050 | S03 |
| | Políticas e textos legais | HU-172 | S04 |
| | Modelos de e-mail | HU-173 | S05 |
| | Equipe e perfis | HU-004, 005 | S06, S07 |
| | Auditoria e LGPD | HU-113, 114 | S08 |
| Portaria (celular) | Leitura de QR, alertas, busca manual | HU-070, 074, 071 | P01–P03 |

Regras que valem para todos os cadastros estão na HU-177. Setores e categorias não têm cadastro próprio: são desenhados no mapa do espaço (HU-170).

---

## EP01 — Contas e Permissões

> O sistema atende **uma única produtora** (decisão de 02/12/2026).

### HU-001 — Cadastro de comprador · M · SY
**Como** comprador, **quero** criar uma conta com e-mail/senha ou login social (Google), **para** comprar ingressos e acessá-los depois.

**Critérios de aceite**
- Campos obrigatórios: nome, e-mail, CPF, celular, senha (mín. 8 caracteres).
- CPF validado (dígito verificador) e único na plataforma.
- E-mail de confirmação enviado; conta só compra após confirmar e-mail ou concluir login social.
- Aceite de Termos de Uso e Política de Privacidade registrado com data/hora.

### HU-002 — Login e recuperação de senha · M · SY
**Como** usuário, **quero** entrar com e-mail/senha e recuperar a senha por e-mail, **para** acessar minha conta com segurança.

**Critérios de aceite**
- Bloqueio temporário após 5 tentativas inválidas.
- Link de redefinição expira em 1 hora e é de uso único.

### HU-003 — Dados da produtora · M · NV
**Como** administrador do sistema, **quero** cadastrar os dados da produtora, **para** que apareçam no site, nos ingressos, nos e-mails e nos documentos.

<!-- telas -->
**Tela no protótipo:** S01 Produtora e taxa de conveniência

<a href="../assets/telas/S01.png"><img src="../assets/telas/S01.png" alt="S01 · Produtora e taxa de conveniência" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S01 Produtora

<a href="../assets/telas/adm/S01.png"><img src="../assets/telas/adm/S01.png" alt="S01 · Produtora (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- A instalação tem **uma única produtora**; não há cadastro de outras organizações.
- Campos: razão social*, nome fantasia*, CNPJ* (validado), inscrição municipal, e-mail de contato*, telefone/WhatsApp, endereço com CEP, site e redes sociais, logo (PNG/SVG até 1 MB) e cor de destaque.
- O nome fantasia e o logo aparecem no cabeçalho do site, no ingresso em PDF e no rodapé dos e-mails.
- E-mail de contato recebe cópia de avisos críticos (falha de pagamento, falha de entrega, conta de recebimento com erro).
- **Taxa de conveniência** (HU-055): Não cobrar (padrão) · R$ por ingresso · % sobre o preço do ingresso. Cada evento pode mudar o padrão.
- Alterações ficam na auditoria (HU-113).

### HU-007 — Conta de recebimento e meios de pagamento · M · NV
**Como** administrador do sistema, **quero** configurar a conta de recebimento, os meios de pagamento aceitos e o parcelamento, e testar a conexão, **para** que as vendas caiam direto na conta da produtora.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../assets/telas/S02.png"><img src="../assets/telas/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S02 Conta de recebimento

<a href="../assets/telas/adm/S02.png"><img src="../assets/telas/adm/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Meios de pagamento aceitos:** Pix, Cartão de crédito e Boleto, cada um ligado ou desligado; pelo menos um ativo. O checkout só mostra os ativos.
- **Pix:** banco, chave Pix e titular (CNPJ da produtora). O QR expira junto com a reserva (HU-112).
- **Cartão de crédito** (convênio C6): parcelas até **12x**; faixa **sem juros** configurável (padrão **1x a 6x**, juros pagos pela produtora) e **com juros** acima dela (padrão **7x a 12x**, juros do cartão pagos pelo comprador).
- **Boleto:** banco emissor, vencimento (padrão 1 dia útil) e aceitar até X dias antes do evento (padrão 7). Ver HU-057.
- As credenciais do banco são enviadas uma vez ao cofre da Cobranca-API e **nunca** ficam no banco de dados do Gestão de Shows; a tela mostra só os 4 últimos caracteres.
- Situação da conta: Não configurada · Configurada, não testada · Conectada · Com erro.
```gherkin
Dado a conta de recebimento preenchida
Quando o administrador clica em "Testar conexão"
Então o sistema cria uma cobrança Pix de teste de R$ 0,01 pela Cobranca-API e a cancela em seguida
E a situação passa a "Conectada" com data e hora do teste

Dado a situação "Com erro" ou "Não configurada"
Quando alguém tenta publicar um evento com ingressos pagos
Então a publicação é bloqueada com o link "Configurar conta de recebimento"
```
- Só o perfil Administrador vê e altera a conta; toda alteração exige a senha de novo e fica na auditoria (HU-113).
- Se a Cobranca-API avisar falha de credencial, a situação passa a "Com erro" e o e-mail de contato é avisado.

### HU-004 — Equipe: convite e usuários · M · SY
**Como** administrador, **quero** convidar pessoas da equipe por e-mail e gerenciar seus acessos, **para** dividir o trabalho com segurança.

<!-- telas -->
**Tela no protótipo:** S06 Equipe

<a href="../assets/telas/S06.png"><img src="../assets/telas/S06.png" alt="S06 · Equipe" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S06 Equipe e convites

<a href="../assets/telas/adm/S06.png"><img src="../assets/telas/adm/S06.png" alt="S06 · Equipe e convites (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Convite: nome, e-mail, perfil (HU-005) e, se quiser, eventos permitidos. Expira em 7 dias e pode ser reenviado ou cancelado.
- Situações: Convidado · Ativo · Suspenso. Suspender corta o acesso na hora, sem apagar o histórico.
- Usuário que já agiu no sistema não é excluído, só suspenso (HU-177); quem não aceitou o convite pode ser excluído.
- Deve sempre existir pelo menos um Administrador ativo: o sistema não deixa suspender ou rebaixar o último.
- Lista com filtro por perfil e situação, último acesso e eventos permitidos.

### HU-005 — Perfis de acesso · M · SY/OD
**Como** administrador, **quero** atribuir perfis à equipe, **para** limitar o que cada pessoa vê e faz.

<!-- telas -->
**Tela no protótipo:** S07 Perfis de acesso

<a href="../assets/telas/S07.png"><img src="../assets/telas/S07.png" alt="S07 · Perfis de acesso" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S07 Perfis de acesso

<a href="../assets/telas/adm/S07.png"><img src="../assets/telas/adm/S07.png" alt="S07 · Perfis de acesso (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Perfis fixos no MVP (perfis personalizados ficam para depois):

| Pode… | Administrador | Produtor | Financeiro | Marketing | Portaria |
|---|:-:|:-:|:-:|:-:|:-:|
| Configurações, conta de recebimento, equipe | ✓ | | | | |
| Cadastros (locais e mapa do espaço, tipos de entrada, políticas, modelos) | ✓ | ✓ | | | |
| Criar, editar, publicar, adiar e cancelar evento | ✓ | ✓ | | | |
| Cupons e kits | ✓ | ✓ | | ✓ | |
| Participantes e cortesias | ✓ | ✓ | ver | ver | |
| Financeiro, reembolsos e conciliação | ✓ | ver | ✓ | | |
| Relatórios e exportação de dados pessoais | ✓ | ✓ | ✓ | só vendas, sem dados pessoais | |
| Check-in | ✓ | ✓ | | | ✓ |
| Auditoria | ✓ | | ver | | |

- Qualquer perfil pode ser restrito a eventos específicos; Portaria vê só os eventos atribuídos e só o check-in.
- Mudança de perfil vale no próximo clique (sem precisar sair) e fica na auditoria.

### HU-006 — Autenticação em dois fatores · S · NV
**Como** produtor, **quero** ativar 2FA (TOTP), **para** proteger o acesso ao financeiro.

---

## EP02 — Gestão de Eventos

### HU-010 — Criar evento · M · SY/OD
**Como** produtor, **quero** criar um evento com nome, descrição rica, categoria, imagem de capa, classificação etária, local e data/hora de início e fim, **para** divulgá-lo e vender ingressos.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico · T03 Assistente ⓶ Data e local · T04 Assistente ⓷ Ingressos · T05 Assistente ⓸ Revisar e publicar

<a href="../assets/telas/T02.png"><img src="../assets/telas/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<a href="../assets/telas/T03.png"><img src="../assets/telas/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<a href="../assets/telas/T04.png"><img src="../assets/telas/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../assets/telas/T05.png"><img src="../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): T01 Meus eventos

<a href="../assets/telas/adm/T01.png"><img src="../assets/telas/adm/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado que estou logado com perfil Administrador ou Produtor
Quando preencho os campos obrigatórios e salvo
Então o evento é criado no estágio "Rascunho"
E ele não aparece na vitrine pública
```
- Data de fim deve ser posterior à de início.
- Imagem de capa: JPG/PNG/WebP, até 5 MB, proporção recomendada exibida.
- Fuso horário do evento definido explicitamente.

### HU-011 — Estágios do evento (kanban) · M · OD
**Como** produtor, **quero** acompanhar meus eventos em um quadro por estágios (Rascunho → Publicado → Vendas encerradas → Realizado → Cancelado), **para** ter visão da operação.

<!-- telas -->
**Tela no protótipo:** T01 Meus eventos

<a href="../assets/telas/T01.png"><img src="../assets/telas/T01.png" alt="T01 · Meus eventos" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): T01 Meus eventos

<a href="../assets/telas/adm/T01.png"><img src="../assets/telas/adm/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Transições permitidas são validadas (ex.: não volta de "Realizado" para "Rascunho").
- Mudança de estágio é registrada no histórico com usuário e data/hora.

### HU-012 — Publicar evento · M · SY
**Como** produtor, **quero** publicar o evento, **para** que ele apareça na vitrine e aceite vendas.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar · T07 Evento publicado

<a href="../assets/telas/T05.png"><img src="../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../assets/telas/T07.png"><img src="../assets/telas/T07.png" alt="T07 · Evento publicado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): T01 Meus eventos

<a href="../assets/telas/adm/T01.png"><img src="../assets/telas/adm/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só publica se houver ao menos um tipo de ingresso ativo e, se houver ingresso pago, a conta de recebimento estiver configurada e testada (HU-007).
- Opção de visibilidade: **público** (vitrine e busca) ou **privado** (acessível só por link).
- Gera URL amigável (slug) única.

### HU-013 — Modelos de evento · S · OD
**Como** produtor, **quero** criar eventos a partir de um modelo (tipos de ingresso, perguntas, comunicações e políticas pré-configurados), **para** agilizar eventos recorrentes.

### HU-014 — Duplicar evento · S · SY
**Como** produtor, **quero** duplicar um evento existente, **para** criar uma nova edição sem redigitar tudo.

**Critérios de aceite**
- Copia configurações, ingressos (sem vendas), perguntas e comunicações; datas ficam em branco.

### HU-015 — Múltiplas sessões · M · SY/OD
**Como** produtor, **quero** cadastrar várias sessões (datas/horários) para o mesmo evento, **para** vender uma turnê ou temporada em uma única página.

> Promovida a **M** em 03/12/2026: o festival da Expressar tem duas sessões (19 e 20/12/2026).

**Critérios de aceite**
- Cada sessão tem capacidade e ingressos próprios.
- O comprador escolhe a sessão antes de escolher os ingressos.
- Cada sessão usa o mapa do evento com capacidade e lugares próprios; vender um lugar numa sessão não afeta a outra.
- O kit é **do evento** (decisão da Expressar, 03/12/2026): o cupom vale para qualquer sessão, e o comprador escolhe a sessão na tela de compra, onde inclui o cupom.
- A reserva de lugares para kits (HU-166) só existe em setor de lugares numerados: fica no total do evento e baixa da sessão escolhida na compra com cupom. O painel avisa quando os cupons ainda não usados passam da capacidade livre de uma das sessões (em área livre, só como informação).

### HU-016 — Perguntas de inscrição · M · OD
**Como** produtor, **quero** configurar perguntas personalizadas (texto, múltipla escolha, sim/não) por participante ou por pedido, **para** coletar informações necessárias (tamanho de camiseta, restrição alimentar etc.).

<!-- telas -->
**Tela no protótipo:** E04 Perguntas de inscrição

<a href="../assets/telas/E04.png"><img src="../assets/telas/E04.png" alt="E04 · Perguntas de inscrição" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E04 Perguntas de inscrição

<a href="../assets/telas/adm/E04.png"><img src="../assets/telas/adm/E04.png" alt="E04 · Perguntas de inscrição (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Pergunta pode ser obrigatória ou opcional.
- Pergunta pode ser vinculada a categorias ou tipos de entrada específicos.
- Respostas aparecem na lista de participantes e na exportação.
- Depois da primeira venda, a pergunta não pode mudar de tipo nem ser excluída, só desativada (as respostas já dadas ficam).

### HU-017 — Adiar evento · M · SY/NV
**Como** produtor, **quero** alterar a data de um evento com vendas, **para** remarcá-lo comunicando os compradores.

<!-- telas -->
**Tela no protótipo:** E05 Adiar evento

<a href="../assets/telas/E05.png"><img src="../assets/telas/E05.png" alt="E05 · Adiar evento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E05 Adiar ou cancelar

<a href="../assets/telas/adm/E05.png"><img src="../assets/telas/adm/E05.png" alt="E05 · Adiar ou cancelar (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Informar nova data e horário, motivo (vai no e-mail) e prazo para pedir reembolso (padrão 30 dias, conforme a política do evento, HU-172).
- Antes de confirmar, a tela mostra quantos participantes e pedidos serão avisados.
- Todos os participantes recebem o modelo de e-mail "Evento adiado" (HU-173) com a nova data e o link de reembolso.
- Ingressos emitidos e cupons de kit continuam válidos para a nova data; validades de cupom que terminariam antes da nova data são estendidas na mesma proporção, se o produtor marcar a opção.
- Fica na auditoria (HU-113).

### HU-018 — Cancelar evento · M · SY/NV
**Como** produtor, **quero** cancelar um evento, **para** encerrar vendas e reembolsar os compradores.

<!-- telas -->
**Tela no protótipo:** E05 (cancelar) Cancelar evento

<a href="../assets/telas/E05-cancelar.png"><img src="../assets/telas/E05-cancelar.png" alt="E05-cancelar · Cancelar evento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E05 Adiar ou cancelar

<a href="../assets/telas/adm/E05.png"><img src="../assets/telas/adm/E05.png" alt="E05 · Adiar ou cancelar (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Vendas, kits e cupons bloqueados imediatamente; reservas em andamento são liberadas e as cobranças em aberto canceladas na Cobranca-API.
- Reembolso integral de todos os pedidos pagos, incluindo kits e a taxa de conveniência, se tiver sido cobrada: Pix devolvido pela Cobranca-API; cartão pela fila de reembolsos (HU-082).
- Participantes e titulares de kits notificados pelo modelo "Evento cancelado" (HU-173).
- Exige perfil Administrador ou Produtor e confirmação com digitação do nome do evento; fica na auditoria.
- Acompanhamento: pedidos reembolsados, pendentes e com falha, com reprocessamento.

### HU-019 — Política do evento · S · SY
**Como** produtor, **quero** definir política de cancelamento, transferência e meia-entrada exibida na página do evento, **para** dar transparência ao comprador.

---

### Facilidade de criação de eventos

> Meta de usabilidade: um produtor de primeira viagem publica um evento simples (1 local, 1 data, Inteira + Meia) em **até 5 minutos**, sem ajuda do suporte.

### HU-140 — Assistente de criação em etapas · M · SY
**Como** produtor, **quero** criar o evento por um assistente com poucas etapas, **para** não me perder em um formulário longo.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico · T03 Assistente ⓶ Data e local · T04 Assistente ⓷ Ingressos · T05 Assistente ⓸ Revisar e publicar

<a href="../assets/telas/T02.png"><img src="../assets/telas/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<a href="../assets/telas/T03.png"><img src="../assets/telas/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<a href="../assets/telas/T04.png"><img src="../assets/telas/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../assets/telas/T05.png"><img src="../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): T01 Meus eventos

<a href="../assets/telas/adm/T01.png"><img src="../assets/telas/adm/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Etapas: **1. Básico** (nome, categoria, capa) → **2. Data e local** → **3. Ingressos** → **4. Revisar e publicar**.
- Barra de progresso mostrando a etapa atual; é possível voltar sem perder dados.
- Apenas os campos essenciais aparecem por padrão; os avançados (classificação, perguntas, política, visibilidade) ficam em "Mais opções", com valores padrão sensatos.
- Validação acontece no campo, ao sair dele, com mensagem que diz como corrigir.
- O botão “Criar evento” abre o assistente diretamente na lista de eventos. É possível selecionar um local já cadastrado ou incluir nome e endereço no próprio fluxo.
- A etapa Ingressos oferece a criação do primeiro ingresso sem sair do assistente (HU-144). A etapa de revisão oferece o atalho opcional “Criar cupom” (HU-130) e retorna à revisão após salvar ou fechar o formulário.
- Se a publicação exigir ajustes, o produtor volta diretamente à etapa correspondente pelo checklist (HU-143). Na edição posterior, as abas usam as mesmas seções do assistente.

### HU-141 — Salvamento automático de rascunho · M · NV
**Como** produtor, **quero** que o evento seja salvo automaticamente como rascunho enquanto preencho, **para** não perder o trabalho se fechar a página ou cair a conexão.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico

<a href="../assets/telas/T02.png"><img src="../assets/telas/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
```gherkin
Dado que preenchi a etapa "Básico" do assistente
Quando fecho o navegador e volto depois
Então encontro o evento em "Rascunho" na minha lista
E ao abri-lo continuo da última etapa preenchida
```
- Salva a cada alteração (com debounce de alguns segundos) e exibe "Salvo às HH:MM".

### HU-142 — Pré-visualização da página do evento · M · SY
**Como** produtor, **quero** ver a página do evento exatamente como o comprador verá (desktop e celular), **para** conferir antes de publicar.

<!-- telas -->
**Tela no protótipo:** T06 Pré-visualização

<a href="../assets/telas/T06.png"><img src="../assets/telas/T06.png" alt="T06 · Pré-visualização" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Botão "Pré-visualizar" disponível em qualquer etapa.
- A prévia tem um aviso fixo "Pré-visualização — não publicado" e não permite compra.
- Link de prévia compartilhável com a equipe (só para usuários da organização).

### HU-143 — Checklist de publicação · M · NV
**Como** produtor, **quero** ver uma lista do que falta para publicar, **para** resolver tudo de uma vez.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar

<a href="../assets/telas/T05.png"><img src="../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Itens obrigatórios (ex.: "Adicione ao menos um ingresso", "Cadastre os dados bancários") com link direto para corrigir.
- Itens recomendados (ex.: "Adicione uma descrição com mais de 200 caracteres", "Configure a política de cancelamento") não bloqueiam a publicação.
- O botão "Publicar" fica desabilitado enquanto houver item obrigatório pendente, com o motivo exibido.

### HU-144 — Criação rápida de ingressos e lotes · M · SY/NV
**Como** produtor, **quero** gerar ingressos e lotes com poucos cliques, **para** não configurar cada um manualmente.

<!-- telas -->
**Tela no protótipo:** T04 Assistente ⓷ Ingressos

<a href="../assets/telas/T04.png"><img src="../assets/telas/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Ao criar um ingresso pago, opção marcada por padrão: "Criar também a Meia-entrada" (50% do valor, vinculada — ver HU-032).
- Gerador de lotes: informo nº de lotes, quantidade por lote, preço inicial e aumento (% ou R$) entre lotes; o sistema cria todos e mostra a prévia antes de confirmar.
- Modelos prontos: "Gratuito", "Inteira + Meia", "Uma linha por categoria do mapa" (ex.: VIP + Central + Lateral) e "Lotes progressivos".
- Ingressos podem ser reordenados por arrastar e soltar e duplicados.

### HU-145 — Upload de capa simplificado · S · NV
**Como** produtor, **quero** enviar a imagem de capa e recortá-la direto no sistema, **para** que fique bem em todos os formatos sem usar outro programa.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico

<a href="../assets/telas/T02.png"><img src="../assets/telas/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Arrastar e soltar ou selecionar arquivo; recorte com proporção fixa e prévia nos tamanhos da vitrine, da página do evento e do compartilhamento em redes sociais.
- Compressão automática para web.

### HU-146 — Criação de evento pelo celular · S · NV
**Como** produtor, **quero** criar e publicar um evento pelo celular, **para** não depender do computador.

**Critérios de aceite**
- Todo o assistente (HU-140) funciona em telas a partir de 360 px de largura.

### HU-147 — Agendar publicação e abertura de vendas · M · SY
**Como** produtor, **quero** agendar data/hora para publicar o evento e para abrir as vendas, **para** coordenar com a divulgação.

**Critérios de aceite**
- Evento pode ser publicado com vendas fechadas e contador "Vendas abrem em DD/MM às HH:MM".
- Publicação e abertura acontecem automaticamente na hora agendada, com notificação ao produtor.
- Promovida a **M** em 03/12/2026: a Expressar pode agendar a abertura e o fechamento da venda de kits e da venda de ingressos (HU-181).

---

## EP03 — Local, Setores e Mapa de Assentos

### HU-020 — Cadastro de locais · M · SY
**Como** produtor, **quero** cadastrar locais reutilizáveis, **para** não redigitar a cada evento e reaproveitar o mapa.

<!-- telas -->
**Tela no protótipo:** A01 Locais e mapa do espaço · T03 Assistente ⓶ Data e local

<a href="../assets/telas/A01.png"><img src="../assets/telas/A01.png" alt="A01 · Locais e mapa do espaço" width="720"></a>

<a href="../assets/telas/T03.png"><img src="../assets/telas/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A01 Locais

<a href="../assets/telas/adm/A01.png"><img src="../assets/telas/adm/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Campos: nome*, CEP* (preenche endereço), número, complemento, cidade/UF, capacidade máxima* (alvará), acessibilidade (rampa, banheiro adaptado, área PCD), estacionamento, observações para o comprador, foto.
- O local tem o **mapa do espaço**, onde se desenham setores e categorias (HU-025, HU-170). Ao usar o local num evento, o mapa é copiado para o evento; mudar o local depois não muda eventos já criados.
- A soma das capacidades dos setores de um evento não passa da capacidade máxima do local.
- Mapa de localização (geolocalização) na página do evento.
- Local em uso por evento não é excluído, só inativado (HU-177).
- A lista permite buscar por nome e cidade. Ao salvar, validar endereço, fuso e capacidade inteira positiva. O botão **Salvar e abrir mapa** leva ao editor do mesmo local. Ao inativá-lo, manter os eventos vinculados consultáveis.

### HU-021 — Setores do evento · M · NV
**Como** produtor, **quero** dividir o local em setores (ex.: VIP, Central, Lateral) com capacidade própria e uma **categoria de ingresso** desenhados no mapa do espaço (HU-170), **para** controlar a lotação de cada área.

<!-- telas -->
**Tela no protótipo:** T03b Mapa do espaço (edição)

<a href="../assets/telas/T03b.png"><img src="../assets/telas/T03b.png" alt="T03b · Mapa do espaço (edição)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- A soma das capacidades dos setores não pode exceder a capacidade do local.
- Vários tipos de ingresso podem consumir a capacidade do mesmo setor (ex.: Inteira e Meia da Central).

### HU-022 — Mapa de assentos numerados (modelo sala de cinema) · M · NV
**Como** administrador do evento, **quero** montar um mapa de lugares numerados no padrão das salas de cinema (fileiras com letras, lugares com números, corredores e tela/palco à frente), **para** vender lugares marcados em teatros e auditórios.

<!-- telas -->
**Tela no protótipo:** T03c Assentos numerados (edição)

<a href="../assets/telas/T03c.png"><img src="../assets/telas/T03c.png" alt="T03c · Assentos numerados (edição)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): T03c Assentos numerados

<a href="../assets/telas/adm/T03c.png"><img src="../assets/telas/adm/T03c.png" alt="T03c · Assentos numerados (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Gerador inicial: nº de fileiras, lugares por fileira, posição dos corredores e sentido da numeração; depois é possível ajustar lugar a lugar.
- Cada lugar tem um **tipo**: comum, espaço para cadeira de rodas, acompanhante, PCD/mobilidade reduzida, pessoa obesa (assento largo) ou bloqueado (técnica, visão obstruída, produção).
- Tipos se distinguem por cor **e** símbolo (♿, A, M, O, ×) e o assento para pessoa obesa é desenhado mais largo.
- Um setor do mapa de setores (HU-025) pode ser do tipo "lugares numerados" e abrir este editor; a capacidade do setor passa a ser o total de lugares vendáveis do mapa.
- O editor mostra quantos lugares reservados (♿, A, M, O) o setor tem; esses lugares entram na **cota do evento** (HU-029), que é recalculada a cada alteração.

### HU-023 — Escolha de assento pelo comprador · M · NV
**Como** comprador, **quero** escolher meu assento em um mapa interativo, **para** saber exatamente onde vou sentar.

<!-- telas -->
**Tela no protótipo:** T03c (comprador) Assentos numerados (comprador)

<a href="../assets/telas/T03c-comprador.png"><img src="../assets/telas/T03c-comprador.png" alt="T03c-comprador · Assentos numerados (comprador)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Assentos ocupados/reservados aparecem indisponíveis em tempo real.
- Assento fica reservado durante o tempo do carrinho (HU-050).
- Mesma experiência das salas de cinema: tela/palco no topo, legenda fixa, lugares ocupados indisponíveis, escolha de vários lugares lado a lado.
- Ao escolher um lugar reservado por lei, o comprador vê um aviso de que a condição pode ser comprovada na entrada e de que o lugar vizinho é do acompanhante.
- Alternativa em lista de texto (fileira/lugar/tipo), navegável por teclado e leitor de tela.

### HU-024 — Bloqueio de assentos/cotas · S · NV
**Como** produtor, **quero** bloquear assentos ou quantidades (imprensa, patrocinadores, PCD), **para** que não sejam vendidos ao público.

### Mapa do local por setores (visão do administrador do evento)

> O administrador desenha o local dividido em **setores** (ex.: VIP, Central, Lateral, PCD) e liga cada setor a uma **categoria de ingresso**. Cada setor é de um de **dois tipos**:
> - **Área livre:** sem lugar marcado; quem compra fica em qualquer ponto do setor e a venda controla só a quantidade.
> - **Assentos numerados:** o setor abre o mapa de assentos no modelo sala de cinema (HU-022) e o comprador escolhe o lugar (HU-023).
>
> Um mesmo local pode misturar os dois tipos (ex.: VIP numerado e Central/Laterais em área livre). Os dois tipos fazem parte do MVP.

### HU-025 — Editor visual do mapa do local · M · NV
**Como** administrador do evento, **quero** desenhar a planta do local com setores e elementos fixos, **para** separar visualmente as áreas que vendo.

<!-- telas -->
**Tela no protótipo:** T03b Mapa do espaço (edição)

<a href="../assets/telas/T03b.png"><img src="../assets/telas/T03b.png" alt="T03b · Mapa do espaço (edição)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A05 Setores e categorias do mapa · T03c Assentos numerados

<a href="../assets/telas/adm/A05.png"><img src="../assets/telas/adm/A05.png" alt="A05 · Setores e categorias do mapa (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/T03c.png"><img src="../assets/telas/adm/T03c.png" alt="T03c · Assentos numerados (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Acesso pelo cadastro do local ("Desenhar no mapa", mapa do espaço) e, para a cópia do evento, pela etapa "Data e local" do assistente (HU-140) e pela aba "Local" do evento.
- Ferramentas: **setor retangular**, **setor em polígono** (clique ponto a ponto), **palco**, **bar**, **banheiro**, **entrada/saída** e **texto livre**.
- Cada setor tem nome, cor e **tipo** (área livre ou assentos numerados); pode ser movido, redimensionado, duplicado e excluído.
- Área livre: o administrador informa a capacidade. Assentos numerados: o botão "Editar assentos" abre o editor da HU-022 e a capacidade passa a ser o total de lugares vendáveis do mapa.
- Trocar o tipo de um setor com vendas não é permitido.
- Grade com "encaixar na grade", zoom, desfazer/refazer e salvamento automático (HU-141).
- Opção de usar a **planta do local (imagem/PDF)** como fundo para desenhar por cima.
- No MVP bastam setor retangular, elementos fixos e planta de fundo; setor em polígono, texto livre e zoom podem ficar para a Release 2.
- Elementos fixos (palco, bar, banheiro, entrada) não são vendáveis e não têm capacidade.

### HU-026 — Ligar setores às categorias de ingresso · M · NV
**Como** administrador do evento, **quero** ligar cada setor desenhado a uma categoria de ingresso (ex.: VIP, Central, Lateral, PCD), **para** que os ingressos vendidos respeitem a área e a lotação.

<!-- telas -->
**Tela no protótipo:** T03b Mapa do espaço (edição)

<a href="../assets/telas/T03b.png"><img src="../assets/telas/T03b.png" alt="T03b · Mapa do espaço (edição)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A05 Setores e categorias do mapa

<a href="../assets/telas/adm/A05.png"><img src="../assets/telas/adm/A05.png" alt="A05 · Setores e categorias do mapa (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado um mapa com o setor "Lateral esquerda" de 300 lugares
Quando ligo o setor à categoria "Lateral"
Então o setor assume a cor da categoria
E todos os tipos de ingresso da categoria (Inteira, Meia, lotes) consomem a capacidade de 300
E o painel mostra "Lateral · 300 lugares · 1 setor"
```
- Uma categoria pode reunir vários setores (ex.: Lateral esquerda e Lateral direita); um setor pertence a uma só categoria.
- As categorias são livres e criadas no próprio mapa (HU-170): o administrador cria as que quiser (VIP, Central, Lateral, Camarote, Frontstage…), cada uma com nome, cor e descrição curta exibida ao comprador.
- A soma das capacidades dos setores não pode exceder a capacidade do local (HU-021); o editor mostra o total em tempo real e avisa ao ultrapassar.
- Setor sem categoria aparece hachurado e é item **obrigatório** no checklist de publicação (HU-143).
- Na etapa Ingressos (HU-144), o campo "Setor" passa a listar as categorias do mapa.
- Alterar a capacidade de um setor com vendas não pode deixá-la abaixo do total já vendido.

### HU-027 — Modelos e reaproveitamento de mapas · S · NV
**Como** administrador do evento, **quero** começar por um modelo de mapa e salvar o mapa no cadastro do local, **para** não redesenhar a cada show.

**Critérios de aceite**
- Modelos prontos: "Palco + Pista", "Palco + VIP + Central + Laterais", "Teatro (plateia/balcão)" e "Arena 360°".
- O mapa salvo fica no local (HU-020) e é copiado para cada evento novo nesse local; mudanças no evento não alteram o mapa original, salvo se o administrador escolher "Atualizar mapa do local".

### HU-028 — Mapa de setores na página do evento · M · SY
**Como** comprador, **quero** ver o mapa de setores na página do evento e clicar em um setor para ver os ingressos dele, **para** entender onde vou ficar antes de comprar.

<!-- telas -->
**Tela no protótipo:** T03b (comprador) Mapa do espaço (visão do comprador)

<a href="../assets/telas/T03b-comprador.png"><img src="../assets/telas/T03b-comprador.png" alt="T03b-comprador · Mapa do espaço (visão do comprador)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Cada setor mostra categoria, menor preço disponível e situação (disponível, últimos ingressos, esgotado).
- Ao clicar no setor, a lista de ingressos é filtrada pela categoria.
- Setores esgotados aparecem com o texto "Esgotado", não só com cor diferente.

### HU-029 — Cota legal de acessibilidade no mapa · M · NV
**Como** administrador do evento, **quero** que o sistema calcule e valide os lugares reservados a pessoas com deficiência e mobilidade reduzida, **para** cumprir a Lei 13.146/2015 (art. 44) e o Decreto 5.296/2004 (arts. 23, 23-A e 23-B, com redação do Decreto 9.404/2018).

**Regras de cálculo** (Decreto 5.296/2004, art. 23)

| Lotação | Espaços para cadeira de rodas | Assentos PCD / mobilidade reduzida |
|---|---|---|
| Até 1.000 lugares | 2%, mínimo 1 | 2%, mínimo 1 |
| Acima de 1.000 | 20 + 1% do que exceder 1.000 | 20 + 1% do que exceder 1.000 |

- Fração arredonda para o inteiro superior (§ 9º). Ex.: 140 lugares → 3 espaços e 3 assentos; 1.500 lugares → 25 e 25.
- 50% dos assentos reservados devem servir a **pessoa obesa** (dimensões da norma ABNT), mínimo 1 (§ 2º).
- Cada espaço/assento reservado tem lugar para **acompanhante ao lado** (Lei 13.146, art. 44, § 3º).

<!-- telas -->
**Tela no protótipo:** T03b Mapa do espaço (edição)

<a href="../assets/telas/T03b.png"><img src="../assets/telas/T03b.png" alt="T03b · Mapa do espaço (edição)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): T03c Assentos numerados

<a href="../assets/telas/adm/T03c.png"><img src="../assets/telas/adm/T03c.png" alt="T03c · Assentos numerados (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Painel "Cota de acessibilidade do evento" no mapa do local (HU-025) mostra exigido × configurado, com ✓/✗ por regra; cumprir a cota é item **obrigatório** no checklist de publicação (HU-143).
- Validação de que cada espaço para cadeira de rodas tem um lugar de acompanhante (vizinho, no setor numerado; em quantidade igual, na Área PCD).
- **A cota é única para o evento todo**, calculada sobre a lotação total (soma de todos os setores, livres e numerados), e não por setor.
- Os lugares reservados de todos os setores somam para a cota:
  - em **setor de assentos numerados**, os lugares marcados como ♿, A, M e O no mapa (HU-022);
  - em **setor de área livre**, as quantidades informadas no setor marcado como "Área PCD" (espaços para cadeira de rodas, assentos PCD/mobilidade reduzida, assentos para pessoa obesa e acompanhantes), vendidas como tipos de ingresso próprios (ex.: "PCD — cadeirante + acompanhante").
- O painel do mapa do local mostra a cota do evento (exigido × configurado, somando todos os setores) e de onde vem cada lugar reservado.
- Recomendação, sem bloquear a publicação: o art. 44, § 1º, da Lei 13.146/2015 fala em distribuir esses lugares "em locais diversos, de boa visibilidade, em todos os setores"; o painel informa em quais setores há lugares reservados para o administrador decidir.
- **Prazo de reserva** (art. 23-A): os lugares reservados ficam bloqueados ao público geral desde o início das vendas até **24 h antes** do evento (**72 h** em locais com capacidade acima de 10 mil pessoas). Depois disso, só são liberados se os demais lugares do setor estiverem esgotados. A liberação é automática e registrada na auditoria (HU-113).
- Os lugares reservados aparecem identificados no mapa da página de venda (art. 23-B), e a página do evento informa os recursos de acessibilidade disponíveis.
- O ingresso da pessoa com deficiência não pode custar mais do que o das demais pessoas (art. 44, § 7º); a meia-entrada PCD vale em qualquer lugar, não só nos reservados (art. 23, § 11).
- O mapa do comprador tem alternativa em lista de texto navegável por teclado e leitor de tela.
- Categorias e tipos de lugar se distinguem por cor **e** por rótulo/símbolo, nunca só por cor.

> Fonte: textos do Planalto (Lei 13.146/2015 e Decreto 9.404/2018). Validar com o jurídico e com normas estaduais/municipais aplicáveis ao local.

---

## EP04 — Ingressos, Lotes e Combos

### HU-030 — Tipos de ingresso · M · SY/OD
**Como** produtor, **quero** criar os ingressos do evento combinando **categoria** (vinda do setor desenhado no mapa, HU-170) e **tipo de entrada** (HU-171: inteira, meia…), com preço, quantidade, mín./máx. por pedido e período de venda, **para** oferecer as opções certas em cada setor.

**Critérios de aceite**
- Ingresso pode ser pago ou gratuito.
- Fora do período de venda, o ingresso aparece como "Em breve" ou "Vendas encerradas".
- Ao esgotar, exibe "Esgotado".

### HU-031 — Lotes com virada automática · M · SY
**Como** produtor, **quero** configurar lotes (1º, 2º, 3º…) com preço, quantidade e data limite, **para** aumentar o preço conforme a demanda.

**Critérios de aceite**
```gherkin
Dado um ingresso com 1º lote de 100 unidades até 10/01 e 2º lote a partir daí
Quando a 100ª unidade do 1º lote é vendida OU chega 10/01 (o que ocorrer primeiro)
Então o 2º lote é ativado automaticamente
E o produtor recebe notificação da virada
```
- Produtor pode virar lote manualmente.
- Unidades de pedidos expirados retornam ao lote em que foram reservadas, se ele ainda estiver ativo.

### HU-032 — Meia-entrada · M · NV
**Como** produtor, **quero** criar ingressos de meia-entrada vinculados ao ingresso inteiro, **para** cumprir a Lei 12.933/2013.

<!-- telas -->
**Tela no protótipo:** A02 Tipos de entrada

<a href="../assets/telas/A02.png"><img src="../assets/telas/A02.png" alt="A02 · Tipos de entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A02 Tipos de entrada

<a href="../assets/telas/adm/A02.png"><img src="../assets/telas/adm/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Preço = 50% do valor da inteira do mesmo lote (calculado automaticamente).
- Sistema alerta se a cota de meia-entrada for inferior a 40% dos ingressos disponíveis.
- Os grupos com direito e os documentos aceitos vêm do cadastro de tipos de entrada (HU-171) e aparecem na página do evento.
- No check-in o operador é alertado a conferir o documento (HU-074).

### HU-033 — Ingresso combo (ingresso + produto) · S · OD
**Como** produtor, **quero** criar ingressos combo que incluam produtos adicionais (ex.: ingresso + kit lanche, ingresso + camiseta), **para** aumentar o ticket médio.

**Critérios de aceite**
- O combo exibe a composição e o preço total.
- Cada componente tem natureza fiscal própria (serviço/produto) para fins de tributação e relatório.
- O check-in indica quais itens o participante tem direito a retirar.

### HU-034 — Ingresso oculto / com código · S · SY
**Como** produtor, **quero** criar ingressos visíveis apenas com código ou link específico, **para** vendas exclusivas (fã-clube, pré-venda de clientes).

### HU-035 — Cortesias · M · SY/OD
**Como** produtor, **quero** emitir ingressos de cortesia nominais, **para** convidados e parceiros.

<!-- telas -->
**Tela no protótipo:** E03 Cortesias

<a href="../assets/telas/E03.png"><img src="../assets/telas/E03.png" alt="E03 · Cortesias" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E03 Cortesias

<a href="../assets/telas/adm/E03.png"><img src="../assets/telas/adm/E03.png" alt="E03 · Cortesias (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Emissão individual (nome, e-mail, CPF opcional) ou em lote para um parceiro (HU-174), escolhendo setor/categoria.
- Cortesia consome a capacidade do setor, mas não gera receita; em setor numerado, o produtor escolhe o lugar.
- Limite de cortesias por evento configurável; a tela mostra usadas / limite.
- Envio por e-mail ao convidado; pode ser cancelada enquanto não tiver check-in.
- Relatório separado e marcação "Cortesia" na lista de participantes e no check-in.

### HU-036 — Limite de compra por CPF · S · NV
**Como** produtor, **quero** limitar a quantidade de ingressos por CPF, **para** reduzir ação de cambistas.

### HU-037 — Ingresso nominal obrigatório · S · SY
**Como** produtor, **quero** exigir nome e CPF de cada participante, **para** controle de acesso e segurança.

### HU-038 — Lista de espera · C · OD
**Como** comprador, **quero** entrar em uma lista de espera quando o ingresso esgotar, **para** ser avisado se houver liberação.

### HU-039 — Pacotes multi-sessão (passaporte) · C · NV
**Como** produtor, **quero** vender passaportes que dão acesso a várias sessões, **para** festivais de vários dias.

---

## EP05 — Vitrine e Descoberta

### HU-040 — Página inicial / vitrine · M · SY
**Como** visitante, **quero** ver eventos em destaque, próximos e por categoria, **para** descobrir shows.

### HU-041 — Busca e filtros · M · SY
**Como** visitante, **quero** buscar por nome/artista e filtrar por cidade, data, categoria e preço, **para** encontrar o evento desejado.

**Critérios de aceite**
- Busca tolerante a acentos e maiúsculas/minúsculas.
- Resultados mostram só eventos publicados, públicos e com data futura.

### HU-042 — Página do evento · M · SY
**Como** visitante, **quero** ver na página do evento descrição, data, local com mapa, ingressos disponíveis com preços, classificação, políticas e produtor, **para** decidir a compra.

**Critérios de aceite**
- Exibir preço com e sem taxa de conveniência, se houver, de forma transparente.
- Metadados Open Graph para compartilhamento em redes sociais.
- Página responsiva e com tempo de carregamento < 2,5 s (LCP) em 4G.

### HU-043 — Compartilhar evento · S · SY
**Como** visitante, **quero** compartilhar o evento em WhatsApp, Instagram e copiar link, **para** convidar amigos.

### HU-044 — Página do produtor · S · SY
**Como** visitante, **quero** ver a página do produtor com seus próximos eventos, **para** acompanhar quem eu gosto.

### HU-045 — Adicionar ao calendário · C · OD
**Como** comprador, **quero** adicionar o evento ao Google Calendar/Outlook (.ics), **para** não esquecer.

---

## EP06 — Carrinho, Checkout e Pagamento

### HU-050 — Reserva temporária no carrinho · M · SY/NV
**Como** comprador, **quero** que os ingressos escolhidos fiquem reservados por um tempo durante o checkout, **para** não perdê-los enquanto pago.

<!-- telas -->
**Tela no protótipo:** S03 Regras de venda

<a href="../assets/telas/S03.png"><img src="../assets/telas/S03.png" alt="S03 · Regras de venda" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S03 Regras de venda

<a href="../assets/telas/adm/S03.png"><img src="../assets/telas/adm/S03.png" alt="S03 · Regras de venda (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado que selecionei 2 ingressos disponíveis
Quando inicio o checkout
Então os 2 ingressos ficam reservados por 5 minutos (configurável nas regras de venda, HU-112)
E vejo um contador regressivo
E se o tempo expirar os ingressos voltam ao estoque e sou informado
```
- Controle de concorrência: nunca vender acima da capacidade (sem overbooking).

### HU-051 — Dados dos participantes · M · SY/OD
**Como** comprador, **quero** informar os dados de cada participante e responder às perguntas do evento, **para** emitir ingressos nominais.

**Critérios de aceite**
- Opção "usar meus dados" para o primeiro ingresso.
- Validação de CPF e e-mail por participante.

### HU-052 — Aplicar cupom · M · SY
**Como** comprador, **quero** aplicar um cupom de desconto no checkout, **para** pagar menos.

**Critérios de aceite**
- Mensagem clara para cupom inválido, expirado ou esgotado.
- Desconto aplicado apenas aos ingressos elegíveis; não incide sobre a taxa de conveniência, se houver.

### HU-053 — Pagamento via PIX · M · NV
**Como** comprador, **quero** pagar com PIX (QR Code e copia-e-cola), **para** ter confirmação imediata.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../assets/telas/S02.png"><img src="../assets/telas/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S02 Conta de recebimento

<a href="../assets/telas/adm/S02.png"><img src="../assets/telas/adm/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- QR Code expira junto com a reserva.
- Confirmação via webhook do gateway; ingresso emitido automaticamente.

### HU-054 — Pagamento com cartão de crédito · M · SY
**Como** comprador, **quero** pagar com cartão em até 12x, **para** caber no meu orçamento.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../assets/telas/S02.png"><img src="../assets/telas/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S02 Conta de recebimento

<a href="../assets/telas/adm/S02.png"><img src="../assets/telas/adm/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só aparece se o cartão estiver ativo na conta de recebimento (HU-007).
- O comprador escolhe as parcelas no checkout, vendo quais são sem juros (padrão 1x a 6x) e quais têm juros do cartão (padrão 7x a 12x).
- O pagamento é feito no **link do banco (C6)** gerado pela Cobranca-API, com o número de parcelas escolhido já fixo e o tipo de juros da faixa (sem juros: pago pela loja; com juros: pago pelo comprador). O comprador volta ao site por uma página de retorno.
- Dados do cartão nunca passam pelo Gestão de Shows.
- O link é cancelado quando a reserva expira (HU-050); a confirmação vem pelo aviso de pagamento da Cobranca-API (HU-121).

### HU-055 — Taxa de conveniência (opcional) · M · SY
**Como** produtor, **quero** escolher se cobro uma taxa de conveniência do comprador, **para** cobrir custos de venda online. Sem repasse, a taxa é receita da própria produtora.

<!-- telas -->
**Tela no protótipo:** S01 Produtora e taxa de conveniência

<a href="../assets/telas/S01.png"><img src="../assets/telas/S01.png" alt="S01 · Produtora e taxa de conveniência" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S01 Produtora

<a href="../assets/telas/adm/S01.png"><img src="../assets/telas/adm/S01.png" alt="S01 · Produtora (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Configurada no cadastro da produtora (HU-003): **Não cobrar (padrão)**, **R$ por ingresso** ou **% sobre o preço do ingresso**. Cada evento pode mudar o padrão.
- Sem taxa, nenhuma tela do comprador mostra a linha de taxa.
- Eventos gratuitos, cortesias e ingressos comprados com cupom de kit não cobram taxa.
- Com taxa, ela é exibida discriminada no resumo do pedido e devolvida no cancelamento do evento.

### HU-056 — Confirmação do pedido e envio do ingresso · M · SY/OD
**Como** comprador, **quero** receber e-mail de confirmação com os ingressos (PDF e link) contendo QR Code único, **para** apresentar na entrada.

**Critérios de aceite**
- QR Code assinado (não adivinhável), um por ingresso.
- Cada participante recebe seu próprio ingresso no e-mail informado.

### HU-057 — Pagamento via boleto · M · SY
**Como** comprador, **quero** pagar com boleto, **para** quando não tenho cartão nem Pix.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../assets/telas/S02.png"><img src="../assets/telas/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S02 Conta de recebimento

<a href="../assets/telas/adm/S02.png"><img src="../assets/telas/adm/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só aparece se o boleto estiver ativo na conta de recebimento (HU-007) e até X dias antes do evento (padrão 7).
- Boleto registrado pela Cobranca-API no banco emissor; o comprador recebe a linha digitável e o PDF por e-mail.
- **Reserva do boleto** (decidido em 03/12/2026): o pedido não usa a reserva de 5 min; os lugares ficam reservados até o vencimento (padrão 1 dia útil) + compensação (até 3 dias úteis). Sem pagamento, o boleto é baixado e os lugares voltam à venda.
- Confirmação pelo aviso de liquidação da Cobranca-API (HU-121).

### HU-058 — Fila virtual em alta demanda · S · NV
**Como** comprador, **quero** entrar em uma fila virtual na abertura de vendas concorridas, **para** ter acesso justo ao checkout.

### HU-059 — Checkout como convidado · C · SY
**Como** comprador, **quero** concluir a compra sem criar senha (conta criada pelo e-mail), **para** comprar mais rápido.

---

## EP07 — Área do Participante

### HU-060 — Meus ingressos · M · SY
**Como** comprador, **quero** ver meus pedidos e ingressos (futuros e passados), **para** acessá-los a qualquer momento.

### HU-061 — Editar dados do participante · S · SY
**Como** comprador, **quero** alterar o nome/CPF do participante uma vez até 24h antes do evento, **para** corrigir erros ou presentear.

**Critérios de aceite**
- Limite de edições e prazo configuráveis pelo produtor.
- Ao editar, o QR Code antigo é invalidado e um novo é emitido.

### HU-062 — Transferir ingresso · S · SY
**Como** participante, **quero** transferir meu ingresso para outra pessoa pelo e-mail dela, **para** quando eu não puder ir.

### HU-063 — Solicitar cancelamento/reembolso · M · NV
**Como** comprador, **quero** solicitar o cancelamento de um pedido dentro do prazo legal/política, **para** receber meu dinheiro de volta.

**Critérios de aceite**
- Dentro de 7 dias da compra (CDC art. 49) e respeitando o prazo mínimo antes do evento definido na política: reembolso automático.
- Fora do prazo: solicitação vai para análise do produtor.
- Ingressos cancelados retornam ao estoque.

### HU-064 — Ingresso na carteira digital · C · NV
**Como** participante, **quero** adicionar o ingresso ao Apple Wallet/Google Wallet, **para** acessá-lo offline.

### HU-065 — Avaliar evento · C · NV
**Como** participante, **quero** avaliar o evento após sua realização, **para** dar feedback ao produtor.

### HU-066 — Exportar/excluir meus dados · M · NV (LGPD)
**Como** usuário, **quero** baixar meus dados e solicitar exclusão da conta, **para** exercer meus direitos pela LGPD.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A04 Clientes e pedidos · S08 Auditoria e privacidade

<a href="../assets/telas/adm/A04.png"><img src="../assets/telas/adm/A04.png" alt="A04 · Clientes e pedidos (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/S08.png"><img src="../assets/telas/adm/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

---

## EP08 — Check-in e Credenciamento

### HU-070 — Check-in por QR Code · M · SY
**Como** operador de portaria, **quero** ler o QR Code do ingresso pela câmera do celular, **para** validar a entrada em segundos.

<!-- telas -->
**Tela no protótipo:** P01 Portaria: leitura do QR

<a href="../assets/telas/P01.png"><img src="../assets/telas/P01.png" alt="P01 · Portaria: leitura do QR" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): P01 Check-in

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado um ingresso válido e ainda não utilizado
Quando leio o QR Code
Então vejo tela verde com nome do participante, tipo de ingresso e setor
E o ingresso é marcado como "Presente" com data/hora e operador

Dado um ingresso já utilizado
Quando leio o QR Code
Então vejo tela vermelha "Ingresso já utilizado" com data/hora e portão do primeiro uso
```
- Ingresso de outro evento/sessão ou cancelado é recusado com motivo.

### HU-071 — Check-in manual · M · SY
**Como** operador, **quero** buscar o participante por nome, CPF ou nº do pedido e confirmar a entrada, **para** quando o QR Code não puder ser lido.

<!-- telas -->
**Tela no protótipo:** P03 Portaria: busca manual

<a href="../assets/telas/P03.png"><img src="../assets/telas/P03.png" alt="P03 · Portaria: busca manual" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): P01 Check-in

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

### HU-072 — Check-in offline · S · SY/NV
**Como** operador, **quero** fazer check-in sem internet e sincronizar depois, **para** não parar a entrada em locais sem sinal.

**Critérios de aceite**
- Download prévio da lista de ingressos do evento.
- Na sincronização, conflitos (mesmo ingresso em dois dispositivos) são sinalizados.

### HU-073 — Restrição por portão/setor · S · NV
**Como** produtor, **quero** configurar quais setores cada portão/operador pode validar, **para** evitar acesso indevido a áreas VIP.

### HU-074 — Alerta de meia-entrada e itens de combo · M · NV/OD
**Como** operador, **quero** ser alertado quando o ingresso for meia-entrada ou combo, **para** conferir documento ou entregar itens.

<!-- telas -->
**Tela no protótipo:** P02 Portaria: alerta de meia-entrada

<a href="../assets/telas/P02.png"><img src="../assets/telas/P02.png" alt="P02 · Portaria: alerta de meia-entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): P01 Check-in

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

### HU-075 — Painel de entrada em tempo real · S · SY
**Como** produtor, **quero** ver quantos participantes já entraram e quantos faltam, por setor e portão, **para** gerenciar a lotação.

### HU-076 — Impressão de crachá/pulseira · C · OD
**Como** operador, **quero** imprimir crachá ou etiqueta de pulseira no check-in, **para** eventos com credenciamento.

### HU-077 — Desfazer check-in · S · NV
**Como** operador com permissão, **quero** desfazer um check-in feito por engano, **para** corrigir o registro (com auditoria).

---

## EP09 — Financeiro e Recebimentos

### HU-080 — Painel financeiro do evento · M · SY
**Como** produtor/financeiro, **quero** ver o resultado financeiro por evento, **para** acompanhar o caixa.

<!-- telas -->
**Tela no protótipo:** F01 Recebimentos e resultado

<a href="../assets/telas/F01.png"><img src="../assets/telas/F01.png" alt="F01 · Recebimentos e resultado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): F01 Recebimentos

<a href="../assets/telas/adm/F01.png"><img src="../assets/telas/adm/F01.png" alt="F01 · Recebimentos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Receita bruta (ingressos e kits separados), descontos (cupons e kits), taxa de conveniência (se houver), reembolsos, tarifas do banco e valor líquido.
- Por meio de pagamento (Pix, cartão) e por categoria de ingresso.
- Filtro por período; exportação CSV.

### HU-081 — Recebimentos na conta da produtora · M · NV
**Como** produtor/financeiro, **quero** acompanhar o que já caiu na conta da produtora e o que está previsto, **para** ter fluxo de caixa.

<!-- telas -->
**Tela no protótipo:** F01 Recebimentos e resultado

<a href="../assets/telas/F01.png"><img src="../assets/telas/F01.png" alt="F01 · Recebimentos e resultado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): F01 Recebimentos

<a href="../assets/telas/adm/F01.png"><img src="../assets/telas/adm/F01.png" alt="F01 · Recebimentos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- O pagamento cai direto na conta da produtora pelo banco (Cobranca-API); não há repasse nem calendário de repasse.
- Por pedido: valor, meio de pagamento, data prevista e data em que caiu na conta (pela conciliação da Cobranca-API).
- Exportação CSV por período e por evento.

### HU-082 — Gestão de reembolsos · M · NV
**Como** produtor/financeiro, **quero** aprovar ou recusar pedidos de reembolso e reembolsar pedidos manualmente, **para** tratar exceções.

<!-- telas -->
**Tela no protótipo:** F02 Reembolsos

<a href="../assets/telas/F02.png"><img src="../assets/telas/F02.png" alt="F02 · Reembolsos" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): F02 Reembolsos

<a href="../assets/telas/adm/F02.png"><img src="../assets/telas/adm/F02.png" alt="F02 · Reembolsos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Fila com origem (pedido do comprador, adiamento, cancelamento do evento, manual), prazo do CDC art. 49 (7 dias da compra) e situação: Solicitado · Aprovado · Em processamento · Concluído · Recusado · Falhou.
- Reembolso parcial (por ingresso) e total. Ao reembolsar, o ingresso é cancelado e o lugar volta à venda.
- Pix devolvido pela Cobranca-API. **Cartão:** a Cobranca-API ainda não tem estorno; até existir, o reembolso de cartão é marcado como "Fazer no banco" e concluído manualmente com comprovante.
- Recusa exige motivo, enviado ao comprador.
- Kit: reembolso só se nenhum cupom do kit foi usado; com cupons usados, reembolso parcial dos não usados (a confirmar, ver fluxo de kits).

### HU-083 — Conciliação com gateway · S · NV
**Como** financeiro da produtora, **quero** conciliar automaticamente pedidos com as transações do banco (conciliação da Cobranca-API), **para** identificar divergências.

<!-- telas -->
**Tela no protótipo:** F03 Conciliação

<a href="../assets/telas/F03.png"><img src="../assets/telas/F03.png" alt="F03 · Conciliação" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): F03 Conciliação

<a href="../assets/telas/adm/F03.png"><img src="../assets/telas/adm/F03.png" alt="F03 · Conciliação (administracao.html)" width="720"></a>

<!-- /telas-adm -->

### HU-084 — Chargeback · S · NV
**Como** financeiro, **quero** ser notificado de chargebacks e ter o ingresso bloqueado automaticamente, **para** reduzir prejuízo.

### HU-085 — Vendas presenciais (bilheteria) · S · NV
**Como** produtor, **quero** registrar vendas na bilheteria (dinheiro/cartão em maquininha), **para** consolidar todos os canais no mesmo controle.

### HU-086 — Emissão de documentos fiscais · C · NV
**Como** produtor, **quero** integração para emissão de NFS-e dos ingressos (e da taxa de conveniência, se houver), **para** cumprir obrigações fiscais.

---

## EP10 — Marketing e Comunicação

### HU-090 — Cupons de desconto · M · SY
**Como** produtor/marketing, **quero** criar cupons (código, % ou valor fixo, validade, quantidade, ingressos elegíveis), **para** promover vendas.

<!-- telas -->
**Tela no protótipo:** C01 Lista de cupons · C02 Cupom rápido

<a href="../assets/telas/C01.png"><img src="../assets/telas/C01.png" alt="C01 · Lista de cupons" width="720"></a>

<a href="../assets/telas/C02.png"><img src="../assets/telas/C02.png" alt="C02 · Cupom rápido" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): C01 Cupons promocionais

<a href="../assets/telas/adm/C01.png"><img src="../assets/telas/adm/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Relatório de uso por cupom (quantidade, receita gerada).
- Cupom pode ser desativado a qualquer momento.

### Facilidade de criação de cupons

> Detalha a HU-090. Meta de usabilidade: criar um cupom simples em **até 30 segundos**.

### HU-130 — Criação rápida de cupom · M · SY
**Como** produtor/marketing, **quero** criar um cupom informando só código e desconto, **para** lançar uma promoção na hora.

<!-- telas -->
**Tela no protótipo:** C02 Cupom rápido · C04 Cupom criado

<a href="../assets/telas/C02.png"><img src="../assets/telas/C02.png" alt="C02 · Cupom rápido" width="720"></a>

<a href="../assets/telas/C04.png"><img src="../assets/telas/C04.png" alt="C04 · Cupom criado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): C01 Cupons promocionais

<a href="../assets/telas/adm/C01.png"><img src="../assets/telas/adm/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Botão "Criar cupom" na tela do evento e na lista de cupons.
- Campos obrigatórios: código e desconto. Os padrões são: válido para todos os ingressos do evento, sem limite de usos, válido até o fim das vendas.
- Botão "Gerar código" sugere um código legível (ex.: `SHOW10-K7P2`).
- No formulário aberto pelo assistente ou pelo painel do evento, o evento já vem selecionado. Na lista geral, o produtor escolhe o evento antes de salvar.
- Validade, limites de uso e restrição por ingresso ficam em “Mais opções”. O resumo anterior ao salvamento mostra o desconto, o evento e a validade e sinaliza quando não há limite de usos.
- O código é único na organização, sem distinção de maiúsculas e minúsculas. Em caso de duplicidade, o formulário mantém os dados e permite corrigir ou gerar outro código.
- Depois de salvar, o produtor pode copiar o código. Para um evento já publicado, também pode copiar o link com o cupom aplicado (HU-134).

### HU-131 — Tipos de desconto · M · SY
**Como** produtor, **quero** escolher o tipo de desconto do cupom, **para** montar promoções diferentes.

<!-- telas -->
**Tela no protótipo:** C02 Cupom rápido

<a href="../assets/telas/C02.png"><img src="../assets/telas/C02.png" alt="C02 · Cupom rápido" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Tipos: **percentual**, **valor fixo por ingresso**, **valor fixo por pedido** e **ingresso gratuito**.
- O preço final de um ingresso nunca fica negativo.
- Um resumo em linguagem natural é exibido ao salvar (ex.: "10% de desconto na Central, até 50 usos, válido até 20/12").

### HU-132 — Regras de uso do cupom · M · SY/NV
**Como** produtor, **quero** limitar o uso do cupom, **para** controlar o custo da promoção.

<!-- telas -->
**Tela no protótipo:** C03 Mais opções do cupom

<a href="../assets/telas/C03.png"><img src="../assets/telas/C03.png" alt="C03 · Mais opções do cupom" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): C01 Cupons promocionais

<a href="../assets/telas/adm/C01.png"><img src="../assets/telas/adm/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Limites opcionais: total de usos, usos por CPF, quantidade mínima e máxima de ingressos no pedido, período de validade (início e fim).
- Restrição opcional a tipos de ingresso e lotes específicos.
- Opção de cupom válido para **vários eventos** da organização.
- Um pedido aceita apenas um cupom (regra padrão, configurável pelo admin).
- Usos de pedidos expirados ou cancelados são devolvidos ao saldo do cupom.

### HU-133 — Geração de cupons em massa · S · SY
**Como** marketing, **quero** gerar centenas de códigos únicos de uso único de uma vez, **para** distribuir a parceiros, sorteios ou listas de clientes.

**Critérios de aceite**
- Informo prefixo, quantidade (até 10.000) e regras; o sistema gera os códigos com as mesmas regras.
- Exportação em CSV dos códigos com status (disponível/usado, pedido, data de uso).

### HU-134 — Link com cupom aplicado · M · SY
**Como** marketing, **quero** um link do evento que já aplica o cupom, **para** que o comprador não precise digitar o código.

<!-- telas -->
**Tela no protótipo:** C04 Cupom criado

<a href="../assets/telas/C04.png"><img src="../assets/telas/C04.png" alt="C04 · Cupom criado" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
```gherkin
Dado o cupom "VIP20" ativo para o evento
Quando o comprador abre o link do evento com o cupom
Então ele vê os preços já com desconto e a etiqueta "Cupom VIP20 aplicado"
E pode remover o cupom no checkout
```
- Botões "Copiar link" e QR Code do link na tela do cupom.
- Se o cupom estiver inválido, a página abre normalmente com aviso discreto.

### HU-135 — Gerenciar cupons (pausar, duplicar, editar) · M · SY
**Como** produtor, **quero** pausar, reativar, duplicar e editar cupons, **para** ajustar promoções sem recriá-las.

<!-- telas -->
**Tela no protótipo:** C01 Lista de cupons

<a href="../assets/telas/C01.png"><img src="../assets/telas/C01.png" alt="C01 · Lista de cupons" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): C01 Cupons promocionais

<a href="../assets/telas/adm/C01.png"><img src="../assets/telas/adm/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Pausar impede novos usos imediatamente; pedidos já pagos não são afetados.
- Edição de desconto em um cupom já usado exige confirmação e não altera pedidos existentes.
- Lista de cupons com busca por código e filtro por status (ativo, pausado, expirado, esgotado).

### HU-136 — Cupom vinculado a promoter · S · SY
**Como** produtor, **quero** vincular um cupom a um promoter/afiliado, **para** atribuir a venda e calcular a comissão (ver HU-093).

### HU-137 — Desempenho do cupom · S · SY
**Como** marketing, **quero** ver por cupom os usos, os ingressos vendidos, a receita gerada e o total de desconto concedido, **para** saber quais promoções compensam.

**Critérios de aceite**
- Dados atualizados em tempo real e exportáveis em CSV.

### HU-091 — Comunicações automáticas agendadas · M · OD
**Como** produtor, **quero** configurar e-mails automáticos (após compra, X dias antes, X horas antes, após o evento), **para** engajar os participantes sem esforço manual.

**Critérios de aceite**
- Modelos editáveis com variáveis (nome, evento, data, local, link do ingresso).
- Log de envio por participante.

### HU-092 — Mensagem em massa aos participantes · S · SY
**Como** produtor, **quero** enviar um comunicado a todos os participantes (ou filtrados por ingresso), **para** avisos de última hora.

### HU-093 — Links de afiliados/promoters · S · SY
**Como** produtor, **quero** gerar links rastreáveis para promoters com comissão, **para** medir e remunerar quem vende.

### HU-094 — Pixel e UTM · S · SY
**Como** marketing, **quero** configurar Meta Pixel, Google Analytics/Tag Manager e capturar UTMs, **para** medir campanhas.

### HU-095 — Notificações por WhatsApp/SMS · C · OD
**Como** participante, **quero** receber lembrete por WhatsApp/SMS, **para** não perder o evento.

### HU-096 — Pesquisa pós-evento · C · OD
**Como** produtor, **quero** enviar pesquisa de satisfação após o evento, **para** melhorar as próximas edições.

---

## EP11 — Relatórios e Painéis

### HU-100 — Painel do evento (vendas em tempo real) · M · SY
**Como** produtor, **quero** um painel por evento, **para** acompanhar vendas e ocupação e chegar rápido às ações do evento.

<!-- telas -->
**Tela no protótipo:** E01 Painel do evento: visão geral

<a href="../assets/telas/E01.png"><img src="../assets/telas/E01.png" alt="E01 · Painel do evento: visão geral" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E01 Painel do evento · R01 Relatórios e exportações

<a href="../assets/telas/adm/E01.png"><img src="../assets/telas/adm/E01.png" alt="E01 · Painel do evento (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/R01.png"><img src="../assets/telas/adm/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Indicadores: ingressos vendidos / capacidade, receita líquida, pedidos aguardando pagamento, cortesias, check-ins (no dia do evento).
- Vendas por dia (gráfico) e ocupação por setor, separando vendidos, reservados para kits (HU-166, só em setor de lugares numerados), cota PCD (HU-029) e disponíveis. Em área livre, os cupons de kit não usados aparecem só como informação.
- Lote atual de cada ingresso e quanto falta para a virada.
- Atalhos: editar evento, mapa, cupons, kits, participantes, cortesias, adiar/cancelar, portaria.
- Atualiza sozinho a cada minuto.

### HU-101 — Lista de participantes · M · SY/OD
**Como** produtor, **quero** listar, filtrar e exportar os participantes, **para** operar o evento.

<!-- telas -->
**Tela no protótipo:** E02 Participantes · R01 Relatórios

<a href="../assets/telas/E02.png"><img src="../assets/telas/E02.png" alt="E02 · Participantes" width="720"></a>

<a href="../assets/telas/R01.png"><img src="../assets/telas/R01.png" alt="R01 · Relatórios" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E02 Participantes · R01 Relatórios e exportações

<a href="../assets/telas/adm/E02.png"><img src="../assets/telas/adm/E02.png" alt="E02 · Participantes (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/R01.png"><img src="../assets/telas/adm/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Colunas: nome, CPF (mascarado), e-mail, categoria/setor e lugar, tipo de entrada, origem (venda, kit, cortesia), pedido, situação (Pago · Aguardando · Cancelado · Presente) e respostas às perguntas (HU-016).
- Busca por nome, CPF, e-mail ou nº do pedido; filtros por setor, tipo de entrada, origem e situação.
- Ações por participante: reenviar ingresso, corrigir nome, ver pedido, cancelar (vai para reembolsos).
- Exportação CSV/XLSX só para perfis autorizados (HU-005), registrada na auditoria (HU-114).

### HU-102 — Relatório de origem das vendas · S · SY
**Como** marketing, **quero** ver vendas por canal (orgânico, cupom, afiliado, UTM), **para** investir onde funciona.

<!-- telas -->
**Tela no protótipo:** R01 Relatórios

<a href="../assets/telas/R01.png"><img src="../assets/telas/R01.png" alt="R01 · Relatórios" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): R01 Relatórios e exportações

<a href="../assets/telas/adm/R01.png"><img src="../assets/telas/adm/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

### HU-103 — Relatório de check-in · S · SY
**Como** produtor, **quero** relatório de presença (comparecimento x vendidos, horário de pico), **para** planejar próximos eventos.

<!-- telas -->
**Tela no protótipo:** R01 Relatórios

<a href="../assets/telas/R01.png"><img src="../assets/telas/R01.png" alt="R01 · Relatórios" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): R01 Relatórios e exportações

<a href="../assets/telas/adm/R01.png"><img src="../assets/telas/adm/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

### HU-104 — Relatório consolidado da produtora · C · NV
**Como** produtor, **quero** ver indicadores de todos os meus eventos (receita, ticket médio, taxa de comparecimento), **para** decisões estratégicas.

---

## EP12 — Administração do sistema e LGPD

### ~~HU-110 — Aprovação de organizações~~ · removida
Removida em 02/12/2026: o sistema atende uma única produtora.

### ~~HU-111 — Moderação de eventos~~ · removida
Removida em 02/12/2026: os eventos são todos da própria produtora; despublicar já está no EP02.

### HU-112 — Regras de venda · M · NV
**Como** administrador do sistema, **quero** definir as regras padrão de venda, **para** que todos os eventos sigam as mesmas regras sem configurar de novo.

<!-- telas -->
**Tela no protótipo:** S03 Regras de venda

<a href="../assets/telas/S03.png"><img src="../assets/telas/S03.png" alt="S03 · Regras de venda" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S03 Regras de venda

<a href="../assets/telas/adm/S03.png"><img src="../assets/telas/adm/S03.png" alt="S03 · Regras de venda (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Tempo de reserva do carrinho: padrão 5 min**, configurável (5, 10, 15 ou 30 min). A cobrança Pix expira junto com a reserva e o link de cartão é cancelado quando ela expira. Boleto segue a HU-057.
- Limite padrão de ingressos por pedido (padrão 6) e por CPF por evento (opcional).
- Prazo padrão de reembolso por arrependimento: 7 dias da compra (CDC art. 49), não pode ser menor.
- Taxa de conveniência fica no cadastro da produtora (HU-003); meios de pagamento e parcelas, na conta de recebimento (HU-007).
- O evento herda os padrões; o produtor pode mudar no evento o que estiver marcado como "pode mudar no evento".
- Mudanças valem para pedidos novos; pedidos em andamento seguem a regra de quando começaram. Fica na auditoria.

### HU-113 — Trilha de auditoria · M · NV
**Como** administrador, **quero** registrar quem fez o quê, **para** rastreabilidade.

<!-- telas -->
**Tela no protótipo:** S08 Auditoria e LGPD

<a href="../assets/telas/S08.png"><img src="../assets/telas/S08.png" alt="S08 · Auditoria e LGPD" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S08 Auditoria e privacidade

<a href="../assets/telas/adm/S08.png"><img src="../assets/telas/adm/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Registra: data/hora, usuário, ação, objeto (evento, lote, cupom, kit, conta de recebimento, usuário…), valor antes e depois, IP.
- Ações obrigatórias: mudança de preço ou lote, publicação, adiamento e cancelamento, cortesias, reembolsos, check-in desfeito, conta de recebimento, parâmetros de venda, perfis e equipe, exportação de dados pessoais.
- Ninguém edita nem apaga registros; tela com filtros por período, usuário, ação e evento; exportação CSV.
- Guardado por pelo menos 5 anos.

### HU-114 — Gestão de consentimentos (LGPD) · M · NV
**Como** administrador, **quero** registrar consentimentos de marketing e atender solicitações de titulares, **para** cumprir a LGPD.

<!-- telas -->
**Tela no protótipo:** S08 Auditoria e LGPD

<a href="../assets/telas/S08.png"><img src="../assets/telas/S08.png" alt="S08 · Auditoria e LGPD" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S08 Auditoria e privacidade

<a href="../assets/telas/adm/S08.png"><img src="../assets/telas/adm/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Consentimento de marketing separado do aceite dos termos.
- Exportação de dados de participantes só para perfis autorizados, registrada na auditoria.

### HU-115 — Suporte ao comprador · S · SY
Coberta pela consulta de clientes e pedidos (HU-175), que entrou no MVP.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A04 Clientes e pedidos

<a href="../assets/telas/adm/A04.png"><img src="../assets/telas/adm/A04.png" alt="A04 · Clientes e pedidos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

### HU-116 — Fale com o produtor · C · SY
**Como** comprador, **quero** enviar mensagem ao produtor pela página do evento, **para** tirar dúvidas.

---

## EP13 — Confirmação, emissão e entrega

### HU-120 — Confirmar pedido gratuito · M · OD/NV
**Como** comprador, **quero** concluir um pedido com total de R$ 0,00, **para** receber meus ingressos sem uma etapa de pagamento.

**Critérios de aceite**
- O fluxo exige uma reserva vigente e os dados obrigatórios do participante (HU-050 e HU-051).
- A confirmação consome a reserva uma única vez e dispara a emissão da HU-056. Uma repetição da solicitação devolve o mesmo pedido confirmado.
- Caso a reserva tenha expirado, o pedido fica sem confirmação e o comprador pode iniciar uma nova reserva conforme a disponibilidade.
- O relatório registra a quantidade emitida e valor recebido igual a zero.

### HU-121 — Confirmar pagamentos de forma consistente · M · NV
**Como** responsável financeiro, **quero** que o sistema valide e processe as confirmações do provedor uma única vez, **para** impedir cobranças conciliadas ou ingressos emitidos em duplicidade.

**Critérios de aceite**
- A confirmação é autenticada e vinculada ao pedido, com conferência de identificador, valor e moeda. Divergências ficam registradas para análise e não habilitam a emissão.
- Notificações duplicadas ou fora de ordem preservam a confirmação já processada e geram, no máximo, um ingresso por unidade comprada.
- A confirmação de pagamento e o consumo da reserva preservam a capacidade mesmo quando concorrem com o vencimento da reserva (HU-050).
- Pagamento aprovado após a liberação da reserva entra em fila de resolução financeira, sem emissão automática. O comprador vê o status e a operação tem histórico para concluir o reembolso pela HU-082.

### HU-122 — Recuperar falhas de emissão e entrega · M · NV
**Como** comprador, **quero** acessar meu ingresso mesmo quando o envio por e-mail falhar, **para** conseguir apresentá-lo na entrada.

**Critérios de aceite**
- Um pedido confirmado exibe o estado da emissão. Assim que o ingresso é emitido, o comprador autorizado pode baixá-lo em Meus ingressos (HU-060).
- Falhas de geração e envio ficam registradas separadamente e podem ser reprocessadas. A nova tentativa preserva o identificador e o QR Code de qualquer ingresso já emitido.
- Se o e-mail falhar em definitivo, o comprador ainda pode baixar o ingresso emitido e a equipe autorizada consegue identificar o motivo do erro.

---

## EP14 — Kits de ingressos e cupons de kit

> **Conceito.** Um **kit** é um pacote vendido **ao público, na página do evento**, que dá direito a **vários cupons de desconto** com regras próprias. Ao confirmar a venda do kit, o sistema gera **um cupom individual por ingresso**. Não existe troca de cupom por ingresso: o ingresso é sempre **comprado** na tela de compra normal (sessão, setor/categoria, quantidade) e o comprador **inclui o cupom** no campo de cupom, um cupom por ingresso. O desconto pode ser de qualquer valor (R$) ou percentual, inclusive 100% (o pedido sai por R$ 0,00, mas continua sendo uma compra).
> Diferente do combo (HU-033), que junta ingresso + produto numa única compra.

> **Exemplo principal: Kit Expressar** (definição do usuário, 03/12/2026). **5 ingressos gratuitos** (5 cupons de 100%) **+ 10 cupons de X%**, todos em **qualquer setor** e qualquer sessão do evento. **X é definido no cadastro** ou fica **a definir** e o administrador informa depois (HU-162). Cada cupom é individual e de uso único; o ingresso é comprado na tela de compra com o cupom (o de 100% sai por R$ 0,00). Sem reserva de lugares (o festival é área livre) e sem taxa de conveniência.

> **Cadastro, não lista fixa.** O administrador cadastra **quantos kits quiser**, combinando livremente os elementos abaixo. O Kit Expressar e os 6 exemplos adicionais são **configurações que o cadastro precisa suportar** (e viram cenários de teste); não são os kits do sistema.

**Elementos configuráveis**

| Nível | Elemento | Opções |
|---|---|---|
| Kit | Nome, descrição, código (prefixo dos cupons) | Livre |
| Kit | Preço do kit | R$ 0,00 ou mais |
| Kit | Quantidade de kits à venda e período de venda | Livre |
| Kit | Reservar lugares ao vender (HU-166) | Sim / não (só em setor de lugares numerados) |
| Item (1 ou mais por kit) | Quantidade de cupons | 1 ou mais |
| Item | Setor/categoria permitido | Qualquer setor, ou um setor/categoria do mapa (ex.: Plateia, Mezanino) |
| Item | Tipo de desconto | Percentual (até 100%) · valor fixo (R$) por ingresso · a definir |
| Item | Validade do cupom | Até a data · de uma data a outra · a partir de uma data · sem prazo (até o fim das vendas) |
| Item | Papel do item | Ingresso do kit, ou **desconto extra** (cupom adicional, sem reserva de lugar) |

**Exemplo principal e exemplos adicionais de configuração que o cadastro deve suportar**

| Exemplo | Itens | Desconto | Validade | O que exercita |
|---|---|---|---|---|
| **Kit Expressar** (principal) | 5 ingressos + 10 ingressos, qualquer setor | 100% nos 5; **X%** nos 10 (X definido no cadastro, ex.: 20%, ou **a definir**) | Sem prazo (até o fim das vendas) | Dois itens; cupom de 100%; percentual definido ou pendente (HU-162) |
| 1 | 5 ingressos em qualquer setor + 1 desconto extra de 10% | Cupom de 100% nos 5; 10% no extra | Extra válido até a data X | Dois itens; desconto extra |
| 2 | 5 ingressos | 10% em cada | De x a y | Percentual com período |
| 3 | 3 ingressos | 5% em cada | A partir do dia z | Validade que começa no futuro |
| 4 | 3 ingressos | **A definir** (acordo com patrocinadores); sem definição, a compra sai sem desconto | Até o dia X | Desconto pendente (HU-162) |
| 5 | 2 Mezanino + 3 Plateia | Cupom de 100% | Sem prazo | Itens presos a setores diferentes |
| 6 | 2 Mezanino | Cupom de 100% | Sem prazo | Um item preso a um setor |

> Os Exemplos 1 a 6 vêm da lista inicial do negócio (nela havia dois "Kit 3"; o segundo virou o Exemplo 4). Os setores seguem o mapa do Festival Expressar (Plateia, Mezanino, PCD, Cadeirantes).

**Decisões do negócio (02/12/2026)**
1. Kits são vendidos **ao público**, na página do evento.
2. Um item pode ser um **desconto extra** (ex.: o 10% do Exemplo 1) (cupom adicional para comprar mais ingressos), não desconto no preço do kit.
3. Item com **cupom de 100%** (ex.: os 5 gratuitos do Kit Expressar; Exemplos 1, 5 e 6): a compra do ingresso com o cupom sai por R$ 0,00.
4. Desconto "a definir" não informado: o cupom pode ser usado e a **compra sai sem desconto**.
5. **Sem taxa de conveniência** na venda do kit e na compra de ingressos com cupom de kit.

> **Atualizado em 03/12/2026 (Expressar):** o Kit Expressar (5 gratuitos + 10 com X%, qualquer setor) passa a ser o exemplo principal. Não existe resgate nem troca de cupom por ingresso; existe a **compra de ingresso com cupom de desconto**, na tela de compra, com cupom de qualquer valor (R$) ou percentual. **Reserva de lugares só em setor de lugares numerados**; em área livre (todo o Festival Expressar) o cupom só dá desconto.

### HU-160 — Cadastrar kit · M · NV
**Como** administrador do evento, **quero** cadastrar kits livremente, combinando itens, descontos e validades, **para** vender pacotes ao público na página do evento.

<!-- telas -->
**Tela no protótipo:** K02 Novo kit

<a href="../assets/telas/K02.png"><img src="../assets/telas/K02.png" alt="K02 · Novo kit" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Campos do kit: nome, descrição, evento, **preço do kit**, quantidade de kits disponíveis e período de venda do kit (a venda de kits do evento abre e fecha manualmente ou por data, HU-181). O kit é sempre **público** (aparece na página do evento, HU-168).
- **Sem taxa de conveniência** no kit (decisão do negócio).
- O kit tem um ou mais **itens**. Cada item define: quantidade de ingressos, categoria/setor permitido (ex.: Plateia, Mezanino, ou "qualquer setor"), regra de desconto (HU-161) e validade (HU-161).
- Não há quantidade fixa de kits nem modelos obrigatórios: qualquer combinação dos elementos configuráveis é aceita, desde que passe nas validações.
- O cadastro precisa montar o **Kit Expressar** (item "5 × qualquer setor, 100%" + item "10 × qualquer setor, X%", com X informado ou a definir) e os 6 exemplos adicionais (ex.: Exemplo 5 = item "2 × Mezanino" + item "3 × Plateia").
- Botão opcional "Preencher com um exemplo" carrega uma configuração para o administrador ajustar; a primeira opção é "Kit Expressar (5 gratuitos + 10 com X%)".
- Resumo em linguagem natural antes de salvar (ex.: "5 cupons de 100% + 10 cupons de 20%, em qualquer setor e qualquer sessão" ou "… + 10 cupons com desconto a definir").
- Kit pode ser duplicado e pausado; kit com vendas não pode ter itens removidos.

### HU-161 — Regras de desconto e validade por item do kit · M · NV
**Como** administrador, **quero** definir para cada item do kit o desconto e o período em que o cupom pode ser usado, **para** montar as condições combinadas com cada cliente.

<!-- telas -->
**Tela no protótipo:** K02 Novo kit

<a href="../assets/telas/K02.png"><img src="../assets/telas/K02.png" alt="K02 · Novo kit" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Tipos de desconto: **Percentual (até 100%)**, **Valor fixo (R$) por ingresso** e **A definir** (HU-162). Cupom de 100% faz o pedido sair por R$ 0,00, mas continua sendo uma compra.
- Um item pode ser marcado como **desconto extra** (ex.: o 10% do Exemplo 1): gera cupom adicional para comprar mais ingressos, fora da quantidade de ingressos do kit e sem reserva de lugares (HU-166).
- Tipos de validade: **até a data X**, **de x a y**, **a partir da data z** e **sem prazo** (até o fim das vendas do evento).
- Validações: data final depois da inicial; nenhuma validade depois do fim do evento.
- O Kit Expressar (nos dois estados de X) e os 6 exemplos adicionais passam pelo mesmo esquema de teste:
```gherkin
Esquema do Cenário: Configurações de kit suportadas pelo cadastro
Dado um kit cadastrado com os itens "<itens>", desconto "<desconto>" e validade "<validade>"
Quando o kit é vendido
Então são gerados <cupons> cupons individuais
E uma compra de ingresso em "<data_uso>" no setor "<setor>", com o cupom incluído na tela de compra, resulta em "<resultado>"

Exemplos:
| exemplo               | itens                     | desconto        | validade          | cupons | data_uso | setor     | resultado                                   |
| Expressar (gratuito)  | 5 qualquer + 10 qualquer  | 100% / 20%      | sem prazo         | 15     | 01/11    | Mezanino  | R$ 0,00 (cupom de 100%)                     |
| Expressar (X=20%)     | 5 qualquer + 10 qualquer  | 100% / 20%      | sem prazo         | 15     | 01/11    | Plateia   | 20% de desconto (Inteira R$ 80,00 → R$ 64,00) |
| Expressar (X a definir) | 5 qualquer + 10 qualquer | 100% / a definir | sem prazo        | 15     | 01/11    | Plateia   | aviso e compra sem desconto                 |
| 1                     | 5 qualquer + 1 extra      | 100% / 10%      | extra até 01/03   | 6      | 15/02    | Plateia   | R$ 0,00 (cupom de 100%)                     |
| 2                     | 5 qualquer                | 10%             | 01/02 a 28/02     | 5      | 01/03    | Plateia   | recusado: fora do período                   |
| 3                     | 3 qualquer                | 5%              | a partir de 10/03 | 3      | 05/03    | Plateia   | recusado: válido a partir de 10/03          |
| 4                     | 3 qualquer                | a definir       | até 10/03         | 3      | 01/03    | Plateia   | aviso e compra sem desconto                 |
| 5                     | 2 Mezanino + 3 Plateia    | 100%            | sem prazo         | 5      | 01/03    | PCD       | recusado: cupom vale Mezanino ou Plateia    |
| 6                     | 2 Mezanino                | 100%            | sem prazo         | 2      | 01/03    | Mezanino  | R$ 0,00                                     |
```
- Um kit novo, diferente dos exemplos (ex.: 4 ingressos Mezanino com R$ 20,00 de desconto até 30/01), também é aceito.

### HU-162 — Desconto a definir (acordo com patrocinadores) · M · NV
**Como** administrador, **quero** vender ou emitir um kit com o desconto ainda **a definir**, **para** fechar o acordo com patrocinadores depois e só então liberar o valor.

Caso principal: o **X%** dos 10 cupons do Kit Expressar, quando não é informado no cadastro.

<!-- telas -->
**Tela no protótipo:** K03 Definir desconto pendente

<a href="../assets/telas/K03.png"><img src="../assets/telas/K03.png" alt="K03 · Definir desconto pendente" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- O item com desconto "a definir" gera os cupons normalmente, com status **"Desconto a definir"** (ex.: os 10 cupons de X% do Kit Expressar; os 5 de 100% ficam "Disponível").
- Enquanto o valor não for informado, o cupom **pode ser usado, mas a compra sai sem desconto**. Antes de confirmar, o comprador vê o aviso "O desconto deste cupom ainda não foi definido. Se comprar agora, o ingresso sai sem desconto" e pode escolher esperar.
- O painel do kit mostra o alerta "Desconto pendente" com a data-limite de uso (dia X) e quantos cupons estão aguardando.
- Ao informar o desconto (ex.: X = 20%), todos os cupons do item passam a "Disponível" com o valor definido, o titular do kit é avisado por e-mail e a alteração fica na auditoria (HU-113).
- Lembrete automático ao administrador 7 dias e 1 dia antes da data-limite se o valor ainda não estiver definido.
- Se a data-limite passar sem definição, os cupons não usados podem ser usados sem desconto até o fim das vendas do evento (decisão do negócio).
- Cupom usado sem desconto não recebe desconto retroativo se o valor for definido depois.
- O desconto definido não pode ser alterado depois que algum cupom do item foi usado.

### HU-163 — Vender ou emitir o kit · M · NV
**Como** administrador, **quero** vender o kit ao público pelo checkout, **para** que o comprador receba os cupons logo após o pagamento.

<!-- telas -->
**Tela no protótipo:** K04 Kits na página do evento

<a href="../assets/telas/K04.png"><img src="../assets/telas/K04.png" alt="K04 · Kits na página do evento" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- O kit aparece na página do evento em "Kits e pacotes"; o comprador paga o preço do kit pelo checkout normal (Pix/cartão, HU-053/054), **sem taxa de conveniência**. Os cupons são gerados quando o pagamento é confirmado.
- Emissão manual para patrocinadores fica fora do escopo por enquanto (decisão do negócio: venda ao público).
- O titular do kit recebe um e-mail com os cupons e o acesso à área "Meus kits".
- Kit cancelado/estornado invalida os cupons ainda não usados; ingressos já comprados com cupom seguem a política de cancelamento (HU-063).

### HU-164 — Cupons individuais do kit · M · NV
**Como** titular de um kit, **quero** receber um cupom individual para cada ingresso do kit, **para** distribuir às pessoas que vão ao evento.

<!-- telas -->
**Tela no protótipo:** K05 Meus kits

<a href="../assets/telas/K05.png"><img src="../assets/telas/K05.png" alt="K05 · Meus kits" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Um cupom por ingresso**: código único (o Kit Expressar gera 15: 5 de 100% e 10 de X%), de **uso único** e válido para **uma** compra de **um** ingresso (o cupom é individual para a compra).
- Cada cupom carrega a regra do item: setor/categoria, desconto e validade.
- Cupons de kit **não acumulam** com outro cupom na mesma compra.
- Em "Meus kits" o titular vê cada cupom com status (Disponível, Aguardando desconto, Usado — por quem e quando, Expirado), pode copiar o código ou o link de compra com o cupom aplicado (HU-134), enviar por e-mail/WhatsApp e baixar a lista em CSV/PDF.
- O código usa o prefixo definido no cadastro do kit (ex.: `EXPR26-G4T7K`), sem permitir adivinhar outros códigos.

### HU-165 — Comprar ingresso com cupom de kit · M · NV
**Como** comprador que recebeu um cupom de kit, **quero** incluí-lo na tela de compra ao comprar meu ingresso, **para** ter o desconto do kit.

<!-- telas -->
**Tela no protótipo:** K06 Comprar com cupom do kit

<a href="../assets/telas/K06.png"><img src="../assets/telas/K06.png" alt="K06 · Comprar com cupom do kit" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
```gherkin
Cenário: Comprar ingresso com cupom de valor
Dado a venda de ingressos aberta e a Plateia Inteira a R$ 80,00
E um cupom de kit de R$ 70,00 em ingresso Plateia, ainda não usado
Quando a compradora escolhe na tela de compra a sessão e 1 Plateia Inteira
E inclui o código do cupom no campo "Cupom"
Então o resumo mostra R$ 80,00 − R$ 70,00 = R$ 10,00, sem taxa de conveniência
E ao confirmar o pagamento o cupom passa a "Usado", vinculado ao pedido e ao participante

Cenário: Comprar ingresso com cupom gratuito do Kit Expressar
Dado um cupom de 100% do Kit Expressar, válido em qualquer setor, ainda não usado
Quando o comprador escolhe 1 Mezanino na tela de compra e inclui o cupom
Então o pedido sai por R$ 0,00 e é confirmado como compra, sem etapa de pagamento

Cenário: Comprar ingresso com cupom de X% do Kit Expressar
Dado um cupom de 20% do Kit Expressar, válido em qualquer setor, ainda não usado
Quando a compradora escolhe 1 Plateia Inteira (R$ 80,00) na tela de compra e inclui o cupom
Então o resumo mostra R$ 80,00 − 20% = R$ 64,00, sem taxa de conveniência
```
- Não existe tela de resgate: o link do cupom abre a tela de compra normal com o cupom já preenchido.
- O cupom vale para **1 ingresso** do setor/categoria permitido (se o item for preso a um); para mais ingressos, um cupom por ingresso.
- Mensagens claras para cupom usado, expirado, fora do período, aguardando desconto ou de outro evento.
- Pedido não pago ou expirado devolve o cupom ao status "Disponível".
- O participante do ingresso comprado com cupom pode ser diferente do titular do kit.
- O cupom vale para qualquer sessão do evento (HU-015): com mais de uma sessão, o titular escolhe a sessão e depois o lugar.
- Ingresso comprado com cupom de kit **não tem taxa de conveniência**, qualquer que seja o desconto.
- Cupom com desconto a definir (ex.: X% do Kit Expressar ainda não informado): compra sem desconto, com o aviso da HU-162.
- Sem reserva de lugar em área livre: o titular compra junto com o público (HU-166).

### HU-166 — Reserva de lugares para kits (lugares numerados) · M · NV
**Como** administrador, **quero** que, em setor de lugares numerados, os lugares dos kits vendidos fiquem garantidos, **para** que o setor não esgote antes de os titulares comprarem com os cupons.

<!-- telas -->
**Tela no protótipo:** K02 Novo kit · E01 Painel do evento: visão geral

<a href="../assets/telas/K02.png"><img src="../assets/telas/K02.png" alt="K02 · Novo kit" width="720"></a>

<a href="../assets/telas/E01.png"><img src="../assets/telas/E01.png" alt="E01 · Painel do evento: visão geral" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Reserva só existe em setor de lugares numerados** (decisão de 03/12/2026). Em **área livre** não há reserva: o cupom só dá desconto e a compra disputa o lugar com o público. O Festival Expressar é todo área livre.
- Opção por kit, disponível só para item preso a setor de lugares numerados: **reservar lugares ao vender o kit**. Cada cupom gerado bloqueia 1 lugar da capacidade desse setor.
- A reserva é de quantidade; o lugar é escolhido na compra com cupom, na tela de compra (HU-023).
- O mapa do local e o painel de vendas mostram "reservado para kits" separado de "vendido" e "disponível" nos setores numerados. Em área livre, o painel mostra "Cupons de kit não usados" apenas como informação, e "Disponível" é lugares − vendidos.
- Cupom expirado ou kit cancelado devolve a reserva ao setor.
- Com reserva ligada, não é possível vender mais kits do que a capacidade restante do setor permite.

### HU-167 — Painel de kits · M · NV
**Como** administrador, **quero** acompanhar os kits vendidos e o uso dos cupons, **para** controlar receita, descontos e pendências com patrocinadores.

<!-- telas -->
**Tela no protótipo:** K01 Kits do evento · E01 Painel do evento: visão geral

<a href="../assets/telas/K01.png"><img src="../assets/telas/K01.png" alt="K01 · Kits do evento" width="720"></a>

<a href="../assets/telas/E01.png"><img src="../assets/telas/E01.png" alt="E01 · Painel do evento: visão geral" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E01 Painel do evento · K01 Kits do evento

<a href="../assets/telas/adm/E01.png"><img src="../assets/telas/adm/E01.png" alt="E01 · Painel do evento (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Por kit: vendidos/emitidos, receita, cupons gerados, usados, disponíveis, aguardando desconto e expirados, e desconto total concedido. Kit com mais de um item mostra o uso por item (ex.: Kit Expressar: cupons de 100% usados e cupons de X% usados).
- Filtro por titular e exportação CSV.
- Destaque para kits com **desconto a definir** e prazo próximo (HU-162), com quantos cupons aguardam (ex.: Kit Expressar com X a definir).

### HU-168 — Kits na página do evento · M · NV
**Como** comprador, **quero** ver os kits públicos na página do evento, **para** comprar um pacote para meu grupo.

<!-- telas -->
**Tela no protótipo:** K04 Kits na página do evento

<a href="../assets/telas/K04.png"><img src="../assets/telas/K04.png" alt="K04 · Kits na página do evento" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Seção "Kits e pacotes" com composição, preço, economia em relação aos ingressos avulsos e validade dos cupons.
- Kit esgotado ou fora do período de venda aparece como tal, por texto.

### HU-181 — Abrir e fechar a venda de kits e de ingressos · M · NV
**Como** produtor, **quero** controlar separadamente quando a venda de kits e a venda de ingressos estão abertas, manualmente ou por data, **para** vender os kits primeiro e fazer caixa antes de contratar o espetáculo.

> Origem: processo da Escola de Dança Expressar (cliente foco, 03/12/2026). Normalmente os kits abrem 90 a 120 dias antes e os ingressos cerca de 60 dias antes, mas **o calendário não é fixo**: o administrador decide (decisão de 03/12/2026).

**Critérios de aceite**
- O evento tem dois controles independentes: **Venda de kits** e **Venda de ingressos**. Cada um tem dois modos:
  - **Manual:** botões "Abrir venda" e "Fechar venda", que valem na hora.
  - **Por data:** início e fim (data e hora). A venda abre e fecha sozinha nesses horários (HU-147).
- O administrador pode trocar de modo a qualquer momento. Um "Fechar venda" manual vale mesmo dentro do período agendado, até alguém abrir de novo ou mudar o modo.
- As duas vendas podem estar abertas ao mesmo tempo, só uma ou nenhuma. O sistema não obriga os kits a abrirem antes dos ingressos.
- A **compra de ingressos com cupom de kit** segue a janela da venda de ingressos: é a mesma tela de compra. Com ela fechada, o link do cupom mostra quando a venda de ingressos abre (se houver data) ou "A venda de ingressos ainda não foi aberta". O titular do kit compra junto com o público.
- A página do evento mostra o estado de cada venda: "Kits à venda", "Ingressos a partir de DD/MM às HH:MM", "Vendas encerradas". Com as duas vendas fechadas e sem data, o evento publicado mostra só as informações e "Vendas em breve".
- Kits vendidos continuam válidos quando a venda de kits fecha. Fechar a venda de kits não fecha a compra com cupom.
- Quando a venda de ingressos abre pela primeira vez, cada titular de kit com cupom não usado recebe um e-mail com o link de "Meus kits" (HU-164).
- Cada abertura e cada fechamento, manual ou automático, fica registrado na auditoria (HU-113) com quem fez e a hora.
- Qualquer pessoa com o link compra o kit; não há validação de matrícula de aluno.

```gherkin
Cenário: Fechar a venda de kits manualmente dentro do período agendado
  Dado a venda de kits por data de 20/08 a 20/12
  Quando o administrador clica em "Fechar venda" em 10/10
  Então a página do evento deixa de vender kits
  E os cupons já vendidos continuam válidos
  E a auditoria registra o fechamento manual

Cenário: Cupom de kit antes de a venda de ingressos abrir
  Dado a venda de ingressos agendada para 20/10 às 10:00
  E um cupom de kit de R$ 70,00 comprado em 25/08
  Quando o titular abre o link do cupom em 01/10
  Então a página informa "A venda de ingressos abre em 20/10 às 10:00; use o cupom na tela de compra"
  E nenhuma compra é feita

Cenário: Abrir a venda de ingressos manualmente
  Dado a venda de ingressos no modo manual e fechada
  Quando o administrador clica em "Abrir venda"
  Então a compra de ingressos, com ou sem cupom de kit, fica disponível na hora
  E cada titular de kit com cupom não usado recebe o e-mail "Os ingressos já podem ser escolhidos"
```

### HU-182 — Caixa antecipado dos kits · M · NV
**Como** produtor, **quero** ver quanto os kits já colocaram na conta e quanto ainda vai entrar, por data, **para** planejar as contratações do espetáculo (local, iluminação, som) antes da venda de ingressos.

**Critérios de aceite**
- O painel financeiro (HU-080) separa a receita de kits da receita de ingressos avulsos.
- Para os kits, mostra: kits vendidos, valor bruto, **já na conta** (Pix e parcelas de cartão recebidas) e **a receber por mês** (parcelas futuras do cartão), conforme a conciliação da Cobranca-API (HU-081, HU-083).
- Mostra os cupons ainda não usados por setor e sessão, para a escola estimar a procura. Em área livre é só informação: nenhum lugar fica reservado (HU-166).
- Exportação em CSV dos recebimentos dos kits por data.

---

## EP15 — Cadastros da administração

> Cadastros base que a produtora configura uma vez e todos os eventos reaproveitam. Os exemplos citados (categorias, tipos de entrada, modelos) são **configurações de exemplo**: o administrador pode criar, renomear e inativar os seus.

### HU-170 — Setores e categorias no mapa do espaço · M · NV
**Como** produtor, **quero** criar os setores e as categorias de ingresso desenhando no mapa do espaço (local), **para** que mapa, ingressos, cupons, kits e relatórios usem os mesmos nomes, sem um cadastro separado.

<!-- telas -->
**Tela no protótipo:** A01 Locais e mapa do espaço · T03b Mapa do espaço (edição)

<a href="../assets/telas/A01.png"><img src="../assets/telas/A01.png" alt="A01 · Locais e mapa do espaço" width="720"></a>

<a href="../assets/telas/T03b.png"><img src="../assets/telas/T03b.png" alt="T03b · Mapa do espaço (edição)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A01 Locais · A05 Setores e categorias do mapa

<a href="../assets/telas/adm/A01.png"><img src="../assets/telas/adm/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A05.png"><img src="../assets/telas/adm/A05.png" alt="A05 · Setores e categorias do mapa (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Não há cadastro avulso de categorias: elas **nascem no editor do mapa do espaço** (HU-025), aberto pelo cadastro do local (HU-020).
- Cada área desenhada recebe nome, cor, tipo (área livre ou assentos numerados), capacidade, categoria e se é **área de acessibilidade** (conta para a cota PCD, HU-029). Uma categoria pode reunir vários setores (HU-026).
- O evento recebe uma **cópia** do mapa do espaço e pode ajustá-la; mudar o espaço depois não altera eventos já criados.
- Ingressos (HU-030, HU-144), cupons (HU-132) e kits (HU-161) escolhem categorias do mapa do evento, nunca texto livre.
- Renomear uma categoria num evento com vendas mantém o nome da época da venda nos pedidos.
- Exemplos de configuração: VIP (numerado), Central, Lateral, Setor Norte, PCD (área de acessibilidade).
- O editor indica o local e a versão em edição. Antes de publicar, comparar capacidade dos setores ativos com o limite do local e listar os conflitos. Setores numerados contam lugares cadastrados e respeitam os bloqueios da sessão.

### HU-171 — Tipos de entrada e regras de meia-entrada · M · NV
**Como** produtor, **quero** cadastrar os tipos de entrada (inteira, meia-entrada e outros), com regra de preço e documentos exigidos, **para** criar ingressos sem repetir regras e cumprir a lei.

<!-- telas -->
**Tela no protótipo:** A02 Tipos de entrada

<a href="../assets/telas/A02.png"><img src="../assets/telas/A02.png" alt="A02 · Tipos de entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A02 Tipos de entrada

<a href="../assets/telas/adm/A02.png"><img src="../assets/telas/adm/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Campos: nome*, regra de preço (100% da inteira, 50% da inteira, valor fixo, gratuito), **grupo com direito** e **documentos aceitos** (texto exibido na página do evento e no check-in), se entra na **cota de meia-entrada** (40% — Lei 12.933/2013) e se exige conferência na portaria (HU-074).
- Exemplos de configuração: Inteira; Meia-entrada estudante (carteira CIE); Meia-entrada idoso (documento com foto, 60+); Meia-entrada PCD e acompanhante; Meia ID Jovem; Promocional (valor fixo, sem documento).
- Ao criar ingresso no evento (HU-030, HU-144) o produtor escolhe categoria × tipos de entrada; o preço da meia é calculado pela regra.
- Alerta se a soma dos ingressos da cota de meia ficar abaixo de 40% dos disponíveis.
- Ao escolher percentual ou valor fixo, mostrar unidade, validar a faixa e pré-visualizar a regra com um valor de inteira. Tipos já utilizados mantêm a regra aplicada no pedido. Mudanças nas regras de meia-entrada dependem de validação antes da publicação.

### HU-172 — Políticas e textos legais · M · NV
**Como** administrador, **quero** manter os Termos de Uso, a Política de Privacidade e as políticas padrão de cancelamento, transferência e meia-entrada, **para** exibi-las no site e registrar o aceite do comprador.

<!-- telas -->
**Tela no protótipo:** S04 Políticas e textos legais

<a href="../assets/telas/S04.png"><img src="../assets/telas/S04.png" alt="S04 · Políticas e textos legais" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S04 Políticas e textos

<a href="../assets/telas/adm/S04.png"><img src="../assets/telas/adm/S04.png" alt="S04 · Políticas e textos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Cada texto tem versões; publicar uma nova versão não apaga as anteriores.
- O pedido guarda a versão aceita pelo comprador (data, hora, IP).
- A política de cancelamento padrão já vem com o arrependimento de 7 dias (CDC art. 49) e não pode retirá-lo.
- O evento usa as políticas padrão ou um texto próprio (HU-019).
- Uma versão publicada fica somente leitura. Para alterar, criar rascunho com base na versão atual, pré-visualizar e publicar com registro do responsável. Confirmar a substituição da versão vigente.

### HU-173 — Modelos de e-mail · M · OD
**Como** produtor, **quero** editar os modelos de e-mail enviados pelo sistema, **para** usar a linguagem da produtora.

<!-- telas -->
**Tela no protótipo:** S05 Modelos de e-mail

<a href="../assets/telas/S05.png"><img src="../assets/telas/S05.png" alt="S05 · Modelos de e-mail" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S05 Modelos de e-mail

<a href="../assets/telas/adm/S05.png"><img src="../assets/telas/adm/S05.png" alt="S05 · Modelos de e-mail (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Modelos de exemplo: confirmação do pedido com ingresso, aguardando pagamento, Pix expirado, boleto emitido, lembrete antes do evento, evento adiado, evento cancelado, reembolso concluído, cupons do kit, desconto de kit definido, cortesia, convite da equipe.
- Variáveis entre chaves, com lista de apoio na tela: `{nome}`, `{evento}`, `{data}`, `{local}`, `{link_ingresso}`, `{codigo_pedido}`, `{cupons}`, `{linha_digitavel}`.
- Pré-visualização com dados de exemplo e "Enviar teste para mim".
- Modelos de sistema podem ser editados, mas não excluídos; "Restaurar texto padrão".
- Log de envio por destinatário (HU-091).
- O preview valida variáveis do tipo de mensagem e identifica as desconhecidas. O envio de teste vai ao endereço do usuário autenticado e não altera os envios programados.

### HU-174 — Parceiros e patrocinadores · S · NV
**Como** produtor, **quero** cadastrar parceiros e patrocinadores (nome, CNPJ/CPF, contato, e-mail), **para** emitir cortesias em lote e vender kits de patrocínio sabendo para quem foram.

<!-- telas -->
**Tela no protótipo:** A03 Parceiros

<a href="../assets/telas/A03.png"><img src="../assets/telas/A03.png" alt="A03 · Parceiros" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A03 Parceiros · E03 Cortesias

<a href="../assets/telas/adm/A03.png"><img src="../assets/telas/adm/A03.png" alt="A03 · Parceiros (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/E03.png"><img src="../assets/telas/adm/E03.png" alt="E03 · Cortesias (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Usado na emissão de cortesias (HU-035) e opcionalmente no kit (HU-163) e no cupom (HU-136).
- Relatório por parceiro: cortesias, kits e cupons usados.
- Buscar por nome e documento autorizado. Inativação retira o parceiro de novas associações. Os vínculos de cortesia, cupom e kit continuam na ficha histórica.

### HU-175 — Clientes e pedidos · M · SY
**Como** administrador ou produtor, **quero** localizar um cliente e seus pedidos, **para** resolver chamados (reenviar ingresso, corrigir nome, cancelar).

<!-- telas -->
**Tela no protótipo:** A04 Clientes e pedidos

<a href="../assets/telas/A04.png"><img src="../assets/telas/A04.png" alt="A04 · Clientes e pedidos" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A04 Clientes e pedidos

<a href="../assets/telas/adm/A04.png"><img src="../assets/telas/adm/A04.png" alt="A04 · Clientes e pedidos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Busca por nome, e-mail, CPF ou nº do pedido.
- Ficha do cliente: dados de contato, consentimentos (HU-114), pedidos com situação, ingressos, kits e cupons.
- Ações: reenviar ingresso ou cupons, corrigir nome do participante (até o check-in), abrir reembolso, exportar ou anonimizar os dados a pedido do titular (LGPD, HU-066).
- Toda ação fica na auditoria.
- Mostrar contato mascarado na lista e revelar somente com permissão. Reenvio informa destinatário mascarado e registra resultado. Cancelamento e reembolso seguem HU-082. Correções e pedidos de privacidade registram motivo e responsável.

### HU-176 — Equipe da portaria por evento · M · NV
**Como** produtor, **quero** escolher quem trabalha na portaria de cada evento e entregar o acesso pelo celular, **para** que o check-in funcione no dia sem configurar nada na hora.

<!-- telas -->
**Tela no protótipo:** E06 Equipe da portaria

<a href="../assets/telas/E06.png"><img src="../assets/telas/E06.png" alt="E06 · Equipe da portaria" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E06 Equipe da portaria · P01 Check-in

<a href="../assets/telas/adm/E06.png"><img src="../assets/telas/adm/E06.png" alt="E06 · Equipe da portaria (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- No evento: lista de usuários com perfil Portaria (HU-005) e, se houver, o portão de cada um (portões e restrição por setor: HU-073, Release 2).
- Acesso pelo link do evento + login do usuário; um QR na tela facilita abrir no celular.
- Teste do leitor antes do evento com um ingresso de teste que não conta presença.
- O acesso da Portaria ao evento termina 24 h depois do fim do evento.
- Um operador revogado perde acesso ao evento nas novas requisições. O teste de leitura deve indicar ingresso válido, já utilizado ou inválido e não alterar o relatório de presença.

### HU-177 — Regras gerais dos cadastros · M · NV
**Como** administrador, **quero** que todos os cadastros sigam as mesmas regras, **para** não perder histórico nem quebrar eventos já vendidos.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A01 Locais · A02 Tipos de entrada · A03 Parceiros · A01 (editar) Formulário de novo cadastro

<a href="../assets/telas/adm/A01.png"><img src="../assets/telas/adm/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A02.png"><img src="../assets/telas/adm/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A03.png"><img src="../assets/telas/adm/A03.png" alt="A03 · Parceiros (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A01-editar.png"><img src="../assets/telas/adm/A01-editar.png" alt="A01-editar · Formulário de novo cadastro (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Situação Ativo / Inativo. Registro em uso (por evento, pedido, cupom ou kit) **não é excluído**, só inativado; inativo não aparece para novas escolhas, mas continua nos históricos.
- Nome único por cadastro (sem diferenciar maiúsculas e acentos).
- Lista com busca, filtro por situação e ordenação; formulário em painel lateral; "Salvar" só habilitado com os obrigatórios preenchidos; mensagem de erro junto ao campo.
- Criação, alteração e inativação registradas na auditoria (HU-113).
- Permissão de cada cadastro conforme a matriz de perfis (HU-005).
- Aplicar a unicidade normalizada aos catálogos com chave de nome, no escopo da produtora ou do cadastro pai. Clientes, pedidos e versões usam identificadores próprios. Disputas por duplicidade mantêm os campos preenchidos e mostram o erro no formulário. Inativar exige confirmação com indicação dos vínculos. Reativar revalida as regras atuais.

### HU-178 — Versionar e aplicar mapa do local · M · NV
**Como** produtor, **quero** publicar versões do mapa e escolher qual usar no evento, **para** reaproveitar o local sem alterar vendas existentes.

<!-- telas -->
**Tela no protótipo:** A01 Locais e mapa do espaço · T03b Mapa do espaço (edição)

<a href="../assets/telas/A01.png"><img src="../assets/telas/A01.png" alt="A01 · Locais e mapa do espaço" width="720"></a>

<a href="../assets/telas/T03b.png"><img src="../assets/telas/T03b.png" alt="T03b · Mapa do espaço (edição)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A05 Setores e categorias do mapa · A06 Versões do mapa

<a href="../assets/telas/adm/A05.png"><img src="../assets/telas/adm/A05.png" alt="A05 · Setores e categorias do mapa (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A06.png"><img src="../assets/telas/adm/A06.png" alt="A06 · Versões do mapa (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Criar rascunho de uma versão existente, editar setores e assentos e validar capacidade e vínculos antes de publicar.
- Registrar o identificador da versão usada no evento. Aplicar outra versão exige revisar ingressos, cupons e kits vinculados.
- Com reserva ativa ou venda confirmada, impedir a troca que invalide assento ou categoria em uso. A tentativa identifica os vínculos e mantém o mapa vigente.

### HU-179 — Manter categorias de evento · M · NV
**Como** produtor, **quero** manter a lista de categorias usada no assistente e na vitrine, **para** classificar meus eventos de modo consistente.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A07 Categorias de evento

<a href="../assets/telas/adm/A07.png"><img src="../assets/telas/adm/A07.png" alt="A07 · Categorias de evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Criar, editar, inativar e reativar categorias de evento seguindo HU-177. O formulário pede nome e aceita descrição opcional.
- O assistente lista categorias ativas. Alterar ou inativar uma categoria preserva os vínculos e o histórico dos eventos existentes.

### HU-180 — Acompanhar solicitações de privacidade · M · NV
**Como** responsável pelos dados da produtora, **quero** registrar e acompanhar solicitações de titulares, **para** executar o atendimento com rastreabilidade.

<!-- telas -->
**Tela no protótipo:** S08 Auditoria e LGPD

<a href="../assets/telas/S08.png"><img src="../assets/telas/S08.png" alt="S08 · Auditoria e LGPD" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S08 Auditoria e privacidade

<a href="../assets/telas/adm/S08.png"><img src="../assets/telas/adm/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- A ficha registra protocolo, tipo, solicitante, responsável, situação e histórico das ações. O acesso exige permissão específica e confirmação de identidade antes de entregar ou alterar dados.
- O encerramento registra o resultado e eventual retenção necessária conforme política aprovada. O log registra ação e responsável com dados pessoais minimizados.
