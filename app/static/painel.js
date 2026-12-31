// Menu do painel no celular: abre sob demanda e devolve o foco ao botão (plano de UX, padrão ADM e Produtor).
(function () {
  var painel = document.querySelector(".painel");
  var botao = document.querySelector("[data-botao-menu]");
  var menu = document.getElementById("menu-painel");
  if (!painel || !botao || !menu) return;
  painel.classList.add("js-menu");
  var atual = menu.querySelector("a[aria-current]");
  if (atual) botao.querySelector("[data-botao-menu-texto]").textContent = "Menu · " + atual.textContent.trim();
  // Ao abrir, o foco vai à página atual se ela estiver à vista; com o grupo dela recolhido, ao título do grupo
  // (5ª revisão de UX). Escape fecha de qualquer ponto da página e devolve o foco ao botão Menu, a não ser que
  // outra camada aberta (menu da conta, lista de um campo) já tenha tratado o Escape.
  function visivel(el) { return el && el.getClientRects().length > 0; }
  function alvo() {
    var a = menu.querySelector("a[aria-current]");
    if (visivel(a)) return a;
    var grupo = a && a.closest("[data-menu-grupo]");
    var titulo = grupo && grupo.querySelector("[data-menu-grupo-botao]");
    if (visivel(titulo)) return titulo;
    return Array.prototype.filter.call(menu.querySelectorAll("a, button"), visivel)[0];
  }
  function abrir(sim) {
    botao.setAttribute("aria-expanded", String(sim));
    menu.classList.toggle("aberto", sim);
    if (sim) { var el = alvo(); if (el) el.focus(); }
  }
  botao.addEventListener("click", function () { abrir(botao.getAttribute("aria-expanded") !== "true"); });
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape" || ev.defaultPrevented || botao.getAttribute("aria-expanded") !== "true") return;
    ev.preventDefault();
    abrir(false);
    botao.focus();
  });
})();

// Lateral em grupos (UX-005): o grupo da página atual abre; os outros seguem a última escolha (padrão: fechado).
// Na tela larga, o menu pode ficar recolhido só com os ícones. Sem JS, tudo aparece aberto.
(function () {
  var menu = document.getElementById("menu-painel");
  if (!menu) return;
  function ler(chave) { try { return localStorage.getItem(chave); } catch (e) { return null; } }
  function gravar(chave, valor) { try { localStorage.setItem(chave, valor); } catch (e) { /* sem armazenamento */ } }
  menu.querySelectorAll("[data-menu-grupo]").forEach(function (grupo) {
    var botao = grupo.querySelector("[data-menu-grupo-botao]");
    var itens = grupo.querySelector(".menu-grupo-itens");
    var chave = "menu-grupo-" + grupo.dataset.menuGrupo;
    var atual = !!itens.querySelector("a[aria-current]");
    function abrir(sim) { botao.setAttribute("aria-expanded", String(sim)); itens.hidden = !sim; }
    abrir(atual || ler(chave) === "aberto");
    botao.addEventListener("click", function () {
      var sim = botao.getAttribute("aria-expanded") !== "true";
      abrir(sim);
      gravar(chave, sim ? "aberto" : "fechado");
    });
  });
  var painel = menu.closest(".painel");
  var recolher = menu.querySelector("[data-menu-recolher]");
  if (!painel || !recolher) return;
  recolher.hidden = false;
  function recolhido(sim) {
    painel.classList.toggle("menu-recolhido", sim);
    recolher.setAttribute("aria-pressed", String(sim));
    recolher.querySelector(".menu-rotulo").textContent = sim ? "Expandir menu" : "Recolher menu";
    menu.querySelectorAll("a, [data-menu-recolher]").forEach(function (el) {
      if (sim) el.title = el.textContent.trim(); else el.removeAttribute("title");
    });
  }
  recolhido(ler("menu-recolhido") === "1");
  recolher.addEventListener("click", function () {
    var sim = !painel.classList.contains("menu-recolhido");
    recolhido(sim);
    gravar("menu-recolhido", sim ? "1" : "0");
  });
})();

