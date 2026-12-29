// Erro de campo (UX-010): o campo marcado como inválido aponta para a mensagem dele, para o leitor de tela anunciar o motivo.
// Os modelos já fazem isso na maioria dos formulários; aqui cobre os que só mostram o parágrafo de erro.
(function () {
  var n = 0;
  document.querySelectorAll("[aria-invalid='true']").forEach(function (campo) {
    var caixa = campo.closest(".campo, td, fieldset");
    var erro = caixa && caixa.querySelector(".erro");
    if (!erro) return;
    if (!erro.id) erro.id = "erro-campo-" + (++n);
    var atual = (campo.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean);
    if (atual.indexOf(erro.id) === -1) campo.setAttribute("aria-describedby", [erro.id].concat(atual).join(" "));
  });
})();

// UX-017: "Escolher os ingressos" junto de Aplicar. O botão diz em quantos o cupom vai entrar.
(function () {
  document.querySelectorAll("[data-escolher-ingressos]").forEach(function (caixa) {
    var form = caixa.closest("form");
    var botao = form && form.querySelector("[data-aplicar-cupom]");
    var cobertura = caixa.querySelector("[data-cobertura]");
    var marcas = Array.prototype.slice.call(caixa.querySelectorAll("input[name=itens]"));
    if (!botao || !marcas.length) return;
    // 5ª revisão de UX: o botão diz sempre em quantos ingressos o cupom vai entrar.
    function atualizar() {
      var n = marcas.filter(function (m) { return m.checked; }).length;
      botao.textContent = n === 0 ? "Selecione um ingresso"
        : n === 1 ? "Aplicar a 1 ingresso"
        : n === marcas.length ? "Aplicar aos " + n + " ingressos"
        : "Aplicar a " + n + " ingressos";
      botao.disabled = n === 0;
      cobertura.textContent = "(" + n + " de " + marcas.length + " marcado" + (marcas.length > 1 ? "s" : "") + ")";
    }
    marcas.forEach(function (m) { m.addEventListener("change", atualizar); });
    atualizar();
  });
})();
