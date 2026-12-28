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
