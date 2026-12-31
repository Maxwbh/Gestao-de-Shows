# HU-012 — Publicar evento · M · SY

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** publicar o evento, **para** que ele apareça na vitrine e aceite vendas.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar · T07 Evento publicado

<a href="../../../imagens/prototipo/T05.png"><img src="../../../imagens/prototipo/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../../../imagens/prototipo/T07.png"><img src="../../../imagens/prototipo/T07.png" alt="T07 · Evento publicado" width="720"></a>

<a href="../../../imagens/prototipo/T05-idealizado.png"><img src="../../../imagens/prototipo/T05-idealizado.png" alt="T05 · Publicar na fase de kits, sem data e local" width="720"></a>

<a href="../../../imagens/prototipo/T06-idealizado.png"><img src="../../../imagens/prototipo/T06-idealizado.png" alt="T06 · Prévia da página com Data e local a definir" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Publicar não exige ingresso nem conta: só nome e categoria, ao menos 1 imagem e sessões válidas, revalidados no servidor. Publicar e abrir as vendas são controles separados; publicado com as vendas fechadas, a página mostra "Vendas em breve" ou a próxima abertura. Público ou só por link. A página pública abre em `/e/<slug>/`. Em 10/12/2026: junto ao botão, o quadro "Se publicar agora" diz onde a página fica visível, o que acontece com cada venda e se o público já poderá comprar; muda sem salvar ao trocar as opções. Em 11/12/2026: evento só idealizado publica só com o nome e a página mostra "Data e local a definir".

<a href="../../../imagens/aplicacao/APP-17-publicado.png"><img src="../../../imagens/aplicacao/APP-17-publicado.png" alt="Seu evento está no ar" width="720"></a>
<a href="../../../imagens/aplicacao/APP-18-pagina-do-evento.png"><img src="../../../imagens/aplicacao/APP-18-pagina-do-evento.png" alt="Página pública do evento" width="720"></a>
<a href="../../../imagens/aplicacao/APP-33-efeito-da-publicacao.png"><img src="../../../imagens/aplicacao/APP-33-efeito-da-publicacao.png" alt="Efeito da publicação junto ao botão" width="720"></a>
<a href="../../../imagens/aplicacao/APP-36-pagina-data-e-local-a-definir.png"><img src="../../../imagens/aplicacao/APP-36-pagina-data-e-local-a-definir.png" alt="Página de evento com data e local a definir" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): T01 Meus eventos

<a href="../../../imagens/prototipo-administracao/T01.png"><img src="../../../imagens/prototipo-administracao/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Publicar não exige ingresso** (decisão do usuário, 04/12/2026): a venda de kits vem antes da venda de ingressos, então o evento pode ser publicado e vender kits sem ingresso cadastrado. Para publicar na fase de kits, basta o nome do evento. A categoria Base pode ser preenchida pelo sistema e a capa pode ser adicionada depois. Na publicação com sessões já cadastradas, a categoria e ao menos uma imagem são exigidas. Evento já publicado só com o nome não sai do ar ao receber as sessões sem imagem: a falta de imagem impede só a abertura da venda de ingressos (usuário, 10/12/2026). **data, local e capacidade não são exigidos** (usuário, 10/12/2026), porque o evento pode estar só idealizado na venda de kits ([HU-010](HU-010-criar-evento.md)). Sessões informadas precisam ser válidas. Para abrir a venda de kits: ao menos 1 kit e a conta de recebimento configurada e testada ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). Para abrir a venda de ingressos: local e ao menos 1 sessão válida com a capacidade do evento no local, ao menos 1 imagem, ao menos 1 ingresso ativo, nenhum kit com desconto a definir ([HU-162](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)) e, se houver ingresso pago, a conta de recebimento.
- Publicar a página e abrir as vendas são controles separados (como no Odoo: publicar no site é um controle próprio). Publicado com as duas vendas fechadas, o evento mostra só as informações e "Vendas em breve" (ou a data da próxima abertura, se agendada, [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
- **Efeito da ação junto ao botão** (revisão de UX, 10/12/2026): antes do clique, a tela responde "Se eu publicar agora, alguém já pode comprar?". Ex.: "A página ficará visível na vitrine e para quem tiver o link. A venda de kits fica fechada. A venda de ingressos fica fechada até resolver: nenhum ingresso cadastrado. Ninguém poderá comprar ainda: a página só informa o evento." Com agendamento, a frase traz a data exata ("Em 03/12/2026 10:00, a página ficará visível…") e cada venda mostra a data de abertura ou o requisito pendente. O caminho **Configurar depois → Revisar → Publicar** publica a página sem ingresso ([HU-140](HU-140-assistente-de-criacao-em-etapas.md)).
- `Pré-visualizar` é ação secundária e o cupom de lançamento é opcional ([HU-130](../EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)).
- **Página sem data e local** (usuário, 10/12/2026): mostra "Data e local a definir" no lugar das sessões, com o texto "A data e o local serão anunciados depois da venda dos kits." Na vitrine, o evento aparece com "Data a definir" e fica depois dos eventos com data. Quando a primeira sessão é cadastrada, a página passa a mostrar as sessões ([HU-015](HU-015-multiplas-sessoes.md)).
- Opção de visibilidade: **público** (vitrine e busca) ou **privado** (acessível só por link).
- Gera URL amigável (slug) única.
