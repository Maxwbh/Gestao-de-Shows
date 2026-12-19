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
    (navigator.clipboard ? navigator.clipboard.writeText(campo.value) : Promise.reject()).catch(function () {
      document.execCommand("copy");
    }).finally(function () { botao.textContent = botao.textContent.indexOf("link") > -1 ? "Link copiado" : "Código copiado"; });
  });
})();
