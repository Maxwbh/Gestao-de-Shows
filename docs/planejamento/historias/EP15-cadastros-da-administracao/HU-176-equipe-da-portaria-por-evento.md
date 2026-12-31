# HU-176 — Equipe da portaria por evento · M · NV

[Índice das HUs](../README.md) · [EP15 — Cadastros da administração](README.md)

**Como** produtor, **quero** escolher quem trabalha na portaria de cada evento e entregar o acesso pelo celular, **para** que o check-in funcione no dia sem configurar nada na hora.

<!-- telas -->
**Tela no protótipo:** E06 Equipe da portaria

<a href="../../../imagens/prototipo/E06.png"><img src="../../../imagens/prototipo/E06.png" alt="E06 · Equipe da portaria" width="720"></a>

<a href="../../../imagens/prototipo/P04.png"><img src="../../../imagens/prototipo/P04.png" alt="P04 · Confirmar sessão" width="720"></a>

<a href="../../../imagens/prototipo/P06.png"><img src="../../../imagens/prototipo/P06.png" alt="P06 · Equipe: ativos, revogados e validade" width="720"></a>

<a href="../../../imagens/prototipo/P08.png"><img src="../../../imagens/prototipo/P08.png" alt="P08 · Testar leitor (modo de teste)" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): E06 Equipe da portaria · P01 Check-in

<a href="../../../imagens/prototipo-administracao/E06.png"><img src="../../../imagens/prototipo-administracao/E06.png" alt="E06 · Equipe da portaria (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/P01.png"><img src="../../../imagens/prototipo-administracao/P01.png" alt="P01 · Check-in (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): aba `Portaria` do painel do evento, para Administrador e Produtor. Adiciona à equipe do evento quem tem o perfil Portaria, com o portão opcional, e mostra cada acesso como Ativo (com a validade), Expirado ou Revogado (com quem revogou). O acesso termina 24 h depois do término da última sessão (ou do início, sem término) e acompanha mudanças nas sessões. `Revogar` e adicionar vão para a auditoria; revogado pode ser readicionado. A aba também mostra a entrada por sessão ([HU-075](../EP08-check-in-e-credenciamento/HU-075-painel-de-entrada-em-tempo-real.md)) e as ocorrências. A aba tem o QR e o link da tela de check-in. Na tela, o acesso é conferido a cada leitura: revogado ou expirado bloqueia na hora ("Seu acesso foi revogado. Fale com o responsável."); quem tem o perfil Portaria entra direto no check-in depois do login. `Testar leitor` simula válido, já utilizado, outra sessão e meia, e lê um ingresso real sem gravar nada nem contar presença.

<a href="../../../imagens/aplicacao/APP-46-portaria.png"><img src="../../../imagens/aplicacao/APP-46-portaria.png" alt="Portaria na aplicação" width="720"></a> <a href="../../../imagens/aplicacao/APP-52-checkin-teste.png"><img src="../../../imagens/aplicacao/APP-52-checkin-teste.png" alt="Teste do leitor" width="260"></a>
<!-- /app -->

**Critérios de aceite**
- No evento: lista de usuários com perfil Portaria ([HU-005](../EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)) e, se houver, o portão de cada um (portões: Release 2).
- Acesso pelo link do evento + login do usuário; um QR na tela facilita abrir no celular.
- Teste do leitor antes do evento com um ingresso de teste que não conta presença.
- O acesso da Portaria ao evento termina 24 h depois do fim do evento.
- Um operador revogado perde acesso ao evento na próxima requisição, inclusive com a tela aberta.
- **Equipe:** o responsável vê evento, sessão, operadores ativos e revogados e a validade de cada acesso (revisão da portaria, 04/12/2026).
- **Testar leitor (modo de teste):** faixa "Modo de teste · não conta presença" sempre visível; simula ingresso válido, já utilizado, de outra sessão e de Meia. O teste não altera presença, Ocorrências reais nem relatórios.
- **Ocorrências:** recusas e falhas por sessão, com hora, código do ingresso, motivo, operador e origem. Desfazer entrada fica para a Release 2 ([HU-077](../EP08-check-in-e-credenciamento/HU-077-desfazer-check-in.md)).
