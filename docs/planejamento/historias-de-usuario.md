# Histórias de Usuário — Gestão de Shows

Formato: **Como** [persona], **quero** [ação], **para** [benefício].
Prioridade (MoSCoW): **M** = Must, **S** = Should, **C** = Could, **W** = Won't (agora).
Origem: **SY** = inspirado no Sympla, **OD** = inspirado no Odoo Eventos, **NV** = necessidade própria/legal.

## Índice de Épicos

| Épico | Nome | HUs |
|---|---|---|
| EP01 | Contas e Permissões | HU-001 a HU-007 |
| EP02 | Gestão de Eventos | HU-010 a HU-019, HU-140 a HU-147 (facilidade de criação) |
| EP03 | Local do evento | HU-020 (mapa, setores e lugares numerados: Release 3, branch `release-3-mapa-setores`) |
| EP04 | Ingressos e Lotes | HU-030 a HU-039 |
| EP05 | Vitrine e Descoberta | HU-040 a HU-045 |
| EP06 | Carrinho, Checkout e Pagamento | HU-050 a HU-058 |
| EP07 | Área do Participante | HU-060 a HU-066 |
| EP08 | Check-in e Credenciamento | HU-070 a HU-072, HU-074 a HU-077 |
| EP09 | Financeiro e Recebimentos | HU-080 a HU-086 |
| EP10 | Marketing e Comunicação | HU-090 a HU-096, HU-130 a HU-137 (cupons) |
| EP11 | Relatórios e Painéis | HU-100 a HU-104 |
| EP12 | Administração do sistema e LGPD | HU-112 a HU-116 (HU-110 e HU-111 removidas) |
| EP13 | Confirmação, emissão e entrega | HU-120 a HU-122 |
| EP14 | Kits de ingressos e cupons de kit | HU-160 a HU-165, HU-167, HU-168, HU-181, HU-182, HU-183 |
| EP15 | Cadastros da administração | HU-171 a HU-177, HU-179, HU-180 |

## Prioridade 1 — Jornada do administrador

O desenvolvimento começa pelo **administrador do evento**, nesta ordem. A visão do comprador vem depois e consome o que o administrador configurou.

| Passo | O que o administrador faz | HUs |
|---|---|---|
| 0. Configurar a produtora (uma vez) | Dados da produtora e taxa de conveniência, conta de recebimento testada com meios de pagamento (separados para kits e ingressos) e parcelas, regras de venda, equipe e perfis, cadastros base (locais, categorias, tipos de entrada, políticas, modelos de e-mail) | HU-003, HU-004, HU-005, HU-007, HU-020, HU-112, HU-171 a HU-173, HU-177, HU-179 |
| 1. Criar o evento | Assistente em 4 etapas, com o ingresso do espetáculo (Inteira e Meia, em qualquer lugar) e a capacidade por sessão; várias sessões, carrossel de imagens, rascunho automático, pré-visualização, checklist e publicação | HU-010, HU-011, HU-012, HU-015, HU-016, HU-140 a HU-145, HU-147 |
| 2. Criar os cupons | Cupom rápido, tipos de desconto, regras de uso, link com cupom e gestão | HU-090, HU-130 a HU-132, HU-134, HU-135 |
| 3. Venda de kits | Kits com vários descontos, gerando um cupom por item com uma quantidade de usos, usados depois na compra do ingresso; abertura e fechamento das vendas; caixa dos kits | HU-160 a HU-165, HU-167, HU-168, HU-181, HU-182, HU-183 |

Observações da ordem:
- O passo 0 é feito uma vez na instalação. Sem a conta de recebimento testada (HU-007), o evento pode ser criado e publicado, mas a venda de kits e a venda de ingressos pagos não abrem (HU-012, HU-143).
- Os kits (passo 3) dependem dos passos 1 e 2: geram cupons, e cada uso de um cupom vale 1 ingresso do espetáculo, em qualquer lugar.
- Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.

### Mapa da administração (menu × telas × HUs)

Todas as telas do administrador usam o mesmo menu: **Eventos · Cupons · Kits · Cadastros · Financeiro · Relatórios · Configurações**. A tela de cada item está no [protótipo](../../prototipo/README.md). Cada HU com tela mostra a imagem dela antes dos critérios de aceite ([todas as imagens](../assets/telas/)).

| Menu | Tela | HUs | Protótipo |
|---|---|---|---|
| Eventos | Meus eventos (estágios) | HU-011 | T01 |
| | Assistente de criação, prévia, checklist, publicação | HU-010, 012, 140 a 145 | T02–T07 |
| | Painel do evento: visão geral e estado das vendas | HU-100, 167, 181 | E01 |
| | Participantes | HU-101 | E02 |
| | Cortesias | HU-035 | E03 |
| | Perguntas de inscrição | HU-016 | E04 |
| | Adiar ou cancelar evento | HU-017, 018 | E05 |
| | Equipe da portaria do evento | HU-176 | E06 |
| Cupons | Lista, criação e gestão | HU-090, 130 a 132, 134, 135 | C01–C04 |
| Kits | Kits do evento selecionado | HU-160 a 162, 167 | K01–K03 |
| Cadastros | Locais (nome, endereço, capacidade) | HU-020 | A01 |
| | Tipos de entrada e meia-entrada | HU-171, 032 | A02 |
| | Categorias de evento | HU-179 | A07 |
| | Clientes e pedidos | HU-175 | A04 |
| Financeiro | Recebimentos e resultado por evento | HU-080, 081 | F01 |
| | Reembolsos | HU-082 | F02 |
| | Conciliação | HU-083 | F03 |
| Relatórios | Catálogo de relatórios e exportações | HU-101, 102, 103 | R01 |
| Configurações | Produtora e taxa de conveniência | HU-003, 055 | S01 |
| | Conta de recebimento: meios de pagamento (kits e ingressos), parcelas | HU-007, 053, 054, 057 | S02 |
| | Regras de venda (reserva, limites) | HU-112, 050 | S03 |
| | Políticas e textos legais | HU-172 | S04 |
| | Modelos de e-mail | HU-173 | S05 |
| | Equipe e perfis | HU-004, 005 | S06, S07 |
| | Auditoria e LGPD | HU-113, 114, 180 | S08 |
| Portaria (celular) | Leitura de QR, alertas, busca manual | HU-070, 074, 071 | P01–P03 |

Regras que valem para todos os cadastros estão na HU-177.

---

## EP01 — Contas e Permissões

> O sistema atende **uma única produtora** (decisão de 02/12/2026).

### HU-001 — Cadastro de comprador · M · SY
**Como** comprador, **quero** criar uma conta com e-mail/senha ou login social (Google), **para** comprar ingressos e acessá-los depois.

<!-- telas -->
**Tela no protótipo:** K06 Compra de ingressos

