// Meus ingressos e Ingresso (carteira, revisão do usuário, 30/12/2026).
// Menu ⋮: Escape, clique fora e Tab ficam em menus.js; aqui, o botão "Fechar" da folha do celular.
// Ingresso: deslizar para o lado (ou as setas do teclado) passa ao ingresso anterior ou ao próximo da sessão.
// Sem JavaScript, os menus abrem igual e as setas ‹ › são links.
(function () {
  document.addEventListener("click", function (ev) {
    var fechar = ev.target.closest("[data-fechar-menu]");
    if (!fechar) return;
    var menu = fechar.closest("details");
    menu.open = false;
    menu.querySelector("summary").focus();
  });

  var cartao = document.querySelector("[data-ingresso-deslizar]");
  if (!cartao) return;
  var anterior = cartao.querySelector("[data-anterior]"), proximo = cartao.querySelector("[data-proximo]");
  function ir(link) { if (link) window.location.href = link.href; }
  var x0 = null, y0 = null;
  cartao.addEventListener("touchstart", function (ev) {
    if (ev.touches.length !== 1) return;
    x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY;
  }, { passive: true });
  cartao.addEventListener("touchend", function (ev) {
    if (x0 === null) return;
    var dx = ev.changedTouches[0].clientX - x0, dy = ev.changedTouches[0].clientY - y0;
    x0 = null;
    if (Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 1.5) return;  // só um gesto claramente lateral
    ir(dx < 0 ? proximo : anterior);
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.target.closest("input, textarea, select, [contenteditable]")) return;
    if (ev.key === "ArrowRight") ir(proximo);
    if (ev.key === "ArrowLeft") ir(anterior);
  });
})();
