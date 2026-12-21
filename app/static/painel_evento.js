// Painel do evento (HU-100): recarrega a cada minuto enquanto a aba está visível
// e ninguém está digitando. Sem JS, o botão Atualizar do navegador faz o mesmo.
(function () {
  var marca = document.getElementById("painel-atualizado");
  if (!marca) return;
  var segundos = parseInt(marca.dataset.atualizar, 10) || 60;
  setInterval(function () {
    var foco = document.activeElement;
    var digitando = foco && /^(INPUT|TEXTAREA|SELECT)$/.test(foco.tagName);
    if (document.visibilityState === "visible" && !digitando) location.reload();
  }, segundos * 1000);
})();
