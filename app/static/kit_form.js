// Cadastro do kit: estados do resumo ao digitar (R4 e 5ª revisão de UX).
// - Ao editar: "Atualizando…" na barra do celular e no resumo, já na digitação (o pedido sai 400 ms depois).
// - Resposta só vale se for dos dados atuais: a de uma edição anterior é descartada (sem preço velho).
// - Falha (rede, servidor, 8 s sem resposta): "Prévia indisponível" na barra, aviso com "Tentar novamente",
//   prévias dos cupons escondidas. A próxima resposta boa volta tudo ao normal.
(function () {
  var form = document.querySelector("form.kit-form[hx-post]");
  var resumo = document.getElementById("kit-resumo");
  if (!form || !resumo || !window.htmx) return;
  var aviso = resumo.querySelector("[data-resumo-falha]");
  var estado = resumo.querySelector("[data-resumo-estado]");
  var edicao = 0, enviada = 0;
  function barra(texto) {
    var b = document.getElementById("kit-barra-preco");
    if (b) b.textContent = texto;
  }
  function marcar(nome) {
    resumo.classList.toggle("atualizando", nome === "atualizando");
    resumo.classList.toggle("desatualizado", nome === "falha");
    if (estado) { estado.hidden = nome !== "atualizando"; }
    if (aviso) aviso.hidden = nome !== "falha";
    if (nome === "atualizando") barra("Atualizando…");
    if (nome === "falha") {
      barra("Prévia indisponível");
      form.querySelectorAll("[id^=previa-]").forEach(function (p) { p.hidden = true; });
    }
  }
  function editou(ev) {
    if (ev.target.closest("[data-sem-resumo]")) return;
    edicao += 1;
    marcar("atualizando");
  }
  form.addEventListener("input", editou);
  form.addEventListener("change", editou);
  form.addEventListener("htmx:beforeRequest", function (ev) {
    if (ev.detail.elt === form) enviada = edicao;
  });
  form.addEventListener("htmx:beforeSwap", function (ev) {
    var cfg = ev.detail.requestConfig;
    if (!cfg || cfg.elt !== form) return;
    if (enviada !== edicao) ev.detail.shouldSwap = false;  // já há edição mais nova a caminho
  });
  ["htmx:sendError", "htmx:responseError", "htmx:timeout"].forEach(function (nome) {
    form.addEventListener(nome, function () { if (enviada === edicao) marcar("falha"); });
  });
  form.addEventListener("htmx:afterRequest", function (ev) {
    if (ev.detail.elt === form && ev.detail.successful && enviada === edicao) marcar("pronto");
  });
  var repetir = resumo.querySelector("[data-resumo-repetir]");
  if (repetir) repetir.addEventListener("click", function () {
    marcar("atualizando");
    htmx.trigger(form, "kit:resumo");
  });
})();

// Celular: a barra fixa some quando o resumo (que tem o próprio Revisar kit) está na tela, para não haver dois botões.
(function () {
  var barra = document.querySelector(".kit-barra"), resumo = document.getElementById("kit-resumo");
  if (!barra || !resumo || !("IntersectionObserver" in window)) return;
  new IntersectionObserver(function (es) {
    barra.classList.toggle("kit-barra-oculta", es[0].isIntersecting);
  }, { rootMargin: "0px 0px -80px 0px" }).observe(resumo);
})();

// 3.2ª revisão de UX: o resumo de erros recebe o foco ao abrir; cada link leva ao campo (com foco), e o erro de um
// cupom some quando o campo dele muda (a revisão valida de novo no servidor).
(function () {
  var erros = document.querySelector("[data-erros-kit]");
  if (erros) {
    erros.focus();
    erros.addEventListener("click", function (ev) {
      var a = ev.target.closest("a[href^='#']");
      if (!a) return;
      var alvo = document.getElementById(a.getAttribute("href").slice(1));
      if (!alvo) return;
      ev.preventDefault();
      var fechado = alvo.closest("details:not([open])");
      if (fechado) fechado.open = true;
      alvo.focus();
      alvo.scrollIntoView({ block: "center" });
    });
  }
  document.querySelectorAll("fieldset.kit-item").forEach(function (item) {
    item.addEventListener("input", function () {
      var erro = item.querySelector("[data-erro-item]");
      if (erro) erro.remove();
      item.querySelectorAll("[aria-invalid]").forEach(function (c) { c.removeAttribute("aria-invalid"); c.removeAttribute("aria-describedby"); });
    });
  });
  var foco = document.querySelector(".kit-item [autofocus]");
  if (foco) foco.closest(".kit-item").scrollIntoView({ block: "start" });
})();
