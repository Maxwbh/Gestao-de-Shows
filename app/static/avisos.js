// Avisos flutuantes (mesmo modelo do showToast do gestao-contrato): no canto superior direito, com × para fechar.
// Sucesso e informação somem sozinhos em 6 s (pausa com o mouse em cima ou com o foco dentro); erro e atenção
// ficam até a pessoa fechar. window.avisar("Texto", "success" | "info" | "warning" | "error") cria um aviso pelo JS.
(function () {
  var ICONE_X = "<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><path d='M18 6 6 18'/><path d='m6 6 12 12'/></svg>";
  var SOMEM = ["success", "info"];

  function caixa() {
    var c = document.querySelector(".avisos-flutuantes");
    if (!c) {
      c = document.createElement("div");
      c.className = "avisos-flutuantes";
      document.body.appendChild(c);
    }
    return c;
  }

  function tirar(a) {
    a.classList.add("aviso-saindo");
    setTimeout(function () { a.remove(); }, 300);
  }

  function preparar(a) {
    if (a.dataset.pronto) return;
    a.dataset.pronto = "1";
    var fechar = a.querySelector("[data-fechar-aviso]");
    if (!fechar) {
      fechar = document.createElement("button");
      fechar.type = "button";
      fechar.className = "aviso-fechar";
      fechar.setAttribute("data-fechar-aviso", "");
      fechar.setAttribute("aria-label", "Fechar aviso");
      fechar.title = "Fechar";
      fechar.innerHTML = ICONE_X;
      a.appendChild(fechar);
    }
    fechar.hidden = false;
    fechar.addEventListener("click", function () { tirar(a); });
    var tipo = (a.className.match(/aviso-(success|info|warning|error)/) || [])[1] || "info";
    if (SOMEM.indexOf(tipo) < 0) return;
    var restante = 6000, inicio, timer;
    function contar() { inicio = Date.now(); timer = setTimeout(function () { tirar(a); }, restante); }
    function pausar() { clearTimeout(timer); restante -= Date.now() - inicio; }
    a.addEventListener("mouseenter", pausar);
    a.addEventListener("mouseleave", contar);
    a.addEventListener("focusin", pausar);
    a.addEventListener("focusout", contar);
    contar();
  }

  window.avisar = function (texto, tipo) {
    tipo = tipo || "info";
    var a = document.createElement("div");
    a.className = "aviso aviso-" + tipo + " aviso-flutuante";
    a.setAttribute("role", tipo === "error" || tipo === "warning" ? "alert" : "status");
    var p = document.createElement("p");
    p.textContent = texto;
    a.appendChild(p);
    caixa().appendChild(a);
    posicionar();
    preparar(a);
    return a;
  };

  // Logo abaixo do cabeçalho da página, para não cobrir o menu da conta.
  function posicionar() {
    var c = document.querySelector(".avisos-flutuantes"), topo = document.querySelector("body > header");
    if (!c || !topo) return;
    var fim = topo.getBoundingClientRect().bottom;
    c.style.top = Math.max(8, fim + 8) + "px";
  }

  document.addEventListener("DOMContentLoaded", function () {
    posicionar();
    window.addEventListener("scroll", posicionar, { passive: true });
    document.querySelectorAll(".aviso-flutuante").forEach(preparar);
  });
})();
