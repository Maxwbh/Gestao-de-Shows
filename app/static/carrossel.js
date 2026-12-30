// Carrossel de imagens da página do evento (avaliação dos carrosséis, 30/12/2026).
// Sem JavaScript: o trilho desliza (scroll-snap) e setas e pontos são links #foto-N.
// Com JavaScript: setas e pontos deslizam o trilho sem mexer na URL nem no histórico,
// o ponto da imagem atual fica marcado e ← → trocam a imagem. Sem troca automática.
(function () {
  var semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");
  document.querySelectorAll("[data-carrossel-imagens]").forEach(function (raiz) {
    var trilho = raiz.querySelector(".carrossel-trilho");
    var fotos = Array.prototype.slice.call(trilho.querySelectorAll("figure"));
    var pontos = Array.prototype.slice.call(raiz.querySelectorAll(".pontos a"));
    var atual = 0;
    raiz.classList.add("js");

    function ir(k) {
      atual = (k + fotos.length) % fotos.length;
      trilho.scrollTo({ left: fotos[atual].offsetLeft, behavior: semMovimento.matches ? "auto" : "smooth" });
      marcar(atual);
    }
    function marcar(k) {
      atual = k;
      pontos.forEach(function (p, j) { if (j === k) p.setAttribute("aria-current", "true"); else p.removeAttribute("aria-current"); });
    }
    raiz.addEventListener("click", function (ev) {
      var a = ev.target.closest("a[href^='#foto-']");
      if (!a) return;
      ev.preventDefault();  // não rola a página nem cria entrada no histórico
      ir(Number(a.getAttribute("href").slice(6)) - 1);
    });
    raiz.addEventListener("keydown", function (ev) {
      if (ev.key !== "ArrowLeft" && ev.key !== "ArrowRight") return;
      ev.preventDefault();
      ir(atual + (ev.key === "ArrowLeft" ? -1 : 1));
    });
    // Deslizar com o dedo também atualiza o ponto.
    if ("IntersectionObserver" in window) {
      var obs = new IntersectionObserver(function (entradas) {
        entradas.forEach(function (e) { if (e.isIntersecting) marcar(fotos.indexOf(e.target)); });
      }, { root: trilho, threshold: 0.6 });
      fotos.forEach(function (f) { obs.observe(f); });
    }
  });
})();