// Seções do evento no celular (UX-006): as abas viram uma lista aberta por um botão com a seção atual.
(function () {
  var nav = document.querySelector("[data-secoes-evento]");
  if (!nav) return;
  var topo = nav.closest(".evento-topo");
  var atual = nav.querySelector("a[aria-current]");
  var botao = document.createElement("button");
  botao.type = "button";
  botao.className = "botao-secundario botao-secoes";
  botao.setAttribute("aria-expanded", "false");
  botao.setAttribute("aria-controls", nav.id);
  botao.innerHTML = '<span>Seções do evento' + (atual ? ': <strong></strong>' : '') + '</span>' +
    '<svg class="icone" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m6 9 6 6 6-6"/></svg>';
  if (atual) botao.querySelector("strong").textContent = atual.textContent.trim();
  nav.parentNode.insertBefore(botao, nav);
  topo.classList.add("js-secoes");
  function abrir(sim) { botao.setAttribute("aria-expanded", String(sim)); nav.classList.toggle("aberta", sim); }
  botao.addEventListener("click", function () {
    var sim = botao.getAttribute("aria-expanded") !== "true";
    abrir(sim);
    if (sim) (atual || nav.querySelector("a")).focus();
  });
  nav.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && nav.classList.contains("aberta")) { abrir(false); botao.focus(); }
  });
})();

// Painel da produtora: o filtro de sessão troca a página ao escolher (sem JS, o botão Ver faz o mesmo).
(function () {
  document.querySelectorAll("form[data-enviar-ao-mudar]").forEach(function (form) {
    var botao = form.querySelector(".filtro-sessao-ver");
    if (botao) botao.hidden = true;
    form.addEventListener("change", function () { form.submit(); });
  });
})();

// Copiar código e link do cupom (C04, HU-134). Sem JS, o campo fica selecionável.
(function () {
  document.addEventListener("click", function (ev) {
    var botao = ev.target.closest("[data-copiar]");
    if (!botao) return;
    var campo = document.querySelector(botao.dataset.copiar);
    if (!campo) return;
    campo.select();
    var eLink = (botao.dataset.rotulo || botao.textContent).indexOf("link") > -1;
    if (!botao.dataset.rotulo) botao.dataset.rotulo = botao.textContent;
    // Só diz "copiado" quando a cópia deu certo (UX-013); senão, o texto fica selecionado para copiar à mão.
    function avisar(ok) {
      botao.textContent = ok ? (eLink ? "Link copiado" : "Código copiado") : "Selecione e copie";
      var status = botao.parentNode.querySelector("[data-copiar-status]");
      if (!status) {
        status = document.createElement("span");
        status.className = "oculto";
        status.setAttribute("role", "status");
        status.setAttribute("data-copiar-status", "");
        botao.parentNode.appendChild(status);
      }
      status.textContent = ok ? botao.textContent : "Não deu para copiar. O texto está selecionado: use Ctrl+C ou Copiar do celular.";
      if (!ok) { campo.focus(); campo.select(); }
    }
    (navigator.clipboard ? navigator.clipboard.writeText(campo.value) : Promise.reject()).then(function () { avisar(true); }, function () {
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      avisar(ok);
    });
  });
})();

// Ação que usa os dados salvos (ex.: Testar conexão): se o formulário de edição mudou, o primeiro clique avisa.
(function () {
  document.querySelectorAll("form[data-avisa-pendente]").forEach(function (acao) {
    var edicao = document.querySelector(acao.dataset.avisaPendente);
    var aviso = acao.querySelector("[data-aviso-pendente]");
    if (!edicao || !aviso) return;
    var inicial = new URLSearchParams(new FormData(edicao)).toString();
    acao.addEventListener("submit", function (ev) {
      var agora = new URLSearchParams(new FormData(edicao)).toString();
      if (agora !== inicial && aviso.hidden) {
        ev.preventDefault();
        aviso.hidden = false;
      }
    });
  });
})();

// Formulário longo com Salvar fixo no rodapé (avaliação com 100 contas, 30/12/2026): mostra "Alterações não salvas"
// quando algo muda e pergunta antes de sair da página sem salvar.
(function () {
  document.querySelectorAll("form[data-alteracoes]").forEach(function (form) {
    var aviso = form.querySelector("[data-pendente]");
    var inicial = new URLSearchParams(new FormData(form)).toString();
    var enviando = false;
    function mudou() { return new URLSearchParams(new FormData(form)).toString() !== inicial; }
    function marcar() { if (aviso) aviso.hidden = !mudou(); }
    form.addEventListener("input", marcar);
    form.addEventListener("change", marcar);
    form.addEventListener("submit", function () { enviando = true; });
    window.addEventListener("beforeunload", function (ev) {
      if (enviando || !mudou()) return;
      ev.preventDefault();
      ev.returnValue = "";
    });
  });
})();
