// Comprar kit (3.1ª revisão de UX): "Continuar" sem o aceite leva até as regras em vez de recarregar a página
// com erro. Sem JS, o servidor recusa e mostra o aviso.
(function () {
  var form = document.querySelector("[data-kit-compra]");
  if (!form) return;
  var aceite = form.querySelector('input[name="aceite"]'), caixa = form.querySelector("#kit-aceite");
  if (!aceite || !caixa) return;
  form.addEventListener("click", function (ev) {
    var botao = ev.target.closest('button[name="acao"][value="continuar"]');
    if (!botao || aceite.checked) return;
    ev.preventDefault();
    var aviso = caixa.querySelector("[data-falta-aceite]");
    if (!aviso) {
      aviso = document.createElement("p");
      aviso.setAttribute("data-falta-aceite", "");
      aviso.setAttribute("role", "alert");
      aviso.className = "erro";
      aviso.textContent = "Marque o aceite das regras do kit para continuar.";
      caixa.append(aviso);
    }
    caixa.classList.add("kit-aceite-falta");
    caixa.scrollIntoView({ block: "center", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    aceite.focus({ preventScroll: true });
  });
  aceite.addEventListener("change", function () {
    if (!aceite.checked) return;
    caixa.classList.remove("kit-aceite-falta");
    var aviso = caixa.querySelector("[data-falta-aceite]");
    if (aviso) aviso.remove();
  });
})();
