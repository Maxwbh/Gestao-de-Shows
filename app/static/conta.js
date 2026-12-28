// Menu Conta: fecha ao clicar fora e com Escape, devolvendo o foco ao botão. Sem JS, o details abre e fecha sozinho.
(function () {
  document.addEventListener("click", function (ev) {
    document.querySelectorAll("[data-menu-conta][open]").forEach(function (m) {
      if (!m.contains(ev.target)) m.open = false;
    });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    var aberto = document.querySelector("[data-menu-conta][open]");
    if (!aberto) return;
    aberto.open = false;
    aberto.querySelector("summary").focus();
  });
})();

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
    var padrao = marcas.map(function (m) { return m.checked; }).join();
    function atualizar() {
      var n = marcas.filter(function (m) { return m.checked; }).length;
      var igual = marcas.map(function (m) { return m.checked; }).join() === padrao;
      botao.textContent = igual ? "Aplicar a todos os ingressos elegíveis"
        : n === 0 ? "Marque pelo menos um ingresso"
        : "Aplicar em " + n + " ingresso" + (n > 1 ? "s" : "");
      botao.disabled = n === 0;
      cobertura.textContent = "(" + n + " de " + marcas.length + " marcado" + (marcas.length > 1 ? "s" : "") + ")";
    }
    marcas.forEach(function (m) { m.addEventListener("change", atualizar); });
    atualizar();
  });
})();
