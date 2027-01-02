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
  // 3.3ª revisão de UX: o resumo de erros acompanha a correção. Ao editar, o item vira "Alterado · revisar novamente";
  // quando a prévia (mesmas regras do servidor) confirma desconto e quantidade, o item sai; se o erro continua, o texto
  // volta. Os outros erros ficam como estão, e a validação definitiva segue no servidor, em Revisar kit.
  function alterado(li) {
    var t = li.querySelector("[data-erro-texto]");
    if (!t.dataset.original) t.dataset.original = t.textContent;
    var nome = "";
    if (li.hasAttribute("data-erro-campo")) {  // fora dos cupons: diz qual campo mudou ("Nome do kit · Alterado…")
      var rot = document.querySelector('label[for="' + li.querySelector("a").getAttribute("href").slice(1) + '"]');
      nome = rot ? rot.textContent.replace("*", "").trim() + " · " : "";
    }
    t.textContent = nome + "Alterado · revisar novamente";
    li.classList.add("erro-alterado");
  }
  function semItens() {
    if (erros && !erros.querySelector("li")) erros.hidden = true;
  }
  var itensKit = Array.prototype.slice.call(document.querySelectorAll("fieldset.kit-item"));
  itensKit.forEach(function (item, k) {
    item.addEventListener("input", function () {
      var erro = item.querySelector("[data-erro-item]");
      if (erro) erro.remove();
      item.querySelectorAll("[aria-invalid]").forEach(function (c) { c.removeAttribute("aria-invalid"); c.removeAttribute("aria-describedby"); });
      var li = erros && erros.querySelector('[data-erro-cupom="' + k + '"]');
      if (li) alterado(li);
    });
  });
  if (erros) {
    document.addEventListener("input", function (ev) {
      erros.querySelectorAll("li[data-erro-campo]").forEach(function (li) {
        var alvo = document.getElementById(li.querySelector("a").getAttribute("href").slice(1));
        var campo = alvo && (alvo.closest(".campo") || alvo.closest("fieldset") || alvo);
        if (campo && (ev.target === alvo || campo.contains(ev.target))) alterado(li);
      });
    });
    document.body.addEventListener("htmx:afterSwap", function () {
      var dados = document.getElementById("kit-resumo-dados");
      if (!dados || !dados.hasAttribute("data-cupons-problema")) return;
      var ruins = dados.getAttribute("data-cupons-problema").trim().split(/\s+/);
      erros.querySelectorAll("li.erro-alterado[data-erro-cupom]").forEach(function (li) {
        if (["valor", "usos"].indexOf(li.dataset.erroTipo) < 0) return;  // a prévia não confere este erro
        if (ruins.indexOf(String(Number(li.dataset.erroCupom) + 1)) >= 0) {
          var t = li.querySelector("[data-erro-texto]");
          t.textContent = t.dataset.original;
          li.classList.remove("erro-alterado");
        } else {
          li.remove();
        }
      });
      semItens();
    });
  }
  var foco = document.querySelector(".kit-item [autofocus]");
  if (foco) foco.closest(".kit-item").scrollIntoView({ block: "start" });
})();
