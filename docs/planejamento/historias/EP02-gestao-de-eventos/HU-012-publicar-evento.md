# HU-012 — Publicar evento · M · SY

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** publicar o evento, **para** que ele apareça na vitrine e aceite vendas.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar · T07 Evento publicado

<a href="../../../assets/telas/T05.png"><img src="../../../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../../../assets/telas/T07.png"><img src="../../../assets/telas/T07.png" alt="T07 · Evento publicado" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Publicar não exige ingresso nem conta: só nome e categoria, ao menos 1 imagem e sessões válidas, revalidados no servidor. Publicar e abrir as vendas são controles separados; publicado com as vendas fechadas, a página mostra "Vendas em breve" ou a próxima abertura. Público ou só por link. A página pública abre em `/e/<slug>/`, ainda sem compra.

<a href="../../../assets/app/APP-17-publicado.png"><img src="../../../assets/app/APP-17-publicado.png" alt="Seu evento está no ar" width="720"></a>
<a href="../../../assets/app/APP-18-pagina-do-evento.png"><img src="../../../assets/app/APP-18-pagina-do-evento.png" alt="Página pública do evento" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): T01 Meus eventos

<a href="../../../assets/telas/adm/T01.png"><img src="../../../assets/telas/adm/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Publicar não exige ingresso** (decisão do usuário, 04/12/2026): a venda de kits vem antes da venda de ingressos, então o evento pode ser publicado e vender kits sem ingresso cadastrado. Para publicar: nome e categoria, ao menos 1 imagem, local e ao menos 1 sessão válida. Para abrir a venda de kits: ao menos 1 kit e a conta de recebimento configurada e testada ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). Para abrir a venda de ingressos: ao menos 1 ingresso ativo, nenhum kit com desconto a definir ([HU-162](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)) e, se houver ingresso pago, a conta de recebimento.
- Publicar a página e abrir as vendas são controles separados (como no Odoo: publicar no site é um controle próprio). Publicado com as duas vendas fechadas, o evento mostra só as informações e "Vendas em breve" (ou a data da próxima abertura, se agendada, [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
- Opção de visibilidade: **público** (vitrine e busca) ou **privado** (acessível só por link).
- Gera URL amigável (slug) única.
