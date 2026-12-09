# HU-010 — Criar evento · M · SY/OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** criar um evento com nome, descrição rica, categoria, imagens (carrossel), classificação etária, local e sessões (data e horários), **para** divulgá-lo e vender ingressos.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico · T03 Assistente ⓶ Data e local · T04 Assistente ⓷ Ingressos · T05 Assistente ⓸ Revisar e publicar

<a href="../../../assets/telas/T02.png"><img src="../../../assets/telas/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<a href="../../../assets/telas/T03.png"><img src="../../../assets/telas/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<a href="../../../assets/telas/T04.png"><img src="../../../assets/telas/T04.png" alt="T04 · Assistente ⓷ Ingressos" width="720"></a>

<a href="../../../assets/telas/T05.png"><img src="../../../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Etapa 1 Básico do assistente: nome, classificação, descrição e imagens do carrossel; o evento nasce como rascunho.

<a href="../../../assets/app/APP-03-basico.png"><img src="../../../assets/app/APP-03-basico.png" alt="Etapa Básico com imagens" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): T01 Meus eventos

<a href="../../../assets/telas/adm/T01.png"><img src="../../../assets/telas/adm/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado que estou logado com perfil Administrador ou Produtor
Quando preencho os campos obrigatórios e salvo
Então o evento é criado no estágio "Rascunho"
E ele não aparece na vitrine pública
```
- Imagens do evento: várias imagens formam o carrossel da página do comprador; a 1ª é a capa ([HU-145](HU-145-imagens-do-evento-e-capa.md)). Para publicar, ao menos 1 imagem.
- Datas e horários ficam nas sessões ([HU-015](HU-015-multiplas-sessoes.md)): o término, quando informado, é posterior ao início.
- Fuso horário do evento definido explicitamente (padrão America/Sao_Paulo).
