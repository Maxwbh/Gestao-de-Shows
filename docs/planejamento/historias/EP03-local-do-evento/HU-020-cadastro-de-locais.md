# HU-020 — Cadastro de locais · M · SY

[Índice das HUs](../README.md) · [EP03 — Local do evento](README.md)

**Como** produtor, **quero** cadastrar locais reutilizáveis, **para** não redigitar a cada evento.

<!-- telas -->
**Tela no protótipo:** A01 Locais · T03 Assistente ⓶ Data e local

<a href="../../../imagens/prototipo/A01.png"><img src="../../../imagens/prototipo/A01.png" alt="A01 · Locais" width="720"></a>

<a href="../../../imagens/prototipo/A01-editar.png"><img src="../../../imagens/prototipo/A01-editar.png" alt="A01 · Cadastro completo do local" width="720"></a>

<a href="../../../imagens/prototipo/T03.png"><img src="../../../imagens/prototipo/T03.png" alt="T03 · Assistente ⓶ Data e local" width="720"></a>

<a href="../../../imagens/prototipo/T03-novo-local.png"><img src="../../../imagens/prototipo/T03-novo-local.png" alt="T03 · Cadastrar novo local dentro da sessão" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (11/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Cadastros › Locais com lista (busca por nome e cidade, filtro por situação), cadastro completo, inativar ou excluir com confirmação e auditoria. No evento só se escolhe o local e a capacidade do evento nele; o cadastro rápido continua no assistente (nome, endereço, cidade/UF e capacidade). O CEP preenche endereço, bairro, cidade/UF e fuso pela BrasilAPI, com o ViaCEP de reserva, e guarda as coordenadas para o mapa. Em 18/12/2026: formulário em Identificação, Endereço, Capacidade e fuso horário e Informações para o público, retorno do CEP junto ao campo e preenchimento à mão quando a busca falha. Ainda sem foto e mapa. Em 18/12/2026: acessibilidade, estacionamento e observações aparecem na página do evento, no bloco Local, só as preenchidas; o grupo Informações para o público avisa isso.

<a href="../../../imagens/aplicacao/APP-37-locais.png"><img src="../../../imagens/aplicacao/APP-37-locais.png" alt="Cadastros › Locais" width="720"></a>

<a href="../../../imagens/aplicacao/APP-38-local-em-uso.png"><img src="../../../imagens/aplicacao/APP-38-local-em-uso.png" alt="Editar local em uso, com a confirmação de inativar" width="720"></a>

<a href="../../../imagens/aplicacao/APP-39-local-pelo-cep.png"><img src="../../../imagens/aplicacao/APP-39-local-pelo-cep.png" alt="Novo local com o endereço preenchido pelo CEP" width="720"></a>

<a href="../../../imagens/aplicacao/APP-39-local-cep-nao-encontrado.png"><img src="../../../imagens/aplicacao/APP-39-local-cep-nao-encontrado.png" alt="CEP não encontrado, com o preenchimento à mão" width="720"></a>

<a href="../../../imagens/aplicacao/APP-06-novo-local.png"><img src="../../../imagens/aplicacao/APP-06-novo-local.png" alt="Cadastro rápido de local" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A01 Locais

<a href="../../../imagens/prototipo-administracao/A01.png"><img src="../../../imagens/prototipo-administracao/A01.png" alt="A01 · Locais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Cadastro completo** (usuário, 04/12/2026). Campos: nome\*, CEP\* (preenche endereço), endereço, número, complemento, bairro, cidade/UF, fuso horário (padrão America/Sao_Paulo), capacidade máxima\* (alvará), acessibilidade (rampa, banheiro adaptado), estacionamento, observações para o comprador e foto.
- O local não tem mapa nem setores. O local guarda a **capacidade máxima** (ex.: 600). Cada evento define a sua capacidade naquele local (ex.: 520), que não passa da capacidade máxima ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), usuário, 09/12/2026).
- O local também pode ser cadastrado **pelo assistente** (T03, `+ Cadastrar novo local`, em linha): nome\*, endereço\*, cidade/UF\* e **capacidade\*** (número inteiro positivo). Ao salvar, o local entra em Cadastros › Locais e fica escolhido para o evento; os demais campos podem ser completados depois em A01.
- Mudar o local depois não muda eventos já criados.
- Trocar o local de um evento com vendas, ou usar um local com capacidade menor, mostra o aviso de alterações depois de vendas ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
- Mapa de localização (geolocalização) na página do evento.
- Local em uso por evento não é excluído, só inativado ([HU-177](../EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)).
- A lista permite buscar por nome e cidade. Ao salvar, validar endereço, fuso e capacidade inteira positiva. Ao inativá-lo, manter os eventos vinculados consultáveis.
