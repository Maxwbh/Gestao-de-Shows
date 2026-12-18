# HU-141 — Salvamento automático de rascunho · M · NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** que o evento seja salvo automaticamente como rascunho enquanto preencho, **para** não perder o trabalho se fechar a página ou cair a conexão.

<!-- telas -->
**Tela no protótipo:** T02 Assistente ⓵ Básico

<a href="../../../imagens/prototipo/T02.png"><img src="../../../imagens/prototipo/T02.png" alt="T02 · Assistente ⓵ Básico" width="720"></a>

<a href="../../../imagens/prototipo/T01-falha.png"><img src="../../../imagens/prototipo/T01-falha.png" alt="T01 · Rascunhos com etapa, último salvamento e falha ao salvar" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (15/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): nas etapas do assistente, o rascunho salva sozinho 2,5 s depois de cada alteração e mostra "Salvo às HH:MM" no rodapé fixo; se falhar, "Não foi possível salvar" com `Tentar novamente`, sem perder o que foi digitado. A lista mostra os rascunhos com a etapa, a hora do último salvamento e `Continuar rascunho`. Data e local e Ingresso também salvam sozinhos: sessões vazias ficam de fora, sessão incompleta diz o que falta, e o ingresso aberto salva quando válido. Evento publicado não salva sozinho.

<a href="../../../imagens/aplicacao/APP-42-rascunho-falha-ao-salvar.png"><img src="../../../imagens/aplicacao/APP-42-rascunho-falha-ao-salvar.png" alt="Falha ao salvar o rascunho" width="720"></a>
<!-- /app -->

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
