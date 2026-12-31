// Ajuda contextual (MS-UX01). O botão ⓘ abre o texto num popover nativo (clique, toque, teclado, Escape);
// aqui só posicionamos o texto junto do botão e mantemos aria-expanded. Vale também para trechos trazidos
// pelo htmx (eventos tratados no documento). Sem popover no navegador, abre por classe.
(function () {
  var temPopover = typeof HTMLElement !== "undefined" && HTMLElement.prototype.hasOwnProperty("popover");

  function botaoDe(texto) { return document.querySelector("[data-ajuda][aria-controls='" + texto.id + "']"); }

  function posicionar(botao, texto) {
    var r = botao.getBoundingClientRect();
    var largura = Math.min(300, window.innerWidth - 16);
    texto.style.maxWidth = largura + "px";
    texto.style.left = Math.max(8, Math.min(r.left - 8, window.innerWidth - largura - 8)) + "px";
    texto.style.top = (r.bottom + 6) + "px";
    var a = texto.getBoundingClientRect();
    if (a.bottom > window.innerHeight - 8 && r.top - a.height - 6 > 8) texto.style.top = (r.top - a.height - 6) + "px";
    // Sem espaço acima nem abaixo (celular deitado, texto longo): fica dentro da tela e rola (CSS max-height).
    a = texto.getBoundingClientRect();
    if (a.bottom > window.innerHeight - 8 || a.top < 8) texto.style.top = Math.max(8, window.innerHeight - a.height - 8) + "px";
  }

  function fecharTodos(exceto) {
    document.querySelectorAll("[data-ajuda][aria-expanded='true']").forEach(function (b) {
      if (b === exceto) return;
      var t = document.getElementById(b.getAttribute("aria-controls"));
      if (t && temPopover && t.matches(":popover-open")) t.hidePopover();
      if (t) t.classList.remove("aberta");
      b.setAttribute("aria-expanded", "false");
    });
  }

  if (temPopover) {
    document.addEventListener("toggle", function (ev) {
      var texto = ev.target;
      if (!texto.classList || !texto.classList.contains("ajuda-texto")) return;
      var botao = botaoDe(texto);
      if (!botao) return;
      var aberto = ev.newState === "open";
      botao.setAttribute("aria-expanded", aberto ? "true" : "false");
      if (aberto) posicionar(botao, texto);
    }, true);
  } else {
    document.addEventListener("click", function (ev) {
      var botao = ev.target.closest && ev.target.closest("[data-ajuda]");
      fecharTodos(botao);
      if (!botao) return;
      var texto = document.getElementById(botao.getAttribute("aria-controls"));
      if (!texto) return;
      var abrir = botao.getAttribute("aria-expanded") !== "true";
      texto.classList.toggle("aberta", abrir);
      botao.setAttribute("aria-expanded", abrir ? "true" : "false");
      if (abrir) posicionar(botao, texto);
    });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") fecharTodos(); });
  }
  window.addEventListener("scroll", function () { fecharTodos(); }, { passive: true });
  window.addEventListener("resize", function () { fecharTodos(); });
})();
