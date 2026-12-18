# HU-007 — Conta de recebimento e meios de pagamento · M · NV

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** administrador do sistema, **quero** configurar a conta de recebimento, os meios de pagamento aceitos e o parcelamento, e testar a conexão, **para** que as vendas caiam direto na conta da produtora.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../../../imagens/prototipo/S02.png"><img src="../../../imagens/prototipo/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (15/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Configurações › Conta de recebimento, só para o Administrador: banco, dados da conta, chave Pix, credenciais enviadas uma vez à Cobranca-API (fica só o token `bapi_`), meios por venda de kits e de ingressos, cartão só no C6 com a tabela de exemplo, senha para salvar, `Testar conexão` com Pix de R$ 0,01 e auditoria. Ainda sem o checkout do cartão e sem boleto (Release 2).

<a href="../../../imagens/aplicacao/APP-41-conta-de-recebimento.png"><img src="../../../imagens/aplicacao/APP-41-conta-de-recebimento.png" alt="Conta de recebimento" width="720"></a>

Desde 17/12/2026, o token `bapi_` fica cifrado no banco (Fernet, chave em `DJANGO_CHAVES_CIFRA`, com troca de chave por `recifrar_segredos`).
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S02 Conta de recebimento

<a href="../../../imagens/prototipo-administracao/S02.png"><img src="../../../imagens/prototipo-administracao/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Somente caminho On (API do banco) — decisão do usuário, 03/12/2026:** o sistema usa a Cobranca-API online, conectada à API do banco (OAuth2 + certificado). O caminho Off da Cobranca-API (19 bancos, boleto com arquivo CNAB, Pix com QR estático confirmado por conciliação) fica fora do produto.
- **Banco único:** um só banco recebe Pix, cartão e boleto (não há um banco por meio de pagamento). A lista traz só os bancos com API na Cobranca-API: C6 Bank (padrão e único com cartão), Sicoob, Inter e Itaú (o Itaú vem desligado na instalação da Cobranca-API e precisa ser ligado). Com outro banco que não o C6, a tela avisa "Cartão só disponível no C6" e o cartão fica desligado.
- **Dados da conta:** agência*, conta* (com dígito), convênio* (código de cobrança do banco), carteira* (carteira de cobrança do boleto) e chave Pix* do recebedor (titular: CNPJ da produtora). Vão para a Cobranca-API como dados da conta do banco escolhido.
- **Credenciais da conexão:** client ID*, client secret* e certificado da aplicação: arquivo .crt + .key, ou .pfx + senha; ambiente Sandbox ou Produção. As credenciais vão **uma única vez** para a Cobranca-API (`POST /credenciais`), que devolve um token opaco `bapi_…`; o Gestão de Shows guarda **só o token**. Client secret, chave e certificado **nunca** ficam no banco de dados do Gestão de Shows.
- **Certificado:** a tela mostra os metadados que a Cobranca-API devolve (CN/CNPJ, validade, dias restantes, ambiente), por exemplo "Conectado · token guardado · certificado válido até 15/11/2027". Faltando 30 dias para vencer, o administrador e o e-mail de contato são avisados; certificado vencido deixa a situação "Com erro".
- **Meios de pagamento aceitos, separados para kits e para ingressos (usuário, 04/12/2026):** o administrador liga ou desliga Pix, Cartão de crédito e Boleto separadamente para a venda de kits e para a venda de ingressos; pelo menos um ativo em cada. O checkout do kit e o do ingresso só mostram os meios ativos de cada venda. Todos usam o mesmo banco e a mesma credencial; parcelas e "sem juros até" do cartão valem para os dois.
- **Pix:** cobrança Pix dinâmica no banco único, com a chave Pix da conta; o banco avisa o pagamento na hora ([HU-121](../EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)). O QR expira junto com a reserva ([HU-112](../EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)).
- **Cartão de crédito:** só por **link de pagamento do C6** (checkout hospedado); o cartão não passa pelo Gestão de Shows. **Parcelas no máximo** de **1 a 12** (padrão 12) e **sem juros até** de **0 a 12**, nunca acima do máximo (padrão 6). 0 = todas as parcelas com acréscimo pago pelo comprador; igual ao máximo = todas sem juros, taxa do C6 absorvida pela produtora. A tela mostra a grade 1x a 12x com "sem juros", "com acréscimo" ou "—".
- **Boleto:** registrado pela API do banco único, com o convênio e a carteira da conta (sem escolha de banco própria); vencimento (padrão 1 dia útil) e aceitar até X dias antes do evento (padrão 7). Ver [HU-057](../EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md).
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
- Só o perfil Administrador vê e altera a conta; toda alteração exige a senha de novo e fica na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
- Se a Cobranca-API avisar falha de credencial, a situação passa a "Com erro" e o e-mail de contato é avisado.
