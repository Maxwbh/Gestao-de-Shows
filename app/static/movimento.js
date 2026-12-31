// Microinterações (avaliação de referências de UI, 30/12/2026). Sem JavaScript, tudo funciona sem elas.
//  - Botão com data-processando="Texto…": no envio, mostra o texto e não aceita o segundo clique
//    (o botão não é desabilitado, para o nome/valor dele seguirem no envio).
//  - Contador do carrinho: destaca quando o número muda.
//  - Remover do carrinho: a linha sai suave enquanto a página recarrega.
//  - Copiar: o botão ganha o sinal de confirmação.
//  - htmx: o bloco que está sendo recalculado fica com aria-busy.
(function () {
  document.addEventListener("submit", function (ev) {
    var form = ev.target, botao = ev.submitter;
    if (form.dataset.enviando) { ev.preventDefault(); return; }
    if (botao && botao.matches("[data-processando]")) {
      form.dataset.enviando = "1";
      botao.dataset.rotuloOriginal = botao.textContent;
      botao.textContent = botao.dataset.processando;
      botao.classList.add("carregando");
      botao.setAttribute("aria-disabled", "true");
      botao.setAttribute("aria-busy", "true");
    }
    if (botao && /^remover-/.test(botao.value || "")) {
      var linha = botao.closest("li");
      if (linha) linha.classList.add("saindo");
    }
  });
  // Voltar pelo navegador (cache da página): o botão volta ao normal.
  window.addEventListener("pageshow", function (ev) {
    if (!ev.persisted) return;
    document.querySelectorAll("[data-processando].carregando").forEach(function (b) {
      b.textContent = b.dataset.rotuloOriginal || b.textContent;
      b.classList.remove("carregando");
      b.removeAttribute("aria-disabled");
      b.removeAttribute("aria-busy");
      if (b.form) delete b.form.dataset.enviando;
    });
    document.querySelectorAll("li.saindo").forEach(function (li) { li.classList.remove("saindo"); });
  });

  document.addEventListener("click", function (ev) {
    var botao = ev.target.closest("[data-copiar]");
    if (!botao) return;
    setTimeout(function () {
      if (!/copiad/i.test(botao.textContent)) return;  // só quando a cópia deu certo
      botao.classList.remove("copiado");
      void botao.offsetWidth;
      botao.classList.add("copiado");
    }, 60);
  });

  document.addEventListener("DOMContentLoaded", function () {
    var contador = document.querySelector(".menu-topo .contador");
    var atual = contador ? contador.textContent.trim() : "0";
    try {
      var antes = sessionStorage.getItem("ms-carrinho");
      if (contador && antes !== null && antes !== atual) contador.classList.add("mudou");
      sessionStorage.setItem("ms-carrinho", atual);
    } catch (e) { /* armazenamento bloqueado: sem destaque */ }
  });

  document.addEventListener("htmx:beforeRequest", function (ev) {
    var alvo = ev.detail.target;
    if (alvo && alvo.id === "kit-resumo-dados") { alvo.classList.add("atualizando"); alvo.setAttribute("aria-busy", "true"); }
  });
  document.addEventListener("htmx:afterRequest", function (ev) {
    var alvo = ev.detail.target;
    if (alvo && alvo.id === "kit-resumo-dados") alvo.removeAttribute("aria-busy");
  });
})();
