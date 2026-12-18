# HU-010 — Criar evento · M · SY/OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** criar um evento com nome, descrição rica, categoria, imagens (carrossel), classificação etária, local e sessões (data e horários), **para** divulgá-lo e vender ingressos.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico · T03 Assistente ⓶ Data e local · T04 Assistente ⓷ Ingressos · T05 Assistente ⓸ Revisar e publicar

<a href="../../../imagens/prototipo/T02.png"><img src="../../../imagens/prototipo/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<a href="../../../imagens/prototipo/T03.png"><img src="../../../imagens/prototipo/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<a href="../../../imagens/prototipo/T04.png"><img src="../../../imagens/prototipo/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../../../imagens/prototipo/T05.png"><img src="../../../imagens/prototipo/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Etapa 1 Básico do assistente: nome, classificação, descrição e imagens do carrossel; o evento nasce como rascunho.

<a href="../../../imagens/aplicacao/APP-03-basico.png"><img src="../../../imagens/aplicacao/APP-03-basico.png" alt="Etapa Básico com imagens" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): T01 Meus eventos

<a href="../../../imagens/prototipo-administracao/T01.png"><img src="../../../imagens/prototipo-administracao/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado que estou logado com perfil Administrador ou Produtor
Quando preencho os campos obrigatórios e salvo
Então o evento é criado no estágio "Rascunho"
E ele não aparece na vitrine pública
```
- **Evento idealizado** (usuário, 10/12/2026): o evento pode nascer só com o nome, sem data, local nem capacidade confirmados. Na Expressar, o dinheiro dos kits paga o espetáculo e só depois da venda dos kits a escola busca o local e a data que comportam o público esperado. Local, sessões e capacidade são opcionais para criar e publicar o evento e para vender kits; são obrigatórios para abrir a venda de ingressos ([HU-015](HU-015-multiplas-sessoes.md), [HU-143](HU-143-checklist-de-publicacao.md)).
- Imagens do evento: várias imagens formam o carrossel da página do comprador; a 1ª é a capa ([HU-145](HU-145-imagens-do-evento-e-capa.md)). Na fase de kits, sem sessão, a página é publicada só com o nome e a capa pode ser adicionada depois; com sessões cadastradas, a publicação exige ao menos 1 imagem ([HU-012](HU-012-publicar-evento.md)).
- Datas e horários ficam nas sessões ([HU-015](HU-015-multiplas-sessoes.md)): o término, quando informado, é posterior ao início. Sem sessão, a página e a lista de eventos mostram "Data e local a definir".
- Fuso horário do evento definido explicitamente (padrão America/Sao_Paulo).
