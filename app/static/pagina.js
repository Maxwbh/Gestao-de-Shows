// Página do evento (B02): botões − e + na quantidade e total que muda sozinho.
// Sem JS, os campos numéricos funcionam e o total aparece no carrinho.
(function () {
  var form = document.querySelector(".quadro-compra");
  if (!form) return;
  var campos = Array.prototype.slice.call(form.querySelectorAll("input[data-preco]"));
  var total = document.getElementById("total-compra");
  var botao = form.querySelector("button.botao-largo");
  var rotulo = botao.textContent;
  var brl = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });

  function valor(c) { return Math.max(0, parseInt(c.value, 10) || 0); }
  function doTipo(tipo) {
    return campos.filter(function (c) { return c.dataset.tipo === tipo; })
      .reduce(function (soma, c) { return soma + valor(c); }, 0);
  }

  function atualizar() {
    var qtd = 0, soma = 0;
    campos.forEach(function (c) {
      qtd += valor(c);
      soma += valor(c) * parseFloat(c.dataset.preco);
      var cheio = doTipo(c.dataset.tipo) >= parseInt(c.max, 10);
      c.parentNode.querySelector(".mais").disabled = cheio;
      c.parentNode.querySelector(".menos").disabled = valor(c) === 0;
    });
    total.hidden = false;
    total.querySelector(".valor").textContent = brl.format(soma);
    var parcelas = total.dataset.parcelas;
    total.querySelector(".parcelas").textContent = parcelas && soma > 0 ? "· cartão " + parcelas : "";
    botao.textContent = qtd ? "Adicionar " + qtd + (qtd === 1 ? " ingresso" : " ingressos") : rotulo;
  }

  campos.forEach(function (c) {
    var menos = document.createElement("button"), mais = document.createElement("button");
    menos.type = mais.type = "button";
    menos.className = "passo menos"; mais.className = "passo mais";
    menos.textContent = "−"; mais.textContent = "+";
    menos.setAttribute("aria-label", "Menos " + c.dataset.nome);
    mais.setAttribute("aria-label", "Mais " + c.dataset.nome);
    var grupo = document.createElement("span");
    grupo.className = "passos";
    c.parentNode.insertBefore(grupo, c);
    grupo.appendChild(menos); grupo.appendChild(c); grupo.appendChild(mais);
    menos.addEventListener("click", function () { c.value = Math.max(0, valor(c) - 1); atualizar(); });
    mais.addEventListener("click", function () { c.value = valor(c) + 1; atualizar(); });
    c.addEventListener("input", atualizar);
  });
  atualizar();
})();

// Celular: barra fixa "Escolher ingressos" enquanto o quadro de ingressos não está à vista (30/12/2026).
(function () {
  var barra = document.querySelector("[data-barra-compra]");
  var quadro = document.querySelector(".quadro-ingressos");
  if (!barra || !quadro || !("IntersectionObserver" in window)) return;
  var topo = document.querySelector(".pagina-cabeca");
  var visiveis = new Set();
  new IntersectionObserver(function (entradas) {
    entradas.forEach(function (e) { if (e.isIntersecting) visiveis.add(e.target); else visiveis.delete(e.target); });
    // Some quando o quadro de ingressos ou o botão do topo estão na tela.
    barra.hidden = visiveis.size > 0;
  }).observe(quadro);
  var atalho = topo && topo.querySelector(".atalho-ingressos");
  if (atalho) new IntersectionObserver(function (entradas) {
    entradas.forEach(function (e) { if (e.isIntersecting) visiveis.add(e.target); else visiveis.delete(e.target); });
    barra.hidden = visiveis.size > 0;
  }).observe(atalho);
})();
