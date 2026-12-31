// Reembolso manual (3.4ª revisão de UX): a soma aparece ao marcar os itens ("2 ingressos · Devolver R$ 128,00 ·
// Restam R$ 40,00"), e o botão fica desabilitado enquanto o registro é processado. O valor final vem do servidor,
// na revisão (com o teto do que já foi pago).
(function () {
  function brl(v) { return "R$ " + v.toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, "."); }

  var form = document.querySelector("form[data-previa-reembolso]");
  var saida = form && form.querySelector(".previa-reembolso");
  if (form && saida) {
    var total = parseFloat(saida.dataset.totalAtivo || "0");
    var atualizar = function () {
      var marcados = form.querySelectorAll("input[name=item]:checked"), soma = 0, kit = false;
      marcados.forEach(function (c) { soma += parseFloat(c.dataset.valor || "0"); kit = kit || c.dataset.kit === "1"; });
      if (!marcados.length) { saida.hidden = true; saida.textContent = ""; return; }
      var n = marcados.length, nome = kit ? (n === 1 ? "kit" : "kits") : (n === 1 ? "ingresso" : "ingressos");
      saida.hidden = false;
      saida.textContent = n + " " + nome + " · Devolver " + brl(soma) + " · Restam " + brl(Math.max(total - soma, 0));
    };
    form.addEventListener("change", atualizar);
    atualizar();
  }

  document.querySelectorAll("form[data-trava-envio]").forEach(function (f) {
    f.addEventListener("submit", function (ev) {
      var b = ev.submitter;
      if (!b || !b.dataset.enviando) return;
      if (f.dataset.enviado) { ev.preventDefault(); return; }
      f.dataset.enviado = "1";
      // O valor do botão precisa seguir no envio: um campo oculto o leva, e o botão fica travado.
      var h = document.createElement("input");
      h.type = "hidden"; h.name = b.name; h.value = b.value;
      f.appendChild(h);
      setTimeout(function () { b.disabled = true; b.setAttribute("aria-busy", "true"); b.textContent = b.dataset.enviando; }, 0);
    });
  });
})();
