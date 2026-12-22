// Menu do painel no celular: abre sob demanda e devolve o foco ao botão (plano de UX, padrão ADM e Produtor).
(function () {
  var painel = document.querySelector(".painel");
  var botao = document.querySelector("[data-botao-menu]");
  var menu = document.getElementById("menu-painel");
  if (!painel || !botao || !menu) return;
  painel.classList.add("js-menu");
  var atual = menu.querySelector("a[aria-current]");
  if (atual) botao.querySelector("[data-botao-menu-texto]").textContent = "Menu · " + atual.textContent.trim();
  function abrir(sim) {
    botao.setAttribute("aria-expanded", String(sim));
    menu.classList.toggle("aberto", sim);
    if (sim) (menu.querySelector("a[aria-current]") || menu.querySelector("a")).focus();
  }
  botao.addEventListener("click", function () { abrir(botao.getAttribute("aria-expanded") !== "true"); });
  menu.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && menu.classList.contains("aberto")) { abrir(false); botao.focus(); }
  });
})();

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

// Ação que usa os dados salvos (ex.: Testar conexão): se o formulário de edição mudou, o primeiro clique avisa.
(function () {
  document.querySelectorAll("form[data-avisa-pendente]").forEach(function (acao) {
    var edicao = document.querySelector(acao.dataset.avisaPendente);
    var aviso = acao.querySelector("[data-aviso-pendente]");
    if (!edicao || !aviso) return;
    var inicial = new URLSearchParams(new FormData(edicao)).toString();
    acao.addEventListener("submit", function (ev) {
      var agora = new URLSearchParams(new FormData(edicao)).toString();
      if (agora !== inicial && aviso.hidden) {
        ev.preventDefault();
        aviso.hidden = false;
      }
    });
  });
})();