<a href="../assets/telas/K06-visitante.png"><img src="../assets/telas/K06-visitante.png" alt="K06 · Carrinho do visitante: cupom e continuar pedem login" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Campos obrigatórios: nome, e-mail, CPF, celular, senha (mín. 8 caracteres).
- CPF validado (dígito verificador) e único na plataforma.
- E-mail de confirmação enviado; conta só compra após confirmar e-mail ou concluir login social.
- Aceite de Termos de Uso e Política de Privacidade registrado com data/hora.
- **Compra só com conta (usuário, 04/12/2026):** para comprar kit ou ingresso, o comprador precisa estar logado. Não existe compra como convidado. Os dados do titular (nome, CPF, e-mail) vêm da conta.
- **Carrinho do visitante** (usuário, 04/12/2026): sem login, o visitante navega e adiciona ingressos ao carrinho. O login é pedido ao aplicar cupom ou continuar a compra; depois de entrar, volta ao carrinho como estava. O carrinho fica gravado.
- **Finalidade do CPF** (usuário, 04/12/2026): o CPF fica na conta do comprador e vem dela em toda compra (kit, ingresso, kit emitido sem cobrança, cupom de cortesia). Nenhuma tela de compra pede CPF digitado. A portaria e o atendimento buscam por ele, sempre mascarado na tela.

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
- **Somente caminho On (API do banco) — decisão do usuário, 03/12/2026:** o sistema usa a Cobranca-API online, conectada à API do banco (OAuth2 + certificado). O caminho Off da Cobranca-API (19 bancos, boleto com arquivo CNAB, Pix com QR estático confirmado por conciliação) fica fora do produto.
- **Banco único:** um só banco recebe Pix, cartão e boleto (não há um banco por meio de pagamento). A lista traz só os bancos com API na Cobranca-API: C6 Bank (padrão e único com cartão), Sicoob, Inter e Itaú (o Itaú vem desligado na instalação da Cobranca-API e precisa ser ligado). Com outro banco que não o C6, a tela avisa "Cartão só disponível no C6" e o cartão fica desligado.
- **Dados da conta:** agência*, conta* (com dígito), convênio* (código de cobrança do banco), carteira* (carteira de cobrança do boleto) e chave Pix* do recebedor (titular: CNPJ da produtora). Vão para a Cobranca-API como dados da conta do banco escolhido.
- **Credenciais da conexão:** client ID*, client secret* e certificado da aplicação: arquivo .crt + .key, ou .pfx + senha; ambiente Sandbox ou Produção. As credenciais vão **uma única vez** para a Cobranca-API (`POST /credenciais`), que devolve um token opaco `bapi_…`; o Gestão de Shows guarda **só o token**. Client secret, chave e certificado **nunca** ficam no banco de dados do Gestão de Shows.
- **Certificado:** a tela mostra os metadados que a Cobranca-API devolve (CN/CNPJ, validade, dias restantes, ambiente), por exemplo "Conectado · token guardado · certificado válido até 15/11/2027". Faltando 30 dias para vencer, o administrador e o e-mail de contato são avisados; certificado vencido deixa a situação "Com erro".
- **Meios de pagamento aceitos, separados para kits e para ingressos (usuário, 04/12/2026):** o administrador liga ou desliga Pix, Cartão de crédito e Boleto separadamente para a venda de kits e para a venda de ingressos; pelo menos um ativo em cada. O checkout do kit e o do ingresso só mostram os meios ativos de cada venda. Todos usam o mesmo banco e a mesma credencial; parcelas e "sem juros até" do cartão valem para os dois.
- **Pix:** cobrança Pix dinâmica no banco único, com a chave Pix da conta; o banco avisa o pagamento na hora (HU-121). O QR expira junto com a reserva (HU-112).
- **Cartão de crédito:** só por **link de pagamento do C6** (checkout hospedado); o cartão não passa pelo Gestão de Shows. **Parcelas no máximo** de **1 a 12** (padrão 12) e **sem juros até** de **0 a 12**, nunca acima do máximo (padrão 6). 0 = todas as parcelas com acréscimo pago pelo comprador; igual ao máximo = todas sem juros, taxa do C6 absorvida pela produtora. A tela mostra a grade 1x a 12x com "sem juros", "com acréscimo" ou "—".
- **Boleto:** registrado pela API do banco único, com o convênio e a carteira da conta (sem escolha de banco própria); vencimento (padrão 1 dia útil) e aceitar até X dias antes do evento (padrão 7). Ver HU-057.
- **Quem paga (usuário, 03/12/2026):** sem juros, a produtora paga a taxa; com juros, o cliente paga. Exemplo do usuário, ingresso de R$ 100,00 (taxas ilustrativas): **6x sem juros** → o cliente paga 6 × R$ 16,67 (R$ 100,00) e a produtora recebe cerca de R$ 90,00 (desconta a taxa do C6); **10x com juros** → o cliente paga 10 × R$ 12,00 (R$ 120,00) e a produtora recebe R$ 100,00. O acréscimo é calculado para a produtora receber o valor cheio do pedido.
- **Juros do cartão (decisão do usuário, 03/12/2026: "com juros, na configuração o ADM informa o % cobrado e na venda faz o cálculo"; modelo igual ao contrato do C6):** o link do C6 sai **sempre** com `juros_por` = `loja` (BY_SELLER), `parcelas` = N escolhido na tela de compra e `parcelas_fixas` = sim. Não usamos `emissor` (BY_ISSUER): a taxa do emissor não é publicada nem volta pela API, e o comprador não veria o acréscimo antes de pagar.
  - Até o "sem juros até": o link vai com o valor do pedido, sem acréscimo (a produtora absorve a taxa do C6).
  - Acima dele: o Gestão de Shows soma o acréscimo calculado com as taxas do contrato, para a produtora receber o valor cheio do pedido depois da taxa: taxa(N) = taxa base + adicional por parcela × N; total(N) = (valor do pedido + tarifa por venda) ÷ (1 − taxa(N)); parcela = total ÷ N, arredondada em centavos, com ajuste na última.
  - **Campos do contrato (S02 · Cartão):** Taxa base do crédito parcelado (%) — padrão 2,79; Adicional por parcela (%) — padrão 1,29; Tarifa por venda (R$) — padrão 0,35, com "Repassar a tarifa ao comprador" (padrão ligado; desligado, a produtora paga a tarifa). Texto da tela: "copie os valores do seu contrato com o C6; os padrões são os 'a partir de' publicados pelo banco". Validação: números de 0 a 100 (vírgula para decimais) e taxa da maior parcela abaixo de 100%.
  - A tela mostra a tabela calculada para um exemplo de R$ 80,00 (Inteira), de ("sem juros até" + 1)x ao máximo. Com os padrões: 7x → taxa 11,82% → total R$ 91,12 (+13,90%) → 7 × R$ 13,02 (última R$ 13,00); 8x → 13,11% → R$ 92,47; 9x → 14,40% → R$ 93,87; 10x → 15,69% → R$ 95,30; 11x → 16,98% → R$ 96,78; 12x → taxa 18,27% → total R$ 98,31 (+22,89%) → 12 × R$ 8,19 (última R$ 8,22).
  - **Referências (fontes públicas do C6; valores "a partir de", variam por contrato):** [Link de pagamento C6](https://www.c6bank.com.br/link-de-pagamento/) — Pix, débito, crédito à vista e parcelado em até 12x; crédito parcelado a partir de 2,79% + 1,29% por parcela (recebimento em D+14) e tarifa de R$ 0,35 por operação. [Blog C6 · link de pagamento](https://www.c6bank.com.br/blog/link-de-pagamento) — quem gera o link escolhe parcelas e juros; sem juros ao comprador, a taxa fica com o vendedor.
- **Taxas do banco fora do produto (usuário, 04/12/2026):** o sistema registra o valor pago pelo comprador. Taxas e descontos do banco vêm do extrato do banco; o produto não calcula o líquido nem as parcelas futuras do cartão. **A testar no sandbox do C6:** link com `parcelas_fixas` e `juros_por=loja` em 1x e em N > 1.
- Situação da conta: Não configurada · Configurada, não testada · Conectada · Com erro.
```gherkin
Dado a conta de recebimento preenchida
Quando o administrador clica em "Testar conexão"
Então o sistema cria uma cobrança Pix de teste de R$ 0,01 pela Cobranca-API e a cancela em seguida
E a situação passa a "Conectada" com data e hora do teste

Dado a conta de recebimento em situação diferente de "Conectada"
Quando alguém tenta abrir a venda de kits ou a venda de ingressos pagos
Então a abertura é bloqueada com o link "Configurar conta de recebimento"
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

| Pode… | Administrador | Produtor | Financeiro | Portaria |
|---|:-:|:-:|:-:|:-:|
| Configurações, conta de recebimento, equipe | ✓ | | | |
| Cadastros (locais, tipos de entrada, políticas, modelos) | ✓ | ✓ | | |
| Criar, editar, publicar, adiar e cancelar evento | ✓ | ✓ | | |
| Cupons e kits | ✓ | ✓ | | |
| Participantes e cortesias | ✓ | ✓ | ver | |
| Financeiro, reembolsos e conciliação | ✓ | ver | ✓ | |
| Relatórios e exportação de dados pessoais | ✓ | ✓ | ✓ | |
| Check-in | ✓ | ✓ | | ✓ |
| Auditoria | ✓ | | ver | |

- O perfil **Marketing** sai do MVP (usuário, 04/12/2026): cupons e kits ficam com o Administrador e o Produtor. As HUs escritas "como marketing" valem para quem tem esses perfis; um perfil Marketing próprio fica para depois.

- Qualquer perfil pode ser restrito a eventos específicos; Portaria vê só os eventos atribuídos e só o check-in.
- **Responsável pela portaria:** é o Administrador ou o Produtor do evento; não há perfil próprio de supervisor no MVP (usuário, 04/12/2026). No check-in, o menu dele tem **Visão geral**, **Equipe**, **Ocorrências** e o atalho **Testar leitor**; o do operador (perfil Portaria) tem só **Ler QR** e **Buscar ingresso**.
- Mudança de perfil vale no próximo clique (sem precisar sair) e fica na auditoria.

### HU-006 — Autenticação em dois fatores · S · NV
**Como** produtor, **quero** ativar 2FA (TOTP), **para** proteger o acesso ao financeiro.

---

## EP02 — Gestão de Eventos

### HU-010 — Criar evento · M · SY/OD
**Como** produtor, **quero** criar um evento com nome, descrição rica, categoria, imagens (carrossel), classificação etária, local e sessões (data e horários), **para** divulgá-lo e vender ingressos.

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
- Imagens do evento: várias imagens formam o carrossel da página do comprador; a 1ª é a capa (HU-145). Para publicar, ao menos 1 imagem.
- Datas e horários ficam nas sessões (HU-015): o término, quando informado, é posterior ao início.
- Fuso horário do evento definido explicitamente (padrão America/Sao_Paulo).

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
- **Publicar não exige ingresso** (decisão do usuário, 04/12/2026): a venda de kits vem antes da venda de ingressos, então o evento pode ser publicado e vender kits sem ingresso cadastrado. Para publicar: nome e categoria, ao menos 1 imagem, local e ao menos 1 sessão válida. Para abrir a venda de kits: ao menos 1 kit e a conta de recebimento configurada e testada (HU-007). Para abrir a venda de ingressos: ao menos 1 ingresso ativo, nenhum kit com desconto a definir (HU-162) e, se houver ingresso pago, a conta de recebimento.
- Publicar a página e abrir as vendas são controles separados (como no Odoo: publicar no site é um controle próprio). Publicado com as duas vendas fechadas, o evento mostra só as informações e "Vendas em breve" (ou a data da próxima abertura, se agendada, HU-181).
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

<!-- telas -->
**Tela no protótipo:** T03 Assistente ⓶ Data e local

<a href="../assets/telas/T03-erro.png"><img src="../assets/telas/T03-erro.png" alt="T03 · Capacidade por sessão acima do local" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Cada sessão só muda data e hora; o resto é igual** (usuário, 04/12/2026): capacidade por sessão, ingresso, preços, Meia e lotes são do evento e valem para todas as sessões. O estoque é independente: cada sessão vende até a capacidade.
- **Limites combinados** (referência: Odoo 20, "Múltiplos horários"): a capacidade da sessão é o limite geral; o máximo de Meias (HU-032) e as quantidades por lote valem dentro dele. A venda para no primeiro limite atingido. O máximo de Meias não reserva lugares para a Meia.
- O comprador escolhe primeiro a sessão, com a disponibilidade de cada uma, e depois Inteira ou Meia (como no Odoo).
- No assistente (T03), cada sessão tem **data\***, **horário de início\***, horário de término (opcional) e abertura dos portões (opcional). A **capacidade por sessão\*** é um campo único do evento (padrão: capacidade do local; não pode passar dela). Botões: `+ Adicionar sessão`, `Duplicar` e `Remover` (some quando há uma só sessão).
- Validação no campo: a data precisa estar no futuro e não pode haver duas sessões com a mesma data e horário de início.
- Capacidade acima da do local: o campo fica vermelho com "Capacidade X acima do limite do local (600 lugares em …). Reduza para até 600." e o checklist (HU-143) aponta o campo. Abaixo dele aparece "Limite do local: 600 lugares (usado como padrão)".
```gherkin
Esquema do Cenário: Sessões do evento no assistente
  Dado o local "UNIFEMM — Auditório principal" com 600 lugares
  Quando cadastro a sessão de "<data>" às "<inicio>" com capacidade "<capacidade>"
  Então vejo "<resultado>"

  Exemplos:
    | data       | inicio | capacidade | resultado                                   |
    | 19/12/2026 | 16:30  | 600        | sessão válida                               |
    | 20/12/2026 | 16:30  |            | sessão válida com 600 (capacidade do local) |
    | 19/12/2026 | 16:30  | 600        | erro: mesma data e horário da Sessão 1      |
    | 20/12/2026 | 20:00  | 700        | erro: capacidade maior que a do local (600) |
```
- Cada sessão tem o mesmo ingresso do espetáculo (Inteira e Meia, em qualquer lugar) e capacidade própria (ex.: 600 no UNIFEMM); vender numa sessão não afeta a outra.
- O kit é **do evento** (decisão da Expressar, 03/12/2026): o cupom vale para qualquer sessão, e o comprador escolhe a sessão na tela de compra, onde inclui o cupom.
- Não há reserva de lugares para kits. O painel informa quando os cupons ainda não usados passam da capacidade livre de uma das sessões, só como informação.
- **Alterações depois de vendas (usuário, 04/12/2026):** trocar o local, reduzir a capacidade ou mudar a data de uma sessão com vendas mostra um aviso ao salvar. Se a nova capacidade for menor que os ingressos já comprados na sessão, o aviso é **importante** (em destaque) e diz quantos ingressos excedem. O sistema não remaneja nem reembolsa sozinho: o administrador trata fora do sistema.
```gherkin
Cenário: Reduzir a capacidade abaixo dos ingressos comprados
  Dado a sessão de 19/12/2026 com 600 lugares e 412 ingressos comprados
  Quando o administrador muda a capacidade para 400 e salva
  Então a tela mostra o aviso importante "12 ingressos já comprados excedem a nova capacidade"
  E nenhum ingresso é remanejado ou reembolsado pelo sistema
```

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
- Pergunta pode ser vinculada a tipos de entrada específicos.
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
- Ao salvar a nova data, vale o aviso de alterações depois de vendas (HU-015). O sistema não remaneja nem reembolsa sozinho; o administrador trata os casos fora do sistema.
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
- Reembolso integral de todos os pedidos de ingresso pagos, incluindo a taxa de conveniência, se tiver sido cobrada. Kit: reembolso só se nenhum uso dos cupons foi feito, como na HU-082 (decisão de 04/12/2026). Devolução: Pix devolvido pela Cobranca-API; cartão pela fila de reembolsos (HU-082).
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
- Etapas: **1. Básico** (nome, categoria, imagens do carrossel) → **2. Data e local** (local escolhido ou cadastrado ali mesmo, com capacidade; várias sessões) → **3. Ingresso** (lista e formulário do ingresso do espetáculo, Inteira e Meia, em qualquer lugar; resumo por sessão) → **4. Revisar e publicar** (resumo, checklist, cupom opcional com "Vale para").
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

<a href="../assets/telas/T01-falha.png"><img src="../assets/telas/T01-falha.png" alt="T01 · Rascunhos com etapa, último salvamento e falha ao salvar" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
```gherkin
Dado que preenchi a etapa "Básico" do assistente
Quando fecho o navegador e volto depois
Então encontro o evento em "Rascunho" na minha lista
E ao abri-lo continuo da última etapa preenchida
```
- Salva a cada alteração (com debounce de alguns segundos) e exibe "Salvo às HH:MM".
- Se o salvamento falhar, mostra "Não foi possível salvar" com o botão `Tentar novamente` e mantém o que foi digitado na tela.
- A lista "Meus eventos" (T01) mostra os rascunhos com a etapa em que pararam, a hora do último salvamento e o botão `Continuar rascunho`. Pode haver mais de um rascunho ao mesmo tempo.

### HU-142 — Pré-visualização da página do evento · M · SY
**Como** produtor, **quero** ver a página do evento exatamente como o comprador verá (desktop e celular), **para** conferir antes de publicar.

<!-- telas -->
**Tela no protótipo:** T06 Pré-visualização

<a href="../assets/telas/T06.png"><img src="../assets/telas/T06.png" alt="T06 · Pré-visualização" width="720"></a>

<a href="../assets/telas/T06-celular.png"><img src="../assets/telas/T06-celular.png" alt="T06 · Pré-visualização no celular" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Botão "Pré-visualizar" disponível em qualquer etapa.
- A prévia tem um aviso fixo "Pré-visualização — não publicado" e não permite compra.
- O topo da página mostra o **carrossel** com as imagens na ordem definida no Básico (capa primeiro), com setas, pontos e troca automática opcional; os preços mostram o cupom de lançamento só no tipo em que ele vale (HU-130).
- Link de prévia compartilhável com a equipe (só para usuários da equipe).
- Alternância **Computador / Celular** na prévia; no modo celular a página aparece numa moldura de 390 px.
- A prévia mostra o estado das vendas ("Vendas em breve", "Kits à venda de … a …", "Ingressos a partir de …") e a lista de sessões com a disponibilidade, antes da escolha entre Inteira e Meia.

### HU-143 — Checklist de publicação · M · NV
**Como** produtor, **quero** ver uma lista do que falta para publicar, **para** resolver tudo de uma vez.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar

<a href="../assets/telas/T05.png"><img src="../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../assets/telas/T05-sem-ingresso.png"><img src="../assets/telas/T05-sem-ingresso.png" alt="T05 · Checklist sem ingresso cadastrado (publica e vende kits)" width="720"></a>

<a href="../assets/telas/T05-pendente.png"><img src="../assets/telas/T05-pendente.png" alt="T05 · Checklist com pendências e botão de correção direta" width="720"></a>

<a href="../assets/telas/T02-corrigir.png"><img src="../assets/telas/T02-corrigir.png" alt="T02 · Corrigindo a partir da revisão (erro no campo e "Voltar à revisão")" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Itens obrigatórios em dois grupos, com link direto para corrigir (usuário, 04/12/2026):
  - **Para publicar** (bloqueiam a publicação): nome e categoria, ao menos 1 imagem, sessões e local.
  - **Para abrir as vendas** (não bloqueiam a publicação): conta de recebimento configurada e testada, ao menos 1 kit, ao menos 1 ingresso e nenhum kit com desconto a definir. Sem kit, a venda de kits fica fechada; sem ingresso ou com desconto a definir, a venda de ingressos fica fechada (HU-012, HU-162, HU-181).
- O checklist é calculado com os dados preenchidos e o servidor revalida tudo ao publicar e ao abrir cada venda.
- Itens recomendados (ex.: "Adicione uma descrição com mais de 200 caracteres", "Configure a política de cancelamento") não bloqueiam a publicação.
- O botão "Publicar" fica desabilitado enquanto houver item que bloqueia a publicação, com o motivo exibido.
- Cada pendência diz o que falta em texto (ex.: "Nome do evento: falta preencher", "Sessões: Sessão 2 acima da capacidade do local") e tem um botão de correção ("Corrigir em Básico", "Corrigir em Data e local"). O botão abre a etapa com o campo marcado em vermelho e a mensagem de erro, e mostra a faixa "Corrigindo a partir da revisão" com o botão `Voltar à revisão`, que volta direto ao ⓸ sem passar pelas etapas do meio (matriz de UX, 04/12/2026).

### HU-144 — Criação rápida de ingressos e lotes · M · SY/NV
**Como** produtor, **quero** gerar ingressos e lotes com poucos cliques, **para** não configurar cada um manualmente.

<!-- telas -->
**Tela no protótipo:** T04 Assistente ⓷ Ingressos

<a href="../assets/telas/T04.png"><img src="../assets/telas/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../assets/telas/T04-lista.png"><img src="../assets/telas/T04-lista.png" alt="T04-lista · Ingressos do evento (lista)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Modelos prontos: "Gratuito", "Inteira + Meia", "Só inteira" e "Lotes progressivos". O modelo **preenche o formulário do ingresso** (HU-030); o produtor revisa e clica em `Salvar ingresso`.
- Num ingresso pago, a meia-entrada vem ligada por padrão (50% da inteira; máximo de Meias vazio, sem limite — ver HU-032).
- Gerador de lotes (usuário, 04/12/2026): informo nº de lotes, quantidade por lote, preço inicial, aumento entre lotes (% ou R$), arredondamento, virada (ao esgotar, por data ou o que vier primeiro) e se substitui ou acrescenta aos lotes existentes. O sistema mostra a prévia calculada; ao confirmar, preenche os lotes no formulário.
- O gerador bloqueia a confirmação se a soma dos lotes passar da capacidade da sessão.
- Ingressos podem ser reordenados por arrastar e soltar e duplicados.

### HU-145 — Imagens do evento (carrossel) e capa · M · NV
**Como** produtor, **quero** enviar várias imagens do evento, ordená-las e escolher a capa, **para** que o comprador veja um carrossel na página do evento.

> Promovida a **M** em 04/12/2026 (usuário: "Incluir na V1"): entra no MVP (Release 1).

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico

<a href="../assets/telas/T02.png"><img src="../assets/telas/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Até 10 imagens, JPG/PNG/WebP, até 5 MB cada, mínimo 1200×600; arrastar e soltar ou selecionar vários arquivos.
- Arquivo recusado aparece na lista com o motivo (ex.: "8,4 MB, acima de 5 MB") e os botões `Enviar outra versão` e `Descartar`; as outras imagens continuam enviadas.
- Reordenar (arrastar ou setas ↑ ↓), excluir e **definir como capa**: a capa é a 1ª do carrossel e a imagem da vitrine e do compartilhamento em redes sociais.
- Texto alternativo por imagem (acessibilidade); imagem sem texto alternativo gera aviso e item recomendado no checklist (HU-143).
- Prévia do carrossel como o comprador vê (setas, pontos, troca automática opcional).
- Recorte com proporção fixa e compressão automática para web.

### HU-146 — Criação de evento pelo celular · S · NV
**Como** produtor, **quero** criar e publicar um evento pelo celular, **para** não depender do computador.

**Critérios de aceite**
- Todo o assistente (HU-140) funciona em telas a partir de 360 px de largura.

### HU-147 — Agendar publicação e abertura de vendas · M · SY
**Como** produtor, **quero** agendar data/hora para publicar o evento e para abrir as vendas, **para** coordenar com a divulgação.

> Promovida a **M** em 03/12/2026: a Expressar agenda a abertura e o fechamento da venda de kits e da venda de ingressos (HU-181).

**Critérios de aceite**
- Evento pode ser publicado com vendas fechadas, mostrando a data de abertura (ex.: "Ingressos a partir de DD/MM às HH:MM", HU-181).
- Publicação e abertura acontecem automaticamente na hora agendada, com notificação ao produtor.
- Sugestão de datas no assistente (padrão da Expressar, 04/12/2026), editável: venda de kits abre 90 dias antes da 1ª sessão e fica 30 dias aberta; venda de ingressos abre 30 a 40 dias antes e vai até o início de cada sessão. Exemplo 2026: kits de 20/09 a 20/10; ingressos a partir de 10/11 às 10:00.
- Um fechamento manual tem prioridade sobre o agendamento até alguém abrir de novo ou mudar o modo (HU-181). Se a data de abertura chegar antes de o evento ser publicado, a venda só abre quando o evento for publicado.

---

## EP03 — Local do evento

> Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.

### HU-020 — Cadastro de locais · M · SY
**Como** produtor, **quero** cadastrar locais reutilizáveis, **para** não redigitar a cada evento.

<!-- telas -->
**Tela no protótipo:** A01 Locais · T03 Assistente ⓶ Data e local

<a href="../assets/telas/A01.png"><img src="../assets/telas/A01.png" alt="A01 · Locais" width="720"></a>

<a href="../assets/telas/A01-editar.png"><img src="../assets/telas/A01-editar.png" alt="A01 · Cadastro completo do local" width="720"></a>

<a href="../assets/telas/T03.png"><img src="../assets/telas/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A01 Locais

<a href="../assets/telas/adm/A01.png"><img src="../assets/telas/adm/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Cadastro completo** (usuário, 04/12/2026). Campos: nome\*, CEP\* (preenche endereço), endereço, número, complemento, bairro, cidade/UF, fuso horário (padrão America/Sao_Paulo), capacidade máxima\* (alvará), acessibilidade (rampa, banheiro adaptado), estacionamento, observações para o comprador e foto.
- O local não tem mapa nem setores. A capacidade de cada sessão do evento não passa da capacidade máxima do local.
- O local também pode ser cadastrado **pelo assistente** (T03, `+ Cadastrar novo local`, em linha): nome\*, endereço\*, cidade/UF\* e **capacidade\*** (número inteiro positivo). Ao salvar, o local entra em Cadastros › Locais e fica escolhido para o evento; os demais campos podem ser completados depois em A01.
- Mudar o local depois não muda eventos já criados.
- Trocar o local de um evento com vendas, ou usar um local com capacidade menor, mostra o aviso de alterações depois de vendas (HU-015).
- Mapa de localização (geolocalização) na página do evento.
- Local em uso por evento não é excluído, só inativado (HU-177).
- A lista permite buscar por nome e cidade. Ao salvar, validar endereço, fuso e capacidade inteira positiva. Ao inativá-lo, manter os eventos vinculados consultáveis.

---

## EP04 — Ingressos e Lotes

### HU-030 — Tipos de ingresso · M · SY/OD
**Como** produtor, **quero** criar os ingressos do evento a partir dos **tipos de entrada** (HU-171: inteira, meia…), com preço, quantidade, mín./máx. por pedido e período de venda, **para** oferecer as opções certas.

> MVP (03/12/2026): cada sessão tem **1 ingresso do espetáculo**, sem setor e sem lugar marcado (o público senta em qualquer lugar), vendido como **Inteira** ou **Meia-entrada** (ex.: R$ 80,00 e R$ 40,00). Todos os tipos consomem a capacidade da sessão.

<!-- telas -->
**Tela no protótipo:** T04-lista Ingressos do evento (lista)

<a href="../assets/telas/T04-lista.png"><img src="../assets/telas/T04-lista.png" alt="T04-lista · Ingressos do evento (lista)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Ingresso pode ser pago ou gratuito.
- No assistente (T04) há uma **lista de ingressos** e o botão `+ Novo ingresso`, que abre o formulário em linha: nome\*, descrição curta, **preço da inteira\***, meia-entrada (HU-032), **quantidade por sessão\*** (não passa da capacidade da sessão), limite por pedido (padrão 6), período de vendas (segue a abertura da venda de ingressos, HU-181, ou datas próprias), lotes (lote único ou vários, HU-031) e visível/oculto.
- Cada ingresso da lista pode ser editado, duplicado ou excluído (só enquanto não houver vendas). Um resumo por sessão mostra capacidade, ingressos à venda e meias.
- Fora do período de venda, o ingresso aparece como "Em breve" ou "Vendas encerradas".
- Ao esgotar, exibe "Esgotado".

### HU-031 — Lotes com virada automática · M · SY
**Como** produtor, **quero** configurar lotes (1º, 2º, 3º…) com preço, quantidade e data limite, **para** aumentar o preço conforme a demanda.

**Critérios de aceite**
```gherkin
Dado um ingresso com 1º lote de 100 unidades até 30/11 e 2º lote a partir daí
Quando a 100ª unidade do 1º lote é vendida OU chega 30/11 (o que ocorrer primeiro)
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
- A meia-entrada é **configurável por evento** (usuário, 03/12/2026): o administrador escolhe se o ingresso tem meia, quais tipos de meia valem (HU-171), a regra de preço e a quantidade.
- No assistente, a meia é configurada **no formulário do ingresso** (T04): liga/desliga, tipos de meia aceitos (ex.: estudante, idoso, PCD e acompanhante, ID Jovem), regra de preço e meias por sessão.
- Regra de preço configurável: percentual da inteira (padrão 50%, calculado automaticamente) ou valor fixo.
- Máximo de Meias por sessão configurável. O campo começa **vazio** (sem limite) (usuário, 04/12/2026). Se o máximo informado ficar abaixo de 40% dos ingressos disponíveis (Lei 12.933/2013), o sistema só alerta, sem bloquear; o 40% nunca é valor padrão.
- Os grupos com direito e os documentos aceitos vêm do cadastro de tipos de entrada (HU-171) e aparecem na página do evento.
- No check-in o operador é alertado a conferir o documento (HU-074).

### HU-034 — Ingresso oculto / com código · S · SY
**Como** produtor, **quero** criar ingressos visíveis apenas com código ou link específico, **para** vendas exclusivas (fã-clube, pré-venda de clientes).

### HU-035 — Cortesias · M · SY/OD
**Como** produtor, **quero** dar cortesias a convidados, **para** convidar pessoas sem cobrar.

> Decisão do usuário (04/12/2026): **cortesia é feita via cupom ou via kit**. Não existe um ingresso de cortesia separado.

<!-- telas -->
**Tela no protótipo:** E03 Cortesias

<a href="../assets/telas/E03.png"><img src="../assets/telas/E03.png" alt="E03 · Cortesias" width="720"></a>

<a href="../assets/telas/E03-kit.png"><img src="../assets/telas/E03-kit.png" alt="E03 · Cortesia via kit sem cobrança" width="720"></a>

<a href="../assets/telas/C01-cortesia.png"><img src="../assets/telas/C01-cortesia.png" alt="C01 · Cupons de cortesia na lista de Cupons" width="720"></a>

<a href="../assets/telas/K01-emitir.png"><img src="../assets/telas/K01-emitir.png" alt="K01 · Emitir kit sem cobrança para a conta do comprador" width="720"></a>

<a href="../assets/telas/K01-emitir-sem-conta.png"><img src="../assets/telas/K01-emitir-sem-conta.png" alt="K01 · E-mail sem conta de comprador" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E03 Cortesias

<a href="../assets/telas/adm/E03.png"><img src="../assets/telas/adm/E03.png" alt="E03 · Cortesias (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Via cupom:** a cortesia é um cupom de 100%, de uso único e nominal (nome, e-mail), na Inteira, válido em qualquer sessão. O convidado recebe o cupom por e-mail, entra com a conta de comprador (HU-001) e compra o ingresso por R$ 0,00 na tela de compra normal. O cupom de cortesia aparece também na lista de Cupons (C01), com o tipo "Cortesia", onde pode ser pausado ou cancelado. Todos os cupons de cortesia do evento aparecem, inclusive os já usados (usuário, 04/12/2026).
- Situação do cupom de cortesia: **Enviado** (aguardando a compra do convidado), **Usado**, **Pausado**, **Cancelado** ou **Expirado** (usuário, 04/12/2026).
- **Via kit:** o administrador emite um kit sem cobrança (R$ 0,00) para a **conta de comprador** do titular, buscada pelo e-mail; sem conta, não emite e pede que a pessoa crie a conta no site (usuário, 04/12/2026). O kit emitido usa 1 kit do estoque do kit, **conta como kit vendido** (venda é venda, independente do preço; entra com R$ 0,00 no valor pago) e fica na auditoria (usuário, 04/12/2026). Os cupons seguem as regras do kit (HU-160 a HU-165).
- A cortesia não reserva lugar: o ingresso só ocupa a capacidade da sessão quando o convidado compra com o cupom.
- Não há limite separado de cortesias; o limite é a quantidade de cupons emitidos.
- O cupom de cortesia pode ser cancelado enquanto não for usado. Cupom não usado até o fim das vendas expira.
- Relatório e lista de participantes marcam a origem "Cortesia" (cupom de cortesia ou kit emitido sem cobrança); não gera receita.

### HU-037 — Ingresso nominal obrigatório · S · SY
**Como** produtor, **quero** exigir nome e e-mail de cada participante, **para** controle de acesso e segurança.

> No MVP o nome e o e-mail já são pedidos por ingresso (HU-051); o CPF fica vinculado ao do comprador (usuário, 04/12/2026).

### HU-038 — Lista de espera · C · OD
**Como** comprador, **quero** entrar em uma lista de espera quando o ingresso esgotar, **para** ser avisado se houver liberação.

### HU-039 — Pacotes multi-sessão (passaporte) · C · NV
**Como** produtor, **quero** vender passaportes que dão acesso a várias sessões, **para** festivais de vários dias.

---

## EP05 — Vitrine e Descoberta

### HU-040 — Página inicial / vitrine · M · SY
**Como** visitante, **quero** ver eventos em destaque, próximos e por categoria, **para** descobrir shows.

<!-- telas -->
**Tela no protótipo:** B01 Eventos

<a href="../assets/telas/B01.png"><img src="../assets/telas/B01.png" alt="B01 · Eventos (comprador logado)" width="720"></a>

<a href="../assets/telas/B01-deslogado.png"><img src="../assets/telas/B01-deslogado.png" alt="B01 · Eventos para visitante" width="720"></a>

<a href="../assets/telas/B01-conta.png"><img src="../assets/telas/B01-conta.png" alt="B01 · Menu da conta" width="720"></a>

<!-- /telas -->

**Critérios de aceite** (usuário, 04/12/2026)
- A página inicial do comprador abre em **Eventos**, com a lista pública disponível antes do login. Selecionar um evento abre sua página com sessões, ingressos e kits conforme a disponibilidade das vendas.
- A lista mostra os eventos publicados, os próximos primeiro, com imagem de capa, nome, datas das sessões, local e o estado das vendas em texto ("Kits à venda", "Ingressos à venda", "Em breve").
- O cabeçalho para visitantes oferece **Eventos** e **Entrar**. Depois do login, a navegação principal oferece **Eventos**, **Meus kits** e **Meus ingressos**. Perfil e **Sair** ficam no menu da conta. A área do comprador usa essa navegação também no celular. O comprador não vê nenhuma tela da administração.
- Ao entrar a partir de uma compra, retornar ao fluxo iniciado, mantendo o evento, a oferta e o cupom quando aplicável. Ao entrar pela vitrine, retornar à lista de eventos.

### HU-041 — Busca e filtros · M · SY
**Como** visitante, **quero** buscar por nome/artista e filtrar por cidade, data, categoria e preço, **para** encontrar o evento desejado.

**Critérios de aceite**
- Busca tolerante a acentos e maiúsculas/minúsculas.
- Resultados mostram só eventos publicados, públicos e com data futura.

### HU-042 — Página do evento · M · SY
**Como** visitante, **quero** ver na página do evento descrição, data, local com endereço e localização, ingressos disponíveis com preços, classificação, políticas e produtor, **para** decidir a compra.

**Critérios de aceite**
- Exibir preço com e sem taxa de conveniência, se houver, de forma transparente.
- Metadados Open Graph para compartilhamento em redes sociais.
- Página responsiva e com tempo de carregamento < 2,5 s (LCP) em 4G.
- Mostra o estado de cada venda em texto ("Kits à venda até DD/MM", "Ingressos a partir de DD/MM às HH:MM", "Vendas encerradas") (HU-181), a seção "Kits e pacotes" (HU-168) e as sessões com a disponibilidade, antes da escolha entre Inteira e Meia (HU-015).
- Um link com cupom (`?cupom=`) abre esta página com o cupom guardado; se a venda de ingressos ainda não abriu, mostra quando abre (revisão do comprador, 04/12/2026).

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

<a href="../assets/telas/K06-participantes.png"><img src="../assets/telas/K06-participantes.png" alt="K06 · Lugares reservados com contador" width="720"></a>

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
- O checkout começa quando o comprador **logado** sai da etapa Ingressos ("Continuar com N ingressos", HU-165). O carrinho do visitante e o carrinho gravado não reservam lugar; o resumo avisa "Os lugares só ficam reservados ao continuar, por 5 min" (usuário, 04/12/2026).
- Ao voltar a um carrinho gravado, a disponibilidade e os preços são conferidos de novo; ingresso que esgotou é indicado antes de continuar.

### HU-051 — Dados dos participantes · M · SY/OD
**Como** comprador, **quero** informar os dados de cada participante e responder às perguntas do evento, **para** emitir ingressos nominais.

<!-- telas -->
**Tela no protótipo:** K06 Compra de ingressos

<a href="../assets/telas/K06-participantes.png"><img src="../assets/telas/K06-participantes.png" alt="K06 · Etapa 2: nome e e-mail de cada ingresso" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- O comprador está logado (HU-001). Opção "usar meus dados" para o primeiro ingresso, com os dados da conta.
- Para cada ingresso, pedir **nome e e-mail** do participante. O CPF não é pedido: o ingresso fica vinculado ao CPF do comprador (HU-001) (usuário, 04/12/2026).
- Validação do e-mail por participante; cada participante recebe o próprio ingresso (HU-056).

### HU-052 — Aplicar cupom · M · SY
**Como** comprador, **quero** aplicar um cupom de desconto no checkout, **para** pagar menos.

**Critérios de aceite**
- Mensagem clara para cupom inválido, expirado ou esgotado.
- Desconto aplicado apenas aos ingressos elegíveis; não incide sobre a taxa de conveniência, se houver.
- Cupom de kit com outro cupom, ou na Meia: "Cupom não disponível para esta compra" (HU-164).

### HU-053 — Pagamento via PIX · M · NV
**Como** comprador, **quero** pagar com PIX (QR Code e copia-e-cola), **para** ter confirmação imediata.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../assets/telas/S02.png"><img src="../assets/telas/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<a href="../assets/telas/K06-pagamento.png"><img src="../assets/telas/K06-pagamento.png" alt="K06 · Etapa 3: pagamento com Pix" width="720"></a>

<a href="../assets/telas/K06-pix.png"><img src="../assets/telas/K06-pix.png" alt="K06 · Aguardando pagamento: QR Code e vencimento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S02 Conta de recebimento

<a href="../assets/telas/adm/S02.png"><img src="../assets/telas/adm/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Cobrança Pix dinâmica pela API do banco único da conta de recebimento (caminho On), com a chave Pix da conta (HU-007); a confirmação chega sozinha pelo aviso de pagamento da Cobranca-API (HU-121). Não há Pix com QR estático.
- QR Code expira junto com a reserva.
- Tela do Pix: "Aguardando pagamento", QR Code, **Copiar código Pix**, valor e horário de vencimento. Confirmado o pagamento, muda sozinha para **Compra confirmada** com **Ver meus ingressos** (usuário, 04/12/2026).
- **Taxa do Pix (pesquisado em 03/12/2026):** no C6 o Pix é gratuito para conta PJ, inclusive no link de pagamento (recebimento na hora); a tarifa de R$ 0,35 por operação vale só para cartão. Fontes: [Link de Pagamento C6](https://www.c6bank.com.br/link-de-pagamento), [Pix gratuito para PJ](https://www.c6bank.com.br/blog/cliente-pj-do-c6-bank-tem-pix-gratuito-e-ilimitado). Conferir na tabela de tarifas do contrato da produtora; se houver tarifa, ela fica com a produtora (sem acréscimo ao comprador).
- Ingresso emitido automaticamente após a confirmação (HU-056).

### HU-054 — Pagamento com cartão de crédito · M · SY
**Como** comprador, **quero** pagar com cartão em até 12x, **para** caber no meu orçamento.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento · K07 Compra com cartão parcelado

<a href="../assets/telas/S02.png"><img src="../assets/telas/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<a href="../assets/telas/K07.png"><img src="../assets/telas/K07.png" alt="K07 · Compra com cartão parcelado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): S02 Conta de recebimento

<a href="../assets/telas/adm/S02.png"><img src="../assets/telas/adm/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só aparece se o cartão estiver ativo na conta de recebimento para a venda em curso, kit ou ingresso (HU-007), o que exige o banco único no **C6 Bank** (cartão só por link de pagamento do C6).
- O comprador escolhe as parcelas no checkout, de 1x até o máximo configurado (1 a 12), vendo quais são sem juros (até o "sem juros até", de 0 a 12; padrão 1x a 6x) e quais têm acréscimo (padrão 7x a 12x). Com "sem juros até" 0, todas têm acréscimo.
- Antes de pagar, para cada N o comprador vê o valor da parcela, o acréscimo e o total (CDC): "6× de R$ 13,33 sem juros" ou "7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)" para um pedido de R$ 80,00, calculado com as taxas do contrato (HU-007). O botão de pagar mostra o total com acréscimo.
- O pagamento é feito no **link do banco (C6)** gerado pela Cobranca-API, sempre com `juros_por` = `loja` e `parcelas_fixas` = N escolhido; acima do "sem juros até", o valor do link já inclui o acréscimo calculado. Por isso a parcela é escolhida antes, na tela de compra (ver HU-007). O comprador volta ao site por uma página de retorno.
- Dados do cartão nunca passam pelo Gestão de Shows.
- O link é cancelado quando a reserva expira (HU-050); a confirmação vem pelo aviso de pagamento da Cobranca-API (HU-121).

### HU-055 — Taxa de conveniência (opcional) · M · SY
**Como** produtor, **quero** escolher se cobro uma taxa de conveniência do comprador, **para** cobrir custos de venda online. Como não há repasse, a taxa, se cobrada, é receita da própria produtora.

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

<!-- telas -->
**Tela no protótipo:** B09 Ingresso para entrada

<a href="../assets/telas/B09.png"><img src="../assets/telas/B09.png" alt="B09 · Ingresso para entrada (1 de 3)" width="720"></a>

<a href="../assets/telas/B09-meia.png"><img src="../assets/telas/B09-meia.png" alt="B09 · Ingresso de Meia com aviso do documento" width="720"></a>

<a href="../assets/telas/B09-usado.png"><img src="../assets/telas/B09-usado.png" alt="B09 · Ingresso usado" width="720"></a>

<a href="../assets/telas/B09-cancelado.png"><img src="../assets/telas/B09-cancelado.png" alt="B09 · Ingresso cancelado, sem QR Code" width="720"></a>

<a href="../assets/telas/B09-offline.png"><img src="../assets/telas/B09-offline.png" alt="B09 · Ingresso para entrada sem internet (salvo no aparelho)" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- QR Code assinado (não adivinhável), um por ingresso.
- Cada participante recebe seu próprio ingresso no e-mail informado.
- **Ingresso para entrada** (Abrir ingresso, em "Meus ingressos" ou pelo link do e-mail): tela própria para o celular, com o QR Code grande e centralizado, nome do participante, evento, sessão (data, hora e abertura dos portões), local, tipo (Inteira ou Meia) e código curto do ingresso para a busca manual (HU-071). Com Meia, o aviso "Leve o documento que comprova a meia-entrada".
- A tela mostra a situação em texto: "Válido para a entrada", "Usado em DD/MM às HH:MM" ou "Cancelado". Ingresso cancelado não mostra o QR Code.
- Com vários ingressos no pedido, o comprador passa de um para outro na mesma tela, com a indicação "1 de 3".
- **Baixar PDF** fica disponível assim que o ingresso é emitido, antes do dia do evento, com a dica "Baixe o PDF para abrir sem internet". O PDF tem o mesmo conteúdo, para imprimir ou abrir sem conexão.
- **Ingresso salvo no aparelho (sem internet)** (usuário, 04/12/2026): os dados da tela "Ingresso para entrada" (QR Code assinado, participante, evento, sessão, local, tipo, código curto e situação) ficam gravados localmente no celular do comprador, para abrir na portaria mesmo sem conexão.
  - A gravação acontece quando o comprador abre "Meus ingressos" ou o ingresso com internet, depois da emissão; não é preciso fazer nada além disso.
  - Sem conexão, "Meus ingressos" e "Ingresso para entrada" abrem com os ingressos salvos e a linha "Salvo neste aparelho · atualizado em DD/MM às HH:MM".
  - A situação mostrada offline é a da última atualização. A validação vale na portaria, pelo QR assinado (HU-070): ingresso cancelado ou já usado depois da gravação é recusado na leitura.
  - Ao voltar a conexão, a tela atualiza a situação e os dados salvos. Ao sair da conta (Sair), os ingressos salvos no aparelho são apagados.
  - Só os ingressos ficam salvos. O Comprovante de pagamento, os pedidos aguardando pagamento e os pedidos anteriores precisam de conexão (usuário, 04/12/2026).
  - Ingresso nunca aberto naquele aparelho com internet não está salvo: o e-mail e "Meus ingressos" recomendam abrir o ingresso antes de ir ao evento.
- O **Comprovante de pagamento** é separado do ingresso e não serve para entrar.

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
- Só aparece se o boleto estiver ativo na conta de recebimento para a venda em curso, kit ou ingresso (HU-007), e até X dias antes do evento (padrão 7).
- Boleto registrado pela API do banco único da conta de recebimento (caminho On), com o convênio e a carteira da conta (HU-007), sem arquivo de remessa CNAB; o comprador recebe a linha digitável e o PDF por e-mail.
- **Reserva do boleto** (decidido em 03/12/2026): o pedido não usa a reserva de 5 min; os ingressos ficam reservados até o vencimento (padrão 1 dia útil) + compensação (até 3 dias úteis). Sem pagamento, o boleto é baixado e os ingressos voltam à venda.
- Confirmação pelo aviso de liquidação da Cobranca-API (HU-121).

### HU-058 — Fila virtual em alta demanda · S · NV
**Como** comprador, **quero** entrar em uma fila virtual na abertura de vendas concorridas, **para** ter acesso justo ao checkout.

---

## EP07 — Área do Participante

### HU-060 — Meus ingressos · M · SY
**Como** comprador, **quero** ver meus pedidos e ingressos (futuros e passados), **para** acessá-los a qualquer momento.

<!-- telas -->
**Tela no protótipo:** B08 Meus ingressos

<a href="../assets/telas/B08.png"><img src="../assets/telas/B08.png" alt="B08 · Meus ingressos" width="720"></a>

<a href="../assets/telas/B08-pix.png"><img src="../assets/telas/B08-pix.png" alt="B08 · Aguardando pagamento (Pix)" width="720"></a>

<a href="../assets/telas/B08-emitindo.png"><img src="../assets/telas/B08-emitindo.png" alt="B08 · Emitindo ingresso" width="720"></a>

<a href="../assets/telas/B08-comprovante.png"><img src="../assets/telas/B08-comprovante.png" alt="B08 · Comprovante de pagamento" width="720"></a>

<a href="../assets/telas/B08-offline.png"><img src="../assets/telas/B08-offline.png" alt="B08 · Meus ingressos sem internet" width="720"></a>

<!-- /telas -->

**Critérios de aceite** (revisão do comprador e matriz de UX, 04/12/2026)
- **Onde fica:** menu do comprador logado, **Meus ingressos** (HU-040). Também pelo link do e-mail de confirmação e pela tela de compra confirmada ("Ver meus ingressos").
- **Lista:** os próximos eventos primeiro, agrupados por evento e sessão; os passados em "Anteriores". Cada ingresso mostra evento, sessão (data e horário), local, participante, tipo (Inteira ou Meia), origem (ex.: "Cupom de kit EXPR26-G4T7K · R$ 0,00") e a situação.
- **Situação, sempre em texto:**
  - **Aguardando pagamento:** prazo do Pix ou do link e botão "Pagar agora". Ainda não há QR Code.
  - **Emitindo ingresso:** pagamento confirmado, ingresso sendo gerado; "você não precisa fazer nada" (HU-122).
  - **Disponível:** botões **Abrir ingresso** (HU-056) e **Baixar PDF**. Ingresso aberto com internet fica salvo no aparelho e abre sem conexão, com "Salvo neste aparelho" (HU-056).
  - **Usado** (data e hora da entrada) e **Cancelado** (sem QR Code).
- Se o e-mail falhar, o ingresso continua aqui e no PDF, com o aviso "Não conseguimos enviar o e-mail. Seu ingresso está aqui."
- **Termos da interface:** **Ingresso para entrada** é a tela com o QR Code; **Comprovante de pagamento** é o registro financeiro do pedido (itens, descontos, total pago, meio de pagamento), aberto por um link no pedido.
- Ingresso de Meia lembra de levar o documento que comprova o direito.
- Ingressos comprados para outras pessoas aparecem na conta de quem comprou, com o nome de cada participante. Cancelar ou pedir reembolso segue a política (HU-063).
- "Meus kits" (HU-164) é outro menu: lá ficam os cupons; aqui, só ingressos de uma sessão.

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
- Kit: só reembolsa se nenhum uso dos cupons do kit foi feito (HU-082).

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

<a href="../assets/telas/P01-outra-sessao.png"><img src="../assets/telas/P01-outra-sessao.png" alt="P01-outra-sessao · Ingresso de outra sessão recusado" width="720"></a>

<a href="../assets/telas/P01-ja-usado.png"><img src="../assets/telas/P01-ja-usado.png" alt="P01-ja-usado · Mesmo ingresso em dois leitores" width="720"></a>

<a href="../assets/telas/P01-mesmo-leitor.png"><img src="../assets/telas/P01-mesmo-leitor.png" alt="P01-mesmo-leitor · Já utilizado neste leitor" width="720"></a>

<a href="../assets/telas/P01-ja-confirmada.png"><img src="../assets/telas/P01-ja-confirmada.png" alt="P01-ja-confirmada · Resultado consultado: entrada confirmada" width="720"></a>

<a href="../assets/telas/P01-sem-conexao.png"><img src="../assets/telas/P01-sem-conexao.png" alt="P01-sem-conexao · Sem conexão · entrada não confirmada" width="720"></a>

<a href="../assets/telas/P01-consultando.png"><img src="../assets/telas/P01-consultando.png" alt="P01-consultando · Consultando o resultado" width="720"></a>

<a href="../assets/telas/P01-revogado.png"><img src="../assets/telas/P01-revogado.png" alt="P01-revogado · Acesso revogado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): P01 Check-in

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado um ingresso válido e ainda não utilizado
Quando leio o QR Code
Então vejo tela verde com nome do participante, tipo de ingresso (Inteira ou Meia) e sessão
E o ingresso é marcado como "Presente" com data/hora e operador

Dado um ingresso já utilizado
Quando leio o QR Code
Então vejo tela vermelha "Ingresso já utilizado" com data/hora e portão do primeiro uso
```
- Ingresso de outro evento/sessão ou cancelado é recusado com motivo (ex.: "Ingresso de outra sessão: Dom 20/12"); a recusa não muda a presença de nenhuma sessão e fica em Ocorrências.
- **Sessão sempre visível:** ao abrir o check-in, o operador confirma a sessão de trabalho; evento, sessão e local ficam no topo de todas as telas. Trocar de sessão exige nova seleção explícita (revisão da portaria, 04/12/2026).
- **Um ingresso = uma pessoa = uma entrada** (usuário, 04/12/2026). A entrada é registrada pelo par **ingresso + leitor** (aparelho identificado e operador logado):
  - Duas leituras ao mesmo tempo em leitores diferentes: o servidor aceita só a primeira, de forma atômica. O outro leitor mostra "Já utilizado · entrada às HH:MM:SS no Leitor 2 (Eva)" e não libera a entrada.
  - Nova leitura no mesmo leitor que registrou: tela vermelha "Já utilizado neste leitor · entrada às HH:MM:SS (Leitor 1 · Eva)", não libera, não conta de novo e vai para Ocorrências como "Já utilizado" (usuário, 04/12/2026). Uma cópia do QR é recusada da mesma forma.
  - Depois de falha de conexão no envio, a consulta do resultado mostra "Entrada confirmada" (verde) se a entrada daquela leitura foi registrada; é o resultado pendente, não uma nova leitura.
  - QR e busca manual seguem a mesma regra; a busca registra o leitor de onde foi feita.
- **Falha de conexão:** se a validação não responde, a tela mostra "Sem conexão · entrada não confirmada" e orienta não liberar a entrada. Se a conexão cair durante o envio, o aparelho consulta o resultado ("Consultando o resultado…") antes de permitir nova tentativa.
- Cada entrada registra ingresso, leitor (aparelho), operador, hora e origem (QR ou busca manual).
- Operador com acesso revogado é bloqueado na próxima leitura, mesmo com a tela aberta: "Seu acesso foi revogado. Fale com o responsável." (HU-176).

### HU-071 — Check-in manual · M · SY
**Como** operador, **quero** buscar o participante por nome, CPF ou nº do pedido e confirmar a entrada, **para** quando o QR Code não puder ser lido.

<!-- telas -->
**Tela no protótipo:** P03 Portaria: busca manual

<a href="../assets/telas/P03.png"><img src="../assets/telas/P03.png" alt="P03 · Portaria: busca manual" width="720"></a>

<a href="../assets/telas/P03-confirmar.png"><img src="../assets/telas/P03-confirmar.png" alt="P03-confirmar · Busca manual: confirmar entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): P01 Check-in

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Busca por nome, CPF ou nº do pedido, só na sessão confirmada; o CPF aparece mascarado nos resultados.
- Antes de confirmar, a tela mostra nome do participante, sessão, tipo (Inteira ou Meia) e situação; a entrada só é registrada no botão **Confirmar entrada** (revisão da portaria, 04/12/2026).
- Mesmas regras da leitura por QR (HU-070): outra sessão, cancelado e já utilizado são recusados; QR e busca no mesmo ingresso geram uma única entrada.
- Com Meia, a conferência do documento (HU-074) vem antes do registro.
- O registro guarda operador, hora e origem "Busca manual", sem anexar documento.

### HU-072 — Check-in offline · S · SY/NV
**Como** operador, **quero** fazer check-in sem internet e sincronizar depois, **para** não parar a entrada em locais sem sinal.

**Critérios de aceite**
- Download prévio da lista de ingressos do evento.
- Na sincronização, conflitos (mesmo ingresso em dois dispositivos) são sinalizados.
- No MVP o check-in é online: a falha de conexão é tratada na HU-070 ("Sem conexão · entrada não confirmada" e consulta do resultado antes de repetir).

### HU-074 — Alerta de meia-entrada · M · NV/OD
**Como** operador, **quero** ser alertado quando o ingresso for meia-entrada, **para** conferir o documento.

> Sem combo (usuário, 04/12/2026): o produto não vende ingresso + produto, então não há itens a entregar na portaria.

<!-- telas -->
**Tela no protótipo:** P02 Portaria: alerta de meia-entrada

<a href="../assets/telas/P02.png"><img src="../assets/telas/P02.png" alt="P02 · Portaria: alerta de meia-entrada" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): P01 Check-in

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Ingresso de Meia mostra o alerta "Meia-entrada · confira o documento" antes de registrar a entrada, na leitura por QR e na busca manual (revisão da portaria, 04/12/2026).
- O operador escolhe **Documento conferido · confirmar entrada** ou **Recusar**; a presença só muda depois da conferência. A recusa fica em Ocorrências com o motivo.
- Nenhum documento é fotografado ou anexado; fica registrado só quem conferiu e a hora.

### HU-075 — Painel de entrada em tempo real · M (contagem básica) · SY
**Como** produtor, **quero** ver quantos participantes já entraram e quantos faltam, por sessão e portão, **para** gerenciar a lotação.

<!-- telas -->
**Tela no protótipo:** P05 Portaria

<a href="../assets/telas/P05.png"><img src="../assets/telas/P05.png" alt="P05 · Visão geral: contagem por sessão" width="720"></a>

<!-- /telas -->

> A contagem básica por sessão entrou no MVP (usuário, 04/12/2026). Portões, gráfico por horário e painel completo ficam para a Release 2.

**Critérios de aceite**
- Em **Visão geral** do responsável pela portaria, por sessão: ingressos válidos (emitidos e aptos), **presentes** e **ainda não entraram**, com "Atualizado às HH:MM:SS" (revisão da portaria, 04/12/2026).
- Recusas (outra sessão, já utilizado, cancelado, inválido, meia recusada) são contadas à parte e não somam na presença.
- Entradas do modo de teste (HU-176) não aparecem na contagem.
- Release 2: por portão e por horário de pico.

### HU-076 — Impressão de crachá/pulseira · C · OD
**Como** operador, **quero** imprimir crachá ou etiqueta de pulseira no check-in, **para** eventos com credenciamento.

### HU-077 — Desfazer check-in · S · NV
**Como** operador com permissão, **quero** desfazer um check-in feito por engano, **para** corrigir o registro (com auditoria).

<!-- telas -->
**Tela no protótipo:** P07 Portaria

<a href="../assets/telas/P07.png"><img src="../assets/telas/P07.png" alt="P07 · Ocorrências, desfazer fora do MVP" width="720"></a>

<!-- /telas -->

> Fica fora do MVP (usuário, 04/12/2026); os critérios abaixo orientam a Release 2.

**Critérios de aceite**
- Só o responsável pela portaria (Administrador ou Produtor do evento) desfaz uma entrada, a partir de Ocorrências ou da busca (revisão da portaria, 04/12/2026).
- A tela mostra a entrada original (participante, sessão, hora, operador, origem) e exige o motivo.
- A reversão é registrada na auditoria (HU-113) sem apagar o histórico; a contagem (HU-075) é atualizada.
- Antes de uma nova entrada, o ingresso é validado de novo (sessão, situação, cancelamento).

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
- Valores pagos pelos compradores (ingressos e kits separados), descontos (cupons e kits), taxa de conveniência (se houver), reembolsos e **valor pago** (pagos − reembolsos).
- O caixa mostra sempre o valor pago (usuário, 04/12/2026). Taxas e descontos do banco vêm do extrato do banco e não entram no produto.
- Por meio de pagamento (Pix, cartão, boleto) e por tipo de ingresso (Inteira, Meia, cupom de kit, cortesia).
- Filtro por período; exportação CSV.

### HU-081 — Recebimentos na conta da produtora · M · NV
**Como** produtor/financeiro, **quero** acompanhar os valores pagos pelos compradores, **para** controlar o caixa.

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
- Por pedido: valor pago, meio de pagamento e data do pagamento.
- O produto não calcula o líquido das taxas nem as parcelas futuras do cartão; isso fica no extrato do banco.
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
- Reembolso parcial (por ingresso) e total. Ao reembolsar, o ingresso é cancelado e volta à venda.
- Pix devolvido pela Cobranca-API. **Cartão:** a Cobranca-API ainda não tem estorno; até existir, o reembolso de cartão é marcado como "Fazer no banco" e concluído manualmente com comprovante.
- Recusa exige motivo, enviado ao comprador.
- Kit: reembolso do kit inteiro só se nenhum uso dos cupons do kit foi feito (usuário, 04/12/2026). Com algum uso, não há reembolso, nem parcial.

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

**Critérios de aceite**
- Confere pedido × pagamento no banco: valor pago e situação.
- Taxas do cartão e líquido do banco ficam fora do produto (usuário, 04/12/2026).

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

<a href="../assets/telas/T05-cupom.png"><img src="../assets/telas/T05-cupom.png" alt="T05-cupom · Novo cupom com "Vale para"" width="720"></a>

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
- **Vale para**: Inteira e Meia (padrão), Só Inteira ou Só Meia. O resumo antes de salvar mostra o efeito (ex.: "Inteira R$ 80,00 → R$ 72,00 · Meia R$ 40,00 sem desconto"), e o resumo da revisão (T05) e a prévia do comprador (T06) aplicam o desconto só no tipo escolhido.
- Validade, limites de uso e restrição por ingresso ficam em “Mais opções”. O resumo anterior ao salvamento mostra o desconto, o evento e a validade e sinaliza quando não há limite de usos.
- O código é único na produtora, sem distinção de maiúsculas e minúsculas. Em caso de duplicidade, o formulário mantém os dados e permite corrigir ou gerar outro código.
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
- Um resumo em linguagem natural é exibido ao salvar (ex.: "10% de desconto na Inteira, até 50 usos, válido até 20/12").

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
- Opção de cupom válido para **vários eventos** da produtora.
- Um pedido aceita apenas um cupom (regra padrão, configurável pelo admin). Cupom de kit nunca acumula com cupom comum (HU-164).
- Usos de pedidos expirados ou cancelados são devolvidos ao saldo do cupom.

### HU-133 — Geração de cupons em massa · S · SY
**Como** marketing, **quero** gerar centenas de códigos únicos de uso único de uma vez, **para** distribuir em sorteios, ações ou listas de clientes.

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
- Indicadores: ingressos vendidos / capacidade, valor pago (pagos − reembolsos), pedidos aguardando pagamento, cortesias, check-ins (no dia do evento).
- Vendas por dia (gráfico) e ocupação por sessão (vendidos e disponíveis da capacidade). Os cupons de kit não usados aparecem só como informação.
- Lote atual de cada ingresso e quanto falta para a virada.
- Atalhos: editar evento, cupons, kits, participantes, cortesias, adiar/cancelar, portaria.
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
- Colunas: nome, CPF (mascarado), e-mail, sessão, tipo de entrada, origem (venda, kit, cortesia), pedido, situação (Pago · Aguardando · Cancelado · Presente) e respostas às perguntas (HU-016).
- Busca por nome, CPF, e-mail ou nº do pedido; filtros por sessão, tipo de entrada, origem e situação.
- Ações por participante: reenviar ingresso, corrigir nome, ver pedido, cancelar (vai para reembolsos).
- Exportação CSV/XLSX só para perfis autorizados (HU-005), registrada na auditoria (HU-113).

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

**Critérios de aceite**
- Por sessão: válidos, presentes, ausentes, comparecimento (%) e horário de pico; recusas por motivo, separadas da presença (revisão da portaria, 04/12/2026).
- Encerramento da sessão: totais conferidos e ocorrências registradas; entradas do modo de teste não aparecem.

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
- Limite padrão de ingressos por pedido (padrão 6). Não há limite por CPF (usuário, 04/12/2026).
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
**Como** responsável financeiro, **quero** que o sistema valide e processe as confirmações do provedor uma única vez, **para** impedir conciliação ou emissão de ingressos em duplicidade.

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

> **Conceito.** Um **kit** é um pacote vendido **ao público, na página do evento**, que dá direito a **vários cupons de desconto** com regras próprias. Ao confirmar a venda do kit, o sistema gera **um cupom por item do kit**, com uma **quantidade de usos** (ex.: 5) ou **usos ilimitados**; cada uso vale 1 ingresso (usuário, 04/12/2026). Cada compra do kit gera cupons próprios daquele comprador. Não existe troca de cupom por ingresso: o ingresso é sempre **comprado** na tela de compra normal (sessão, tipo Inteira ou Meia, quantidade) e o comprador **inclui o cupom** em cada ingresso; o mesmo código pode ser usado em vários ingressos, no mesmo pedido ou em compras diferentes, até acabarem os usos. O cupom de kit vale só na Inteira. O desconto pode ser de qualquer valor (R$) ou percentual, inclusive 100% (o pedido sai por R$ 0,00, mas continua sendo uma compra).

> **Exemplo principal: Kit Expressar** (definição do usuário, 03/12/2026). **5 ingressos gratuitos + 10 ingressos com X%**: cada kit vendido gera **2 cupons**, um de **100% com 5 usos** e um de **X% com 10 usos**; cada uso vale **1 ingresso Inteira** do espetáculo, em qualquer sessão do evento. **X é definido no cadastro** ou fica **a definir** e o administrador informa depois, antes de abrir a venda de ingressos (HU-162). Os códigos são únicos por kit vendido; o ingresso é comprado na tela de compra com o cupom (o de 100% sai por R$ 0,00). Sem reserva de lugares (o público senta em qualquer lugar) e sem taxa de conveniência.

> **Cadastro, não lista fixa.** O administrador cadastra **quantos kits quiser**, combinando livremente os elementos abaixo. O Kit Expressar e os 5 exemplos adicionais são **configurações que o cadastro precisa suportar** (e viram cenários de teste); não são os kits do sistema.

**Elementos configuráveis**

| Nível | Elemento | Opções |
|---|---|---|
| Kit | Nome, descrição, código (prefixo dos cupons) | Livre |
| Kit | Preço do kit | R$ 0,00 ou mais |
| Kit | Quantidade de kits à venda e período de venda | Livre |
| Item (1 ou mais por kit) | Usos do cupom (1 cupom por item) | 1 ou mais, ou ilimitado |
| Item | Tipo de entrada permitido | Inteira (o cupom de kit não vale na Meia, usuário, 04/12/2026) |
| Item | Tipo de desconto | Percentual (até 100%) · valor fixo (R$) por ingresso · a definir |
| Item | Validade do cupom | Até a data · de uma data a outra · a partir de uma data · sem prazo (até o fim das vendas) |
| Item | Papel do item | Ingresso do kit, ou **desconto extra** (cupom adicional) |

**Exemplo principal e exemplos adicionais de configuração que o cadastro deve suportar**

| Exemplo | Itens | Desconto | Validade | O que exercita |
|---|---|---|---|---|
| **Kit Expressar** (principal) | Cupom de 5 usos + cupom de 10 usos | 100% no de 5 usos; **X%** no de 10 usos (X definido no cadastro, ex.: 20%, ou **a definir**) | Sem prazo (até o fim das vendas) | Dois itens; cupom de 100%; percentual definido ou pendente (HU-162) |
| 1 | Cupom de 5 usos + desconto extra de 10% | 100% no de 5 usos; 10% no extra, com **usos ilimitados** | Extra válido até a data X | Dois itens; desconto extra ilimitado, em várias compras |
| 2 | Cupom de 5 usos | 10% em cada uso | De x a y | Percentual com período |
| 3 | Cupom de 3 usos | 5% em cada uso | A partir do dia z | Validade que começa no futuro |
| 4 | Cupom de 3 usos | **A definir** pelo administrador; a venda de ingressos só abre depois da definição | Até o dia X | Desconto pendente (HU-162) |
| 5 | Cupom de 2 usos | 100% | Sem prazo | Cupom de 100% recusado na Meia |

> Os exemplos vêm da lista inicial do negócio (nela havia dois "Kit 3"; o segundo virou o Exemplo 4). Em 04/12/2026, com o cupom de kit só na Inteira, o antigo Exemplo 5 (2 Inteira + 3 Meia) foi removido. O antigo Exemplo 6, que prendia o item a um setor do mapa, virou o Exemplo 5, preso à Inteira.

**Decisões do negócio (02/12/2026)**
1. Kits são vendidos **ao público**, na página do evento.
2. Um item pode ser um **desconto extra**: cupom adicional para comprar mais ingressos (ex.: o 10% do Exemplo 1, com usos ilimitados), não desconto no preço do kit.
3. Item com **cupom de 100%** (ex.: os 5 gratuitos do Kit Expressar; Exemplos 1 e 5): a compra do ingresso com o cupom sai por R$ 0,00.
4. Desconto "a definir" não informado: a **venda de ingressos do evento não abre** até o administrador definir o valor (usuário, 04/12/2026; substitui a regra anterior de compra sem desconto).
5. **Sem taxa de conveniência** na venda do kit e na compra de ingressos com cupom de kit.

**Decisões do usuário (04/12/2026)**
6. Comprar o kit exige conta de comprador (HU-001); os dados do titular vêm da conta.
7. O cupom de kit vale **só na Inteira**. Na Meia, a tela mostra "Cupom não disponível para esta compra".
8. Cupom de kit e cupom comum **não acumulam**: a mesma mensagem.
9. Cupons de kit não usados até o fim das vendas, inclusive os de 100%, **expiram**, sem reembolso nem crédito.
10. Reembolso do kit inteiro só se nenhum uso dos seus cupons foi feito; sem reembolso parcial (HU-082).
12. **Um cupom por item, com usos** (usuário, 04/12/2026): o kit gera um cupom por item, com quantidade de usos ou ilimitado (ex.: 100% com 5 usos + 10% ilimitado). Cada uso vale 1 Inteira; os usos podem ser gastos em várias compras. Qualquer pessoa com o código usa com a própria conta até acabarem os usos. Outro comprador do mesmo kit recebe outros códigos.
11. Não há cadastro de parceiros (usuário, 04/12/2026).

### HU-160 — Cadastrar kit · M · NV
**Como** administrador do evento, **quero** cadastrar kits livremente, combinando itens, descontos e validades, **para** vender pacotes ao público na página do evento.

<!-- telas -->
**Tela no protótipo:** K02 Novo kit

<a href="../assets/telas/K02.png"><img src="../assets/telas/K02.png" alt="K02 · Novo kit" width="720"></a>

<a href="../assets/telas/K02-evento.png"><img src="../assets/telas/K02-evento.png" alt="K02 · Escolher o evento ao criar kit pela lista" width="720"></a>

<a href="../assets/telas/K02-modelo.png"><img src="../assets/telas/K02-modelo.png" alt="K02 · Modelo Expressar com X a definir" width="720"></a>

<a href="../assets/telas/K02-revisao.png"><img src="../assets/telas/K02-revisao.png" alt="K02 · Revisão antes de salvar" width="720"></a>

<a href="../assets/telas/K02-editar.png"><img src="../assets/telas/K02-editar.png" alt="K02 · Editar kit com vendas: preço, cupons, usos e desconto travados" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Campos do kit: nome, descrição, evento, **preço do kit**, quantidade de kits disponíveis e período de venda do kit (a venda de kits do evento abre e fecha manualmente ou por data, HU-181). O kit é sempre **público** (aparece na página do evento, HU-168).
- **Sem taxa de conveniência** no kit (decisão do negócio).
- O kit tem um ou mais **itens**. Cada item gera um cupom e define os usos (quantidade ou ilimitado, cada uso = 1 Inteira), a regra de desconto e a validade (HU-161). O cupom vale só na Inteira.
- Não há quantidade fixa de kits nem modelos obrigatórios: qualquer combinação dos elementos configuráveis é aceita, desde que passe nas validações.
- O cadastro precisa montar o **Kit Expressar** (item 100% com 5 usos + item X% com 10 usos, com X informado ou a definir) e os 5 exemplos adicionais.
- **Kit não tem lote** (usuário, 04/12/2026): cada kit tem um preço e uma quantidade disponível. Para vender em outra condição (ex.: outro preço), o administrador cria **outro kit**.
- **Editar kit com vendas** (usuário, 04/12/2026): só os dados de venda — descrição, quantidade disponível (nunca abaixo do já vendido) e período de venda. Preço, itens, usos, desconto e validade ficam travados, com o aviso "Kit com vendas: preço, cupons, usos e desconto não mudam. Para outra condição, crie um novo kit." Os cupons já gerados mantêm a regra. A exceção é definir o desconto a definir (HU-162). Toda edição vai para a auditoria (HU-103).
- Botão opcional "Preencher com um exemplo" carrega uma configuração para o administrador ajustar; a primeira opção é "Kit Expressar (5 gratuitos + 10 com X%)".
- Resumo em linguagem natural antes de salvar (ex.: "2 cupons por kit: 100% com 5 usos + 20% com 10 usos; cada uso vale 1 Inteira, em qualquer sessão" ou "… + desconto a definir com 10 usos").
- Kit pode ser duplicado e pausado; kit com vendas não pode ter itens removidos.
- **Evento selecionado** (matriz de UX, 04/12/2026): aberto pelo painel do evento, o cabeçalho já traz o evento (data, local, situação e preço da Inteira). Pelo "+ Criar kit" da lista, a primeira pergunta é "Para qual evento é este kit?", e o formulário só libera depois da escolha ("Trocar evento").
- **Composição e resumo lado a lado:** formulário à esquerda; à direita o resumo recalculado a cada mudança (cupons por kit, preço, desconto máximo por kit com a Inteira do evento, período de venda e uso dos cupons). Cada linha da composição mostra a prévia (ex.: "Inteira R$ 80,00 → paga R$ 64,00") e tem botão para remover; botão "Usar modelo Expressar (5 × 100% + 10 × X%)".
- Nome de kit repetido no mesmo evento é bloqueado.
- **Revisão antes de salvar:** evento, sessões, preço, composição, desconto máximo, janelas de venda e de uso. Dois botões: `Salvar kit` (venda fechada) e `Salvar e abrir venda de kits`; este fica desativado, com o motivo, quando o evento ainda é rascunho.

### HU-161 — Regras de desconto e validade por item do kit · M · NV
**Como** administrador, **quero** definir para cada item do kit o desconto e o período em que o cupom pode ser usado, **para** montar as condições combinadas com cada cliente.

<!-- telas -->
**Tela no protótipo:** K02 Novo kit

<a href="../assets/telas/K02.png"><img src="../assets/telas/K02.png" alt="K02 · Novo kit" width="720"></a>

<a href="../assets/telas/K02-datas-invertidas.png"><img src="../assets/telas/K02-datas-invertidas.png" alt="K02 · Datas invertidas: erro no campo e composição preservada" width="720"></a>

<a href="../assets/telas/K02-ilimitado.png"><img src="../assets/telas/K02-ilimitado.png" alt="K02 · Novo kit com cupom de 100% (5 usos) e cupom de 10% com usos ilimitados" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Tipos de desconto: **Percentual (até 100%)**, **Valor fixo (R$) por ingresso** e **A definir** (HU-162). Cupom de 100% faz o pedido sair por R$ 0,00, mas continua sendo uma compra.
- Um item pode ser marcado como **desconto extra** (ex.: o 10% do Exemplo 1): gera cupom adicional para comprar mais ingressos, fora da quantidade de ingressos do kit.
- Tipos de validade: **até a data X**, **de x a y**, **a partir da data z** e **sem prazo** (até o fim das vendas do evento).
- Usos não gastos no fim da validade ou das vendas expiram, sem reembolso nem crédito, inclusive os de 100% (usuário, 04/12/2026).
- Validações: data final depois da inicial; nenhuma validade depois do fim do evento.
- O formulário separa **período de venda do kit** e **período de uso dos cupons** ("Até o fim da venda de ingressos" ou início e fim). Datas invertidas deixam os campos em vermelho com a mensagem ao lado, mantêm a composição preenchida e desativam "Revisar e salvar" com a lista "Para salvar, corrija:".
- O Kit Expressar (nos dois estados de X) e os 5 exemplos adicionais passam pelo mesmo esquema de teste:
```gherkin
Esquema do Cenário: Configurações de kit suportadas pelo cadastro
Dado um kit cadastrado com os itens "<itens>", desconto "<desconto>" e validade "<validade>"
Quando o kit é vendido
Então são gerados <cupons> cupons com <usos> usos
E uma compra de 1 ingresso "<ingresso>" em "<data_uso>", com o cupom incluído na tela de compra, resulta em "<resultado>"

Exemplos:
| exemplo                 | itens               | desconto         | validade          | cupons | usos            | data_uso | ingresso | resultado                                       |
| Expressar (gratuito)    | 5 usos + 10 usos    | 100% / 20%       | sem prazo         | 2      | 5 + 10          | 15/11    | Inteira  | R$ 0,00 (cupom de 100%)                         |
| Expressar (Meia)        | 5 usos + 10 usos    | 100% / 20%       | sem prazo         | 2      | 5 + 10          | 15/11    | Meia     | recusado: Cupom não disponível para esta compra |
| Expressar (X=20%)       | 5 usos + 10 usos    | 100% / 20%       | sem prazo         | 2      | 5 + 10          | 15/11    | Inteira  | 20% de desconto (Inteira R$ 80,00 → R$ 64,00)   |
| Expressar (X a definir) | 5 usos + 10 usos    | 100% / a definir | sem prazo         | 2      | 5 + 10          | 15/11    | Inteira  | recusado: venda de ingressos não aberta         |
| 1                       | 5 usos + extra      | 100% / 10%       | extra até 01/12   | 2      | 5 + ilimitado   | 15/11    | Inteira  | R$ 0,00 (cupom de 100%)                         |
| 2                       | 5 usos              | 10%              | 10/11 a 30/11     | 1      | 5               | 01/12    | Inteira  | recusado: fora do período                       |
| 3                       | 3 usos              | 5%               | a partir de 01/12 | 1      | 3               | 20/11    | Inteira  | recusado: válido a partir de 01/12              |
| 4                       | 3 usos              | a definir        | até 10/12         | 1      | 3               | 01/12    | Inteira  | recusado: venda de ingressos não aberta         |
| 5                       | 2 usos              | 100%             | sem prazo         | 1      | 2               | 15/11    | Meia     | recusado: Cupom não disponível para esta compra |
```
- Desconto percentual calculado sobre o preço do ingresso no momento da compra (lote vigente) (usuário, 04/12/2026).
- Um kit novo, diferente dos exemplos (ex.: 4 ingressos Inteira com R$ 20,00 de desconto até 30/11), também é aceito.

### HU-162 — Desconto a definir · M · NV
**Como** administrador, **quero** vender um kit com o desconto ainda **a definir**, **para** informar o valor depois, antes de abrir a venda de ingressos.

Caso principal: o **X%** dos 10 cupons do Kit Expressar, quando não é informado no cadastro.

<!-- telas -->
**Tela no protótipo:** K03 Definir desconto pendente

<a href="../assets/telas/K03.png"><img src="../assets/telas/K03.png" alt="K03 · Definir desconto pendente" width="720"></a>

<a href="../assets/telas/K03-vazio.png"><img src="../assets/telas/K03-vazio.png" alt="K03 · Diálogo recém-aberto, sem valor" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): K01 Kits do evento

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- O item com desconto "a definir" gera os cupons normalmente, com status **"Desconto a definir"** (ex.: o cupom de X% com 10 usos do Kit Expressar; o de 100% fica "Disponível").
- **Enquanto algum kit do evento tiver desconto a definir, a venda de ingressos não abre** (usuário, 04/12/2026). Vale para a abertura manual e para a agendada (HU-181): o botão "Abrir venda" de ingressos fica desativado com o motivo ("Não pode abrir: Kit Expressar 2026 com desconto a definir — defina em Kits") e, na data agendada, a venda não abre e o painel avisa o administrador.
- O prazo para definir o desconto é sempre a abertura da venda de ingressos do evento; o cadastro do kit não tem data própria para isso (evento sem data de ingressos mostra "ainda sem data"). O bloqueio vale desde o cadastro: até a definição, a abertura manual também fica travada.
- Com a venda de ingressos já aberta, o cadastro não aceita item com desconto "a definir": mostra "Desconto a definir: a venda de ingressos deste evento já está aberta; informe o %" (usuário, 04/12/2026). Como a venda só abre com todos os descontos definidos, nenhuma compra usa cupom com desconto a definir: não há compra sem desconto nem desconto retroativo.
- O painel do kit mostra o alerta "Desconto pendente" com a data agendada da venda de ingressos e quantos cupons estão aguardando.
- Ao informar o desconto (ex.: X = 20%), todos os cupons do item passam a "Disponível" com o valor definido, o titular do kit é avisado por e-mail e a alteração fica na auditoria (HU-113).
- Lembrete automático ao administrador 7 dias e 1 dia antes da abertura agendada da venda de ingressos se o valor ainda não estiver definido.
- Definido o último desconto pendente, a abertura agendada volta a valer. Se a data agendada já passou, a confirmação oferece "Abrir a venda de ingressos agora".
- O desconto definido não pode ser alterado depois que algum cupom do item foi usado.
- O diálogo "Definir desconto" (K03) mostra o prazo (abertura da venda de ingressos, ex.: "A venda de ingressos (agendada para 10/11 às 10:00) só abre depois que este desconto for definido") e os dias que faltam, quantos cupons e usos mudam (só os do item a definir), a prévia na Inteira (ex.: R$ 80,00 → R$ 64,00), o que **não muda** (cupons de 100%, outros lotes, Meia) e opções rápidas (10, 15, 20, 25%) ou outro valor de 1 a 100%. O diálogo abre **sem valor** escolhido; a prévia e o botão de confirmar só aparecem depois da escolha (usuário, 04/12/2026).

### HU-163 — Vender ou emitir o kit · M · NV
**Como** administrador, **quero** vender o kit ao público pelo checkout, **para** que o comprador receba os cupons logo após o pagamento.

<!-- telas -->
**Tela no protótipo:** K04 Kits na página do evento

<a href="../assets/telas/K04.png"><img src="../assets/telas/K04.png" alt="K04 · Kits na página do evento" width="720"></a>

<a href="../assets/telas/K04-aguardando.png"><img src="../assets/telas/K04-aguardando.png" alt="K04 · Kit aguardando pagamento" width="720"></a>

<a href="../assets/telas/K04-confirmado.png"><img src="../assets/telas/K04-confirmado.png" alt="K04 · Kit pago: Ver meus cupons" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- O kit aparece na página do evento em "Kits e pacotes"; o comprador paga o preço do kit pelo checkout normal, com os meios aceitos para kits (HU-007, HU-053/054/057), **sem taxa de conveniência**. Os cupons são gerados quando o pagamento é confirmado.
- O comprador precisa estar logado (HU-001); os dados do titular (nome, CPF, e-mail) vêm da conta.
- O administrador também pode emitir um kit sem cobrança para a conta de um comprador (cortesia via kit, HU-035).
- A reserva do kit segue o tempo de reserva do carrinho (HU-050): enquanto o pagamento não é confirmado, o kit fica separado do estoque do kit; se a reserva expirar, volta ao estoque e o Pix ou link de cartão é cancelado.
- Com o pagamento pendente, o pedido do kit aparece como **Aguardando pagamento**, com o prazo do Pix ou do link. Confirmado, a tela oferece **Ver meus cupons**, que abre "Meus kits" (HU-164) (matriz de UX do comprador, 04/12/2026).
- O titular do kit recebe um e-mail com os cupons e o acesso à área "Meus kits".
- Kit cancelado/estornado invalida os usos restantes dos seus cupons; ingressos já comprados com cupom seguem a política de cancelamento (HU-063). O comprador só pede reembolso do kit se nenhum uso foi feito (HU-082).

### HU-164 — Cupons do kit · M · NV
**Como** titular de um kit, **quero** receber um cupom para cada item do kit, com a quantidade de usos, **para** comprar os ingressos ou passar o código às pessoas que vão ao evento.

<!-- telas -->
**Tela no protótipo:** K05 Meus kits

<a href="../assets/telas/K05.png"><img src="../assets/telas/K05.png" alt="K05 · Meus kits: um cartão por cupom, com saldo de usos e quem usou" width="720"></a>

<a href="../assets/telas/K05-antes-abertura.png"><img src="../assets/telas/K05-antes-abertura.png" alt="K05 · Antes da abertura da venda de ingressos" width="720"></a>

<a href="../assets/telas/K05-regerado.png"><img src="../assets/telas/K05-regerado.png" alt="K05 · Código antigo Finalizado e novo código com 3 usos" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Um cupom por item do kit, com usos** (usuário, 04/12/2026): código único por kit vendido, com a quantidade de usos do item ou ilimitado (o Kit Expressar gera 2: 100% com 5 usos e X% com 10 usos). Cada uso vale **um** ingresso Inteira. Os usos podem ser gastos no mesmo pedido (vários ingressos com o mesmo código) ou em várias compras, até acabarem. Outro comprador do mesmo kit recebe outros códigos.
- **Quem usa:** qualquer pessoa com o código, com a própria conta de comprador (HU-001), até acabarem os usos. Pedido não pago ou expirado devolve os usos.
- **Último uso disputado** (usuário, 04/12/2026): dois pedidos confirmados ao mesmo tempo com o último uso — o servidor aceita só o primeiro, de forma atômica. O outro comprador vê "O último uso deste cupom acabou de ser usado em outro pedido. Seu pedido não foi feito; o ingresso continua no carrinho sem o cupom", com o resumo atualizado e as opções "Continuar sem o cupom" ou "Remover ingresso". Nada é cobrado.
- Cada cupom carrega a regra do item: desconto e validade. O cupom vale só na Inteira; na Meia, a tela mostra "Cupom não disponível para esta compra".
- No mesmo ingresso, o cupom de kit **não acumula** com outro cupom, e o pedido não mistura cupom de kit com cupom promocional. Ao tentar, o comprador vê "Cupom não disponível para esta compra". No mesmo pedido, cada ingresso Inteira recebe no máximo um cupom de kit; o mesmo código pode ir em vários ingressos, e códigos diferentes de kit podem ser combinados.
- Usos não gastos até o fim das vendas expiram (status Expirado), sem reembolso nem crédito, inclusive os de 100% (usuário, 04/12/2026).
- Em "Meus kits", os cupons **Disponíveis** ficam em destaque, no topo, com **Usar cupom** como ação principal; usados, expirados e cancelados ficam abaixo. "Usar cupom" abre a compra normal com o código preenchido. Se a venda de ingressos ainda estiver fechada, o botão dá lugar a "A venda de ingressos abre em DD/MM às HH:MM", quando a data é conhecida (matriz de UX do comprador, 04/12/2026). O titular também pode enviar o código a outras pessoas. Quem recebe precisa ter a própria conta de comprador para usar (HU-001).
- Em "Meus kits" o titular vê cada cupom com o saldo de usos (ex.: "2 de 5 usados · restam 3"), a situação (Disponível, Desconto a definir — só antes da abertura da venda de ingressos, Esgotado, Expirado, Cancelado, Finalizado — substituído por outro código, HU-183) e a lista de usos (data, quem usou, sessão e pedido), pode copiar o código ou o link de compra com o cupom aplicado (HU-134), enviar por e-mail/WhatsApp e baixar a lista em CSV/PDF.
- **Cupom vazado ou com problema:** o comprador não cancela nem troca cupom. "Meus kits" mostra "Problema com um cupom? Fale com a organização", com o contato da produtora. O administrador resolve com **Regerar** (HU-183): o código antigo fica **Finalizado** e um novo código com os usos restantes vai para a conta do titular (usuário, 04/12/2026).
- **Lembrete de usos restantes** (usuário, 04/12/2026): e-mail automático ao titular **7 dias e 1 dia antes do fim das vendas** de ingressos, com cada código Disponível, os usos restantes e o link de compra com o cupom aplicado. Não envia se não houver usos restantes. O modelo do e-mail fica em Configurações (HU-173).
- O código usa o prefixo definido no cadastro do kit (ex.: `EXPR26-G4T7K`), sem permitir adivinhar outros códigos.

### HU-165 — Aplicar cupons de kit na compra de ingressos · M · NV
**Como** comprador que recebeu um cupom de kit, **quero** incluí-lo na tela de compra ao comprar meu ingresso, **para** ter o desconto do kit.

<!-- telas -->
**Tela no protótipo:** K06 Compra de ingressos

<a href="../assets/telas/K06.png"><img src="../assets/telas/K06.png" alt="K06 · Comprar com cupom do kit" width="720"></a>

<a href="../assets/telas/K07-meia.png"><img src="../assets/telas/K07-meia.png" alt="K07 · Cupom de kit na Meia: Cupom não disponível para esta compra" width="720"></a>

<a href="../assets/telas/K07-deslogado.png"><img src="../assets/telas/K07-deslogado.png" alt="K07 · Cupom do link guardado no carrinho até entrar" width="720"></a>

<a href="../assets/telas/K06-gratuito.png"><img src="../assets/telas/K06-gratuito.png" alt="K06 · Total R$ 0,00: Confirmar ingresso" width="720"></a>

<a href="../assets/telas/K06-varios-cupons.png"><img src="../assets/telas/K06-varios-cupons.png" alt="K06 · 3 Inteiras com o mesmo cupom de 100%; total R$ 0,00" width="720"></a>

<a href="../assets/telas/K06-esgotado.png"><img src="../assets/telas/K06-esgotado.png" alt="K06 · Sábado esgotado, sugestão de domingo" width="720"></a>

<a href="../assets/telas/K06-confirmado.png"><img src="../assets/telas/K06-confirmado.png" alt="K06 · Compra confirmada: Ver meus ingressos" width="720"></a>

<a href="../assets/telas/K06-visitante.png"><img src="../assets/telas/K06-visitante.png" alt="K06 · Carrinho do visitante: cupom e continuar pedem login" width="720"></a>

<a href="../assets/telas/K06-cinco.png"><img src="../assets/telas/K06-cinco.png" alt="K06 · 5 ingressos com 2 cupons: 100% em 3 Inteiras, 20% em 1 e 1 sem cupom; total R$ 144,00" width="720"></a>

<a href="../assets/telas/K06-sem-usos.png"><img src="../assets/telas/K06-sem-usos.png" alt="K06 · Cupom de kit sem usos restantes" width="720"></a>

<a href="../assets/telas/K06-ultimo-uso.png"><img src="../assets/telas/K06-ultimo-uso.png" alt="K06 · Último uso usado em outro pedido: nada cobrado, ingresso sem o cupom" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
```gherkin
Cenário: Comprar cinco ingressos em um único pedido com quatro cupons
Dada a sessão de domingo disponível e a Inteira a R$ 80,00, sem taxa de conveniência
Quando o comprador seleciona cinco Inteiras na tela Compra
E aplica o cupom de 100% em três ingressos e o cupom de 20% em um, deixando o quinto ingresso sem cupom
Então o resumo mostra subtotal de R$ 400,00, desconto de R$ 256,00 e total de R$ 144,00
E o pagamento é feito uma única vez pelo saldo do pedido
E, após confirmar o pagamento, são emitidos cinco ingressos e são gastos 3 usos do cupom de 100% e 1 uso do cupom de 20%

Cenário: Comprar ingresso com cupom de valor
Dado a venda de ingressos aberta e a Inteira a R$ 80,00
E um cupom de kit de R$ 70,00, ainda não usado
Quando a compradora escolhe na tela de compra a sessão e 1 Inteira
E inclui o código do cupom no campo "Cupom"
Então o resumo mostra R$ 80,00 − R$ 70,00 = R$ 10,00, sem taxa de conveniência
E ao confirmar o pagamento o cupom passa a "Usado", vinculado ao pedido e ao participante

Cenário: Comprar ingresso com cupom gratuito do Kit Expressar
Dado um cupom de 100% do Kit Expressar, ainda não usado
Quando o comprador escolhe 1 Inteira (R$ 80,00) de domingo na tela de compra e inclui o cupom
Então o pedido sai por R$ 0,00 e o botão é "Confirmar ingresso", sem etapa de pagamento
E o ingresso de domingo aparece "Disponível" em Meus ingressos, com "Abrir ingresso"

Cenário: Link do cupom antes da abertura da venda de ingressos
Dado a venda de ingressos agendada para 10/11 às 10:00
Quando o titular abre o link do cupom em 25/10
Então a tela mostra "A venda de ingressos abre em 10/11 às 10:00"
E o cupom continua Disponível

Cenário: Link do cupom sem estar logado
Dado um comprador não logado com o link do cupom EXPR26-G4T7K
Quando ele entra na conta
Então volta à tela de compra com o cupom EXPR26-G4T7K preenchido

Cenário: Sessão esgotada
Dado o sábado 19/12 esgotado e o domingo 20/12 com 235 lugares
Quando o comprador abre a compra com um cupom de kit
Então o sábado aparece "Esgotado" e a tela sugere o domingo
E o cupom continua Disponível

Cenário: Cupom de kit na Meia
Dado um cupom do Kit Expressar, ainda não usado
Quando o comprador escolhe 1 Meia na tela de compra e inclui o cupom
Então a tela mostra "Cupom não disponível para esta compra"
E o cupom continua "Disponível"

Cenário: Cupom de kit com cupom comum
Dado o cupom comum "EXPR10-K7P2" aplicado na tela de compra
Quando o comprador inclui também um cupom do Kit Expressar
Então a tela mostra "Cupom não disponível para esta compra"
E o cupom de kit não é aplicado

Cenário: Comprar ingresso com cupom de X% do Kit Expressar
Dado um cupom de 20% do Kit Expressar, ainda não usado
Quando a compradora escolhe 1 Inteira (R$ 80,00) na tela de compra e inclui o cupom
Então o resumo mostra R$ 80,00 − 20% = R$ 64,00, sem taxa de conveniência
```
- A tela **Compra** atende pedidos com ou sem cupons. Cada ingresso pode receber um cupom elegível distinto ou permanecer sem cupom no mesmo pedido. O link do cupom abre essa tela com o código já preenchido.
- **Compra em 3 etapas** (usuário, 04/12/2026), com o total visível em todas e **Voltar** para editar o pedido:
  1. **Ingressos:** sessão com disponibilidade, tipo e quantidade, "Tenho um cupom" em cada Inteira e resumo com subtotal, desconto, taxa e total; o desconto aparece no resumo assim que o cupom é aplicado. Botão "Continuar com N ingressos".
  2. **Participantes:** nome e e-mail de cada ingresso (HU-051), com "Usar meus dados" no primeiro e o aviso "Enviaremos cada ingresso para o e-mail do participante". Botão "Ir para pagamento".
  3. **Pagamento:** Pix ou cartão, conforme os meios aceitos (HU-053, HU-054), com o total visível. Total R$ 0,00: sem meio de pagamento; o botão é **Confirmar ingresso** (HU-120).
- Confirmado o pagamento, a tela muda para **Compra confirmada** com **Ver meus ingressos** (HU-060).
- **Login e carrinho** (usuário, 04/12/2026): o visitante pode escolher a sessão e adicionar ingressos ao carrinho sem entrar. Para **aplicar cupom** ou **continuar** para os participantes e o pagamento, precisa entrar ou criar a conta (HU-001) e volta à Compra com o carrinho como estava. O carrinho fica gravado na conta e é encontrado ao voltar. O carrinho do visitante não reserva lugar; a reserva começa quando o comprador logado continua da etapa 1 (HU-050).
- Quem abre o link do cupom sem estar logado entra ou cria a conta e volta à Compra com o cupom preenchido.
- A tela de compra mostra a disponibilidade de cada sessão e, no resumo, Inteira, desconto aplicado e total (matriz de UX do comprador, 04/12/2026).
- **Total R$ 0,00:** a etapa de pagamento só mostra o resumo e o botão **Confirmar ingresso**, sem meio de pagamento; o comprador vai direto ao ingresso pronto (HU-120, HU-060).
- **Sessão esgotada:** a sessão aparece como "Esgotada" e a tela sugere a outra sessão, se tiver lugares (ex.: "Domingo 20/12 tem 235 lugares"). O cupom continua Disponível.
- Quem usa o cupom pode ser o titular do kit ou qualquer pessoa que recebeu o código; o cupom fica vinculado à conta de quem comprou o ingresso.
- Cada uso do cupom vale **1 ingresso Inteira** do espetáculo, em qualquer lugar. O mesmo código entra em vários ingressos do pedido até o saldo, e o resumo mostra quantos usos restam (ex.: "usa 1 de 3 restantes"). Sem saldo: "Este cupom não tem mais usos (5 de 5 usados)" (usuário, 04/12/2026).
- O desconto percentual incide sobre o **preço do ingresso no momento da compra** (lote vigente) (usuário, 04/12/2026).
- Mensagens claras para cupom sem usos restantes, expirado, fora do período ou de outro evento.
- Pedido não pago ou expirado devolve o cupom ao status "Disponível".
- O participante do ingresso comprado com cupom pode ser diferente do titular do kit.
- O cupom vale para qualquer sessão do evento (HU-015): com mais de uma sessão, quem compra escolhe a sessão na tela de compra.
- Ingresso comprado com cupom de kit **não tem taxa de conveniência**, qualquer que seja o desconto.
- Sem reserva de lugar: o titular compra junto com o público e senta em qualquer lugar.

### HU-167 — Painel de kits · M · NV
**Como** administrador, **quero** acompanhar os kits vendidos e o uso dos cupons, **para** controlar o valor pago, os descontos e os descontos pendentes.

<!-- telas -->
**Tela no protótipo:** K01 Kits do evento · E01 Painel do evento: visão geral

<a href="../assets/telas/K01.png"><img src="../assets/telas/K01.png" alt="K01 · Kits do evento" width="720"></a>

<a href="../assets/telas/K01-filtro.png"><img src="../assets/telas/K01-filtro.png" alt="K01 · Filtro por evento e "Desconto pendente"" width="720"></a>

<a href="../assets/telas/K01-salvo.png"><img src="../assets/telas/K01-salvo.png" alt="K01 · Kit salvo com venda fechada" width="720"></a>

<a href="../assets/telas/E01.png"><img src="../assets/telas/E01.png" alt="E01 · Painel do evento: visão geral" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E01 Painel do evento · K01 Kits do evento

<a href="../assets/telas/adm/E01.png"><img src="../assets/telas/adm/E01.png" alt="E01 · Painel do evento (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/K01.png"><img src="../assets/telas/adm/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Por kit: vendidos, valor pago, cupons gerados e usos (gerados, gastos, restantes, com desconto a definir e expirados), e desconto total concedido. Kit com mais de um item mostra o uso por item (ex.: Kit Expressar: usos do cupom de 100% e do cupom de X%).
- Filtro por titular e exportação CSV. **Buscar cupom** pelo código leva à ficha do cupom (HU-183).
- **Vendas do kit** (revisão do administrador dos kits, 04/12/2026): ao abrir um kit, a lista de pedidos mostra pedido, titular, data, situação (Aguardando pagamento, Pago, Sem cobrança, Estornado) e os usos dos cupons. Ações: reenviar o e-mail dos cupons (HU-175), abrir a ficha do cupom (HU-183) e reembolsar o kit, só sem nenhum uso (HU-082).
- Kits emitidos sem cobrança (HU-035) contam como vendidos e aparecem indicados à parte ("121 vendidos · 3 sem cobrança"), com R$ 0,00 no valor pago.
- Filtros por evento e por situação (Todas, À venda, Venda fechada, Desconto pendente), com contagem; os filtros se mantêm ao abrir e fechar o cadastro. Cada linha mostra o selo da venda ("À venda" ou "Venda fechada"), o selo "Desconto pendente" quando houver (os dois podem aparecer juntos, usuário 04/12/2026), e o botão "Abrir venda"/"Fechar venda". Os totais acompanham o filtro.
- Destaque para kits com **desconto a definir** (HU-162), com quantos cupons aguardam e o aviso de que a venda de ingressos não abre enquanto houver pendência (ex.: Kit Expressar com X a definir).

### HU-168 — Kits na página do evento · M · NV
**Como** comprador, **quero** ver os kits públicos na página do evento, **para** comprar um pacote para meu grupo.

<!-- telas -->
**Tela no protótipo:** K04 Kits na página do evento

<a href="../assets/telas/K04.png"><img src="../assets/telas/K04.png" alt="K04 · Kits na página do evento" width="720"></a>

<a href="../assets/telas/K04-quantidade.png"><img src="../assets/telas/K04-quantidade.png" alt="K04 · Dois kits no mesmo pedido" width="720"></a>

<a href="../assets/telas/K04-encerrada.png"><img src="../assets/telas/K04-encerrada.png" alt="K04 · Venda de kits encerrada" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- Seção "Kits e pacotes" com composição, preço, economia em relação aos ingressos avulsos e validade dos cupons.
- O cartão do kit mostra o **preço total**, os **cupons com os usos** (Kit Expressar: "2 cupons: 100% para 5 ingressos + 20% para 10 ingressos"; com o percentual a definir, "desconto a definir antes da abertura da venda de ingressos") e a **janela de uso** dos cupons (da abertura da venda de ingressos até o fim das vendas) (matriz de UX do comprador, 04/12/2026).
- Desde o início fica claro que **comprar o kit libera cupons, não ingressos**: "O kit não reserva lugar. Cada uso do cupom compra 1 ingresso Inteira na sessão que você escolher." O ingresso com QR Code só existe depois da compra para uma sessão (HU-165).
- Kit esgotado ou fora do período de venda aparece como tal, por texto.
- O comprador pode comprar **mais de um kit no mesmo pedido**, até o estoque do kit; recebe os cupons de cada kit (ex.: 2 Kits Expressar = 4 cupons, 2 de 100% com 5 usos e 2 de 20% com 10 usos) (usuário, 04/12/2026).
- "Comprar kit" leva ao login quando o comprador não está logado e volta ao mesmo kit depois de entrar (HU-001, HU-002).
- Antes de pagar, o comprador vê o resumo do kit: cupons que vai receber (ex.: 100% com 5 usos + 20% com 10 usos), que cada uso vale 1 Inteira em qualquer sessão, a partir de quando os cupons podem ser usados (abertura da venda de ingressos), o preço sem taxa e a regra de reembolso (só se nenhum cupom for usado).

### HU-181 — Abrir e fechar a venda de kits e de ingressos · M · NV
**Como** produtor, **quero** controlar separadamente quando a venda de kits e a venda de ingressos estão abertas, manualmente ou por data, **para** vender os kits primeiro e fazer caixa antes de contratar o espetáculo.

> Origem: processo da Escola de Dança Expressar (cliente foco, 03/12/2026). Normalmente a venda de kits abre cerca de 90 dias antes do espetáculo e dura cerca de 30 dias; depois abre a venda de ingressos, 30 a 40 dias antes (usuário, 04/12/2026). **O calendário não é fixo**: o administrador decide (decisão de 03/12/2026). Como a venda de kits vem antes, o ingresso não precisa estar cadastrado para publicar o evento e vender kits.

<!-- telas -->
**Tela no protótipo:** E01 Painel do evento · Página e vendas

<a href="../assets/telas/E01-lancamento.png"><img src="../assets/telas/E01-lancamento.png" alt="E01 · Lançamento: página publicada, vendas agendadas" width="720"></a>

<a href="../assets/telas/E01-so-kits.png"><img src="../assets/telas/E01-so-kits.png" alt="E01 · Abrir só a venda de kits" width="720"></a>

<a href="../assets/telas/E01-bloqueio.png"><img src="../assets/telas/E01-bloqueio.png" alt="E01 · Antes de publicar: motivos que impedem abrir as vendas" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- O evento tem dois controles independentes: **Venda de kits** e **Venda de ingressos**. Cada um tem dois modos:
  - **Manual:** botões "Abrir venda" e "Fechar venda", que valem na hora.
  - **Por data:** início e fim (data e hora). A venda abre e fecha sozinha nesses horários (HU-147).
- O administrador pode trocar de modo a qualquer momento. Um "Fechar venda" manual vale mesmo dentro do período agendado, até alguém abrir de novo ou mudar o modo.
- "Abrir venda" manual é permitido mesmo depois do fim do período agendado; só é bloqueado quando o evento ainda é rascunho (usuário, 04/12/2026).
- As duas vendas podem estar abertas ao mesmo tempo, só uma ou nenhuma. O sistema não obriga os kits a abrirem antes dos ingressos.
- A **compra de ingressos com cupom de kit** segue a janela da venda de ingressos: é a mesma tela de compra. Com ela fechada, o link do cupom mostra quando a venda de ingressos abre (se houver data) ou "A venda de ingressos ainda não foi aberta". O titular do kit compra junto com o público.
- A página do evento mostra o estado de cada venda: "Kits à venda", "Ingressos a partir de DD/MM às HH:MM", "Vendas encerradas". Com as duas vendas fechadas e sem data, o evento publicado mostra só as informações e "Vendas em breve".
- Kits vendidos continuam válidos quando a venda de kits fecha. Fechar a venda de kits não fecha a compra com cupom.
- Quando a venda de ingressos abre pela primeira vez, cada titular de kit com usos restantes recebe um e-mail com o link de "Meus kits" (HU-164).
- Cada abertura e cada fechamento, manual ou automático, fica registrado na auditoria (HU-113) com quem fez e a hora.
- Qualquer pessoa com o link compra o kit; não há validação de matrícula de aluno.
- O painel do evento (E01) mostra três cartões separados: **Página do evento** (publicada, data e link), **Venda de kits** e **Venda de ingressos** (aberta/fechada, modo, datas e botão Abrir/Fechar venda). O estado não depende só de cor: cada cartão tem o selo **Agendada**, **Aberta** ou **Fechada** e uma linha em texto com a data (ex.: "Fechada · abre em 10/11 às 10:00 (agendada)"). Agendada = fechada agora e abre sozinha na data. O botão "Abrir só a venda de kits" abre os kits sem mexer nos ingressos.
- Quando uma venda não pode abrir, o cartão mostra "Não pode abrir: …" com o motivo (ex.: "conta de recebimento não testada", "nenhum ingresso cadastrado", "Kit Expressar 2026 com desconto a definir"), o link para corrigir e o botão de abrir desativado.
- Abrir a venda de kits exige ao menos 1 kit e a conta de recebimento testada; abrir a venda de ingressos exige ao menos 1 ingresso ativo, nenhum kit com desconto a definir (HU-162) e, se houver ingresso pago, a conta de recebimento (HU-012). Na data agendada, se faltar algum requisito, a venda não abre e o painel avisa o administrador; abre quando o requisito for resolvido (usuário, 04/12/2026).

```gherkin
Cenário: Fechar a venda de kits manualmente dentro do período agendado
  Dado a venda de kits por data de 20/09 a 20/10
  Quando o administrador clica em "Fechar venda" em 10/10
  Então a página do evento deixa de vender kits
  E os cupons já vendidos continuam válidos
  E a auditoria registra o fechamento manual

Cenário: Cupom de kit antes de a venda de ingressos abrir
  Dado a venda de ingressos agendada para 10/11 às 10:00
  E um cupom de kit de R$ 70,00 comprado em 25/09
  Quando o titular abre o link do cupom em 01/11
  Então a página informa "A venda de ingressos abre em 10/11 às 10:00; use o cupom na tela de compra"
  E nenhuma compra é feita

Cenário: Abrir a venda de ingressos manualmente
  Dado a venda de ingressos no modo manual e fechada
  Quando o administrador clica em "Abrir venda"
  Então a compra de ingressos, com ou sem cupom de kit, fica disponível na hora
  E cada titular de kit com usos restantes recebe o e-mail "A venda de ingressos abriu: use seus cupons na tela de compra", com o link de "Meus kits"
```

### HU-183 — Regerar cupom de kit vazado · M · NV
**Como** administrador ou produtor, **quero** substituir um cupom de kit que vazou por um código novo com os usos que faltam, **para** proteger o titular sem perder o saldo dele.

> Decisão do usuário (04/12/2026): "O administrador busca o cupom vazado, clica em Regerar, informa o motivo; o novo cupom é gerado com os usos faltantes e o antigo é Finalizado."

<!-- telas -->
**Tela no protótipo:** K08 Buscar cupom e Regerar

<a href="../assets/telas/K08.png"><img src="../assets/telas/K08.png" alt="K08 · Buscar cupom de kit: usos, titular e Regerar" width="720"></a>

<a href="../assets/telas/K08-regerar.png"><img src="../assets/telas/K08-regerar.png" alt="K08 · Regerar cupom: consequências e motivo obrigatório" width="720"></a>

<a href="../assets/telas/K08-regerado.png"><img src="../assets/telas/K08-regerado.png" alt="K08 · Código antigo Finalizado e novo com os usos restantes" width="720"></a>

<a href="../assets/telas/K05-regerado.png"><img src="../assets/telas/K05-regerado.png" alt="K05 · Meus kits depois da regeração" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Quem regera:** Administrador e Produtor (HU-005) (usuário, 04/12/2026). Financeiro e Portaria não veem o botão.
- **Buscar cupom** (Kits): pelo código, mostra kit, titular (nome e e-mail mascarado), desconto, usos ("2 de 5 usados · restam 3"), situação e a lista de usos (data, quem usou, sessão e pedido).
- **Regerar** abre um diálogo com o efeito: o código antigo fica **Finalizado** e não aceita novos usos; os usos já feitos e os ingressos emitidos continuam válidos; um código novo, com os usos restantes, vai para a conta do titular, que recebe e-mail.
- **Motivo** obrigatório; sem ele, o botão "Regerar cupom" fica desativado.
- Uso em pedido aguardando pagamento já conta como usado (fica reservado). Com o código antigo: se o pedido for pago, o uso vale; se expirar, o uso volta para o código novo.
- O código antigo mostra "Finalizado · substituído por <novo código> em DD/MM por <usuário>"; em "Meus kits" (HU-164) o titular vê o antigo como Finalizado e o novo como Disponível.
- Só cupom com usos restantes pode ser regerado; Esgotado, Expirado, Cancelado e Finalizado não mostram o botão.
- A regeração fica na auditoria (HU-113) com quem fez, a hora, o motivo, o código antigo e o novo.

```gherkin
Cenário: Regerar cupom vazado
  Dado o cupom EXPR26-A3F8L (100%) com 2 de 5 usos feitos
  Quando o administrador busca o código, clica em "Regerar" e informa o motivo "Código divulgado em grupo de WhatsApp"
  Então EXPR26-A3F8L fica "Finalizado" e recusa novos usos
  E um novo código com 3 usos de 100% vai para a conta do titular, com e-mail
  E os 2 ingressos já emitidos continuam válidos
  E a auditoria registra o motivo, o código antigo e o novo
```

### HU-182 — Caixa antecipado dos kits · M · NV
**Como** produtor, **quero** ver quanto os compradores já pagaram pelos kits, por data, **para** planejar as contratações do espetáculo (local, iluminação, som) antes da venda de ingressos.

**Critérios de aceite**
- O painel financeiro (HU-080) separa os kits dos ingressos avulsos.
- Para os kits, mostra: kits vendidos, **valor pago** pelos compradores e reembolsos, por data.
- O caixa mostra sempre o valor pago (usuário, 04/12/2026). Descontos e taxas do banco vêm do extrato do banco e não entram no produto: não há líquido de taxas nem parcelas futuras a receber.
- Mostra os usos restantes dos cupons (por desconto), para a escola estimar a procura; cupom com usos ilimitados aparece à parte, sem total. Eles valem para qualquer sessão; o painel compara o total com a capacidade livre de cada sessão (HU-015). É só informação: nenhum lugar fica reservado.
- Exportação em CSV dos valores pagos dos kits por data.

---

## EP15 — Cadastros da administração

> Cadastros base que a produtora configura uma vez e todos os eventos reaproveitam. Os exemplos citados (categorias, tipos de entrada, modelos) são **configurações de exemplo**: o administrador pode criar, renomear e inativar os seus.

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
- Ao criar ingresso no evento (HU-030, HU-144) o produtor escolhe os tipos de entrada (no assistente, como botões de "Tipos de meia aceitos" no formulário do ingresso); o preço da meia é calculado pela regra. Um evento pode não ter meia (ex.: só inteira, ou evento gratuito).
- Só alerta, sem bloquear, se a soma dos ingressos da cota de meia ficar abaixo de 40% dos disponíveis. O máximo de Meias do ingresso começa vazio (HU-032).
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
- Modelos de exemplo: confirmação do pedido com ingresso, aguardando pagamento, Pix expirado, boleto emitido, lembrete antes do evento, evento adiado, evento cancelado, reembolso concluído, cupons do kit, desconto de kit definido, lembrete de usos restantes do kit (7 e 1 dia antes do fim das vendas, HU-164), cortesia, convite da equipe.
- Variáveis entre chaves, com lista de apoio na tela: `{nome}`, `{evento}`, `{data}`, `{local}`, `{link_ingresso}`, `{codigo_pedido}`, `{cupons}`, `{cupons_restantes}`, `{fim_vendas}`, `{linha_digitavel}`.
- Pré-visualização com dados de exemplo e "Enviar teste para mim".
- Modelos de sistema podem ser editados, mas não excluídos; "Restaurar texto padrão".
- Log de envio por destinatário (HU-091).
- O preview valida variáveis do tipo de mensagem e identifica as desconhecidas. O envio de teste vai ao endereço do usuário autenticado e não altera os envios programados.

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

<a href="../assets/telas/P04.png"><img src="../assets/telas/P04.png" alt="P04 · Confirmar sessão" width="720"></a>

<a href="../assets/telas/P06.png"><img src="../assets/telas/P06.png" alt="P06 · Equipe: ativos, revogados e validade" width="720"></a>

<a href="../assets/telas/P08.png"><img src="../assets/telas/P08.png" alt="P08 · Testar leitor (modo de teste)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): E06 Equipe da portaria · P01 Check-in

<a href="../assets/telas/adm/E06.png"><img src="../assets/telas/adm/E06.png" alt="E06 · Equipe da portaria (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/P01.png"><img src="../assets/telas/adm/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- No evento: lista de usuários com perfil Portaria (HU-005) e, se houver, o portão de cada um (portões: Release 2).
- Acesso pelo link do evento + login do usuário; um QR na tela facilita abrir no celular.
- Teste do leitor antes do evento com um ingresso de teste que não conta presença.
- O acesso da Portaria ao evento termina 24 h depois do fim do evento.
- Um operador revogado perde acesso ao evento na próxima requisição, inclusive com a tela aberta.
- **Equipe:** o responsável vê evento, sessão, operadores ativos e revogados e a validade de cada acesso (revisão da portaria, 04/12/2026).
- **Testar leitor (modo de teste):** faixa "Modo de teste · não conta presença" sempre visível; simula ingresso válido, já utilizado, de outra sessão e de Meia. O teste não altera presença, Ocorrências reais nem relatórios.
- **Ocorrências:** recusas e falhas por sessão, com hora, código do ingresso, motivo, operador e origem. Desfazer entrada fica para a Release 2 (HU-077).

### HU-177 — Regras gerais dos cadastros · M · NV
**Como** administrador, **quero** que todos os cadastros sigam as mesmas regras, **para** não perder histórico nem quebrar eventos já vendidos.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../prototipo/administracao.html)): A01 Locais · A02 Tipos de entrada · A01 (editar) Formulário de novo cadastro

<a href="../assets/telas/adm/A01.png"><img src="../assets/telas/adm/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A02.png"><img src="../assets/telas/adm/A02.png" alt="A02 · Tipos de entrada (administracao.html)" width="720"></a>

<a href="../assets/telas/adm/A01-editar.png"><img src="../assets/telas/adm/A01-editar.png" alt="A01-editar · Formulário de novo cadastro (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Situação Ativo / Inativo. Registro em uso (por evento, pedido, cupom ou kit) **não é excluído**, só inativado; inativo não aparece para novas escolhas, mas continua nos históricos.
- Nome único por cadastro (sem diferenciar maiúsculas e acentos).
- Lista com busca, filtro por situação e ordenação; formulário em painel lateral; "Salvar" só habilitado com os obrigatórios preenchidos; mensagem de erro junto ao campo.
- Criação, alteração e inativação registradas na auditoria (HU-113).
- Permissão de cada cadastro conforme a matriz de perfis (HU-005).
- Aplicar a unicidade normalizada aos catálogos com chave de nome, no escopo da produtora ou do cadastro pai. Clientes, pedidos e versões usam identificadores próprios. Disputas por duplicidade mantêm os campos preenchidos e mostram o erro no formulário. Inativar exige confirmação com indicação dos vínculos. Reativar revalida as regras atuais.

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
