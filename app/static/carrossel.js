// Galeria de divulgação da página do evento (30/12/2026).
// Referência de movimento: o Carousel do transitions.dev (trilho com translate e curva suave, arraste
// com impulso, item ativo destacado), reescrito aqui sem dependências. Acrescenta miniaturas de todas as
// imagens, troca automática com pausa e tela cheia.
// Sem JavaScript: o trilho desliza (scroll-snap) e setas e miniaturas são links #foto-N.
(function () {
  var semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");

  document.querySelectorAll("[data-carrossel-imagens]").forEach(function (raiz) {
    var palco = raiz.querySelector(".galeria-palco");
    var trilho = raiz.querySelector(".carrossel-trilho");
    var fotos = Array.prototype.slice.call(trilho.querySelectorAll("figure"));
    var minis = Array.prototype.slice.call(raiz.querySelectorAll(".galeria-miniaturas a"));
    var contador = raiz.querySelector(".galeria-contador b");
    var botaoPausa = raiz.querySelector("[data-pausa]");
    var intervalo = Number(raiz.dataset.intervalo) || 5000;
    var atual = 0, timer = null;
    // Motivos de pausa: a pessoa pediu, o ponteiro ou o foco está na galeria, a aba está escondida, tela cheia.
    var pausa = { pessoa: false, ponteiro: false, foco: false, aba: false, tela: false };

    raiz.classList.add("js");
    raiz.querySelectorAll("[hidden]").forEach(function (el) { if (el.closest(".galeria") === raiz) el.hidden = false; });
    raiz.style.setProperty("--galeria-intervalo", intervalo + "ms");

    function ir(k, manual) {
      atual = (k + fotos.length) % fotos.length;
      trilho.style.transform = "translateX(" + (-100 * atual) + "%)";
      fotos.forEach(function (f, j) {
        var ativa = j === atual;
        f.setAttribute("aria-hidden", ativa ? "false" : "true");
        f.inert = !ativa;
      });
      // A vizinha já começa a carregar, para não piscar ao chegar nela.
      var prox = fotos[(atual + 1) % fotos.length].querySelector("img");
      if (prox.loading === "lazy") prox.loading = "eager";
      minis.forEach(function (m, j) {
        if (j === atual) m.setAttribute("aria-current", "true"); else m.removeAttribute("aria-current");
      });
      if (minis[atual]) {
        var faixa = minis[atual].parentNode, m = minis[atual];
        if (m.offsetLeft < faixa.scrollLeft || m.offsetLeft + m.offsetWidth > faixa.scrollLeft + faixa.clientWidth) {
          faixa.scrollTo({ left: m.offsetLeft - 8, behavior: semMovimento.matches ? "auto" : "smooth" });
        }
      }
      if (contador) contador.textContent = String(atual + 1);
      // Leitor de tela: anuncia a troca feita pela pessoa, não a automática.
      trilho.setAttribute("aria-live", manual ? "polite" : "off");
      reiniciar();
    }

    // Troca automática: só sem "reduzir movimento"; para com ponteiro, foco, aba escondida ou pedido da pessoa.
    function pausada() {
      return semMovimento.matches || pausa.pessoa || pausa.ponteiro || pausa.foco || pausa.aba || pausa.tela;
    }
    function reiniciar() {
      clearTimeout(timer);
      raiz.classList.remove("galeria-rodando");
      if (pausada()) return;
      void raiz.offsetWidth;  // recomeça a barrinha de progresso da miniatura
      raiz.classList.add("galeria-rodando");
      timer = setTimeout(function () { ir(atual + 1, false); }, intervalo);
    }
    function atualizarPausa() {
      if (!botaoPausa) return;
      botaoPausa.hidden = semMovimento.matches;
      botaoPausa.setAttribute("aria-pressed", pausa.pessoa ? "true" : "false");
      botaoPausa.querySelector(".galeria-pausa-texto").textContent = pausa.pessoa ? "Retomar" : "Pausar";
      botaoPausa.setAttribute("aria-label", pausa.pessoa ? "Retomar a troca automática das imagens" : "Pausar a troca automática das imagens");
    }
    if (botaoPausa) botaoPausa.addEventListener("click", function () { pausa.pessoa = !pausa.pessoa; atualizarPausa(); reiniciar(); });
    raiz.addEventListener("pointerenter", function (ev) { if (ev.pointerType === "mouse") { pausa.ponteiro = true; reiniciar(); } });
    raiz.addEventListener("pointerleave", function (ev) { if (ev.pointerType === "mouse") { pausa.ponteiro = false; reiniciar(); } });
    raiz.addEventListener("focusin", function () { pausa.foco = true; reiniciar(); });
    raiz.addEventListener("focusout", function (ev) { if (!raiz.contains(ev.relatedTarget)) { pausa.foco = false; reiniciar(); } });
    document.addEventListener("visibilitychange", function () { pausa.aba = document.hidden; reiniciar(); });
    if (semMovimento.addEventListener) semMovimento.addEventListener("change", function () { atualizarPausa(); reiniciar(); });

    // Setas, miniaturas e links #foto-N: trocam sem rolar a página nem mexer no histórico.
    raiz.addEventListener("click", function (ev) {
      var b = ev.target.closest("[data-ir]");
      if (b) { ir(atual + Number(b.dataset.ir), true); return; }
      var a = ev.target.closest("a[href^='#foto-']");
      if (a) { ev.preventDefault(); ir(Number(a.getAttribute("href").split("-").pop()) - 1, true); }
    });
    raiz.addEventListener("keydown", function (ev) {
      if (ev.key !== "ArrowLeft" && ev.key !== "ArrowRight") return;
      ev.preventDefault();
      ir(atual + (ev.key === "ArrowLeft" ? -1 : 1), true);
    });

    // Arraste com o dedo ou o mouse: segue o ponteiro; passa de imagem com 40 px ou um gesto rápido.
    var x0 = null, y0 = 0, t0 = 0, dx = 0, arrastou = false;
    palco.addEventListener("pointerdown", function (ev) {
      if (ev.button !== 0 || ev.target.closest("button")) return;
      x0 = ev.clientX; y0 = ev.clientY; t0 = Date.now(); dx = 0; arrastou = false;
    });
    palco.addEventListener("pointermove", function (ev) {
      if (x0 === null) return;
      dx = ev.clientX - x0;
      if (!arrastou && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(ev.clientY - y0)) {
        arrastou = true;
        palco.setPointerCapture(ev.pointerId);
        raiz.classList.add("galeria-arrastando");
      }
      if (arrastou) trilho.style.transform = "translateX(calc(" + (-100 * atual) + "% + " + dx + "px))";
    });
    function soltar() {
      if (x0 === null) return;
      var rapido = Math.abs(dx) > 20 && Date.now() - t0 < 250;
      raiz.classList.remove("galeria-arrastando");
      x0 = null;
      if (!arrastou) return;
      if (Math.abs(dx) > 40 || rapido) ir(atual + (dx < 0 ? 1 : -1), true); else ir(atual, true);
    }
    palco.addEventListener("pointerup", soltar);
    palco.addEventListener("pointercancel", soltar);
    // Clique na imagem (sem arrastar) abre a tela cheia.
    palco.addEventListener("click", function (ev) {
      if (arrastou) { ev.preventDefault(); arrastou = false; return; }
      if (ev.target.tagName === "IMG" || ev.target.closest("[data-ampliar]")) abrirTela();
    });

    // Tela cheia: a mesma sequência, maior, com setas, contador e Esc para fechar.
    var dialogo = null;
    function abrirTela() {
      if (!dialogo) {
        dialogo = document.createElement("dialog");
        dialogo.className = "galeria-tela-cheia";
        dialogo.setAttribute("aria-label", "Imagens do evento em tela cheia");
        dialogo.innerHTML = '<button type="button" class="galeria-fechar" aria-label="Fechar tela cheia">'+"<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><path d='M18 6 6 18' /><path d='m6 6 12 12' /></svg>"+'</button>' +
          '<figure><img alt=""><figcaption aria-live="polite"></figcaption></figure>' +
          '<button type="button" class="galeria-seta galeria-ant" aria-label="Imagem anterior">'+"<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><path d='m15 18-6-6 6-6'/></svg>"+'</button>' +
          '<button type="button" class="galeria-seta galeria-prox" aria-label="Próxima imagem">'+"<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><path d='m9 18 6-6-6-6'/></svg>"+'</button>';
        document.body.appendChild(dialogo);
        dialogo.querySelector(".galeria-fechar").addEventListener("click", function () { dialogo.close(); });
        dialogo.querySelector(".galeria-ant").addEventListener("click", function () { mostrarTela(atual - 1); });
        dialogo.querySelector(".galeria-prox").addEventListener("click", function () { mostrarTela(atual + 1); });
        dialogo.addEventListener("keydown", function (ev) {
          if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") { ev.preventDefault(); mostrarTela(atual + (ev.key === "ArrowLeft" ? -1 : 1)); }
        });
        dialogo.addEventListener("click", function (ev) { if (ev.target === dialogo) dialogo.close(); });
        dialogo.addEventListener("close", function () { pausa.tela = false; ir(atual, true); });
      }
      pausa.tela = true;
      mostrarTela(atual);
      dialogo.showModal();
    }
    function mostrarTela(k) {
      atual = (k + fotos.length) % fotos.length;
      var origem = fotos[atual].querySelector("img"), img = dialogo.querySelector("img");
      img.src = origem.currentSrc || origem.src;
      img.alt = origem.alt;
      dialogo.querySelector("figcaption").textContent = (atual + 1) + " de " + fotos.length + (origem.alt ? " · " + origem.alt : "");
    }

    atualizarPausa();
    ir(0, false);
  });
})();
