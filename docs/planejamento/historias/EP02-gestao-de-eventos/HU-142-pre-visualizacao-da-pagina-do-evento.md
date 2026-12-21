# HU-142 — Pré-visualização da página do evento · M · SY

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** ver a página do evento exatamente como o comprador verá (desktop e celular), **para** conferir antes de publicar.

<!-- telas -->
**Tela no protótipo:** T06 Pré-visualização

<a href="../../../imagens/prototipo/T06.png"><img src="../../../imagens/prototipo/T06.png" alt="T06 · Pré-visualização" width="720"></a>

<a href="../../../imagens/prototipo/T06-celular.png"><img src="../../../imagens/prototipo/T06-celular.png" alt="T06 · Pré-visualização no celular" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Pré-visualizar` em todas as etapas; faixa "Pré-visualização — não publicado", compra desativada, link para a equipe (só quem é da equipe abre), modo Computador ou Celular (moldura de 390 px), carrossel, sessões com lugares, estado das vendas e preços com o cupom. Falta a troca automática do carrossel. No celular, a página mostra título e local, depois as sessões (uma por linha) e os preços, e só então a descrição; a política fica em `Ver política de cancelamento`, com o aviso de que o aceite é pedido na compra (`T06-celular`).

<a href="../../../imagens/aplicacao/APP-14-previa.png"><img src="../../../imagens/aplicacao/APP-14-previa.png" alt="Prévia no computador" width="720"></a>
<a href="../../../imagens/aplicacao/APP-15-previa-celular.png"><img src="../../../imagens/aplicacao/APP-15-previa-celular.png" alt="Prévia no celular" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Botão "Pré-visualizar" disponível em qualquer etapa.
- A prévia tem um aviso fixo "Pré-visualização — não publicado" e não permite compra.
- O topo da página mostra o **carrossel** com as imagens na ordem definida no Básico (capa primeiro), com setas, pontos e troca automática opcional; os preços mostram o cupom de lançamento só no tipo em que ele vale ([HU-130](../EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md)).
- Link de prévia compartilhável com a equipe (só para usuários da equipe).
- Alternância **Computador / Celular** na prévia; no modo celular a página aparece numa moldura de 390 px.
- A prévia mostra o estado das vendas ("Vendas em breve", "Kits à venda de … a …", "Ingressos a partir de …") e a lista de sessões com a disponibilidade, antes da escolha entre Inteira e Meia.
