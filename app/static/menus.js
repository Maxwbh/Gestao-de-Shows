// Menus em <details data-menu> (conta, ⋮ dos usuários, Mais ações do evento), padrão R4:
// Escape fecha e devolve o foco ao botão; clicar fora ou sair com Tab fecha; abrir um fecha os outros.
// Sem JavaScript, o details abre e fecha sozinho.
(function () {
  function menus() { return Array.prototype.slice.call(document.querySelectorAll("details[data-menu]")); }
  function fechar(menu, foco) {
    if (!menu.open) return;
    menu.open = false;
    if (foco) menu.querySelector("summary").focus();
  }
  document.addEventListener("toggle", function (ev) {
    var menu = ev.target;
    if (!menu.matches || !menu.matches("details[data-menu]") || !menu.open) return;
    menus().forEach(function (m) { if (m !== menu) fechar(m, false); });
  }, true);
  document.addEventListener("click", function (ev) {
    menus().forEach(function (m) {
      if (!m.open) return;
      // No celular, o menu ⋮ vira folha com fundo escurecido: o fundo é o próprio details, fora da lista.
      var itens = m.querySelector("summary + *");
      if (!m.contains(ev.target) || (ev.target === m && itens && !itens.contains(ev.target))) fechar(m, false);
    });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    var aberto = menus().filter(function (m) { return m.open; })[0];
    if (aberto) { ev.preventDefault(); fechar(aberto, true); }
  });
  document.addEventListener("focusout", function (ev) {
    var menu = ev.target.closest && ev.target.closest("details[data-menu]");
    if (!menu || !menu.open) return;
    // Foco para fora do menu (Tab depois do último item ou Shift+Tab antes do botão): fecha.
    if (ev.relatedTarget && !menu.contains(ev.relatedTarget)) fechar(menu, false);
  });
})();
