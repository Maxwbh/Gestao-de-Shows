// Painel da produtora: o filtro de sessão troca a página ao escolher (sem JS, o botão Ver faz o mesmo).
(function () {
  document.querySelectorAll("form[data-enviar-ao-mudar]").forEach(function (form) {
    var botao = form.querySelector(".filtro-sessao-ver");
    if (botao) botao.hidden = true;
    form.addEventListener("change", function () { form.submit(); });
  });
})();
