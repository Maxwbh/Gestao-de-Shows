// Etapa Ingresso (MS-UX08): mostra o resultado em vez de explicar. Selo Gratuito com preço zero, preço da meia
// calculado, datas só com "Datas próprias" e código de acesso só no ingresso oculto. Sem JS, tudo aparece.
(function () {
  var form = document.querySelector("form");
  var preco = document.getElementById("preco_inteira");
  if (!form || !preco) return;
  function numero(texto) {
    var t = String(texto || "").trim().replace(/\s|R\$/g, "");
    if (t.indexOf(",") >= 0) t = t.replace(/\./g, "").replace(",", ".");
    var n = parseFloat(t);
    return isFinite(n) ? n : null;
  }
  function reais(n) { return "R$ " + n.toFixed(2).replace(".", ","); }
  function valor(nome) { var c = form.querySelector("input[name=" + nome + "]:checked"); return c ? c.value : null; }
  function mostrar(sel, sim) {
    var el = form.querySelector(sel);
    if (el && !el.querySelector("[aria-invalid=true]")) el.hidden = !sim;
  }
  function aplicar() {
    var inteira = numero(preco.value);
    var selo = form.querySelector("[data-selo-gratuito]");
    if (selo) selo.hidden = inteira !== 0;
    var previa = form.querySelector("[data-meia-previa]");
    var meia = form.querySelector("input[name=tem_meia]");
    if (previa && meia) {
      var m = null;
      if (meia.checked && inteira !== null) {
        if (valor("meia_regra") === "valor_fixo") m = numero((document.getElementById("meia_valor") || {}).value);
        else { var pct = numero((document.getElementById("meia_percentual") || {}).value); m = inteira * (pct === null ? 50 : pct) / 100; }
      }
      previa.hidden = m === null;
      if (m !== null) previa.textContent = "Meia " + reais(Math.round(m * 100) / 100);
    }
    mostrar("[data-periodo-datas]", valor("periodo") === "datas");
    mostrar("[data-codigo-acesso]", valor("visivel") === "0");
  }
  form.addEventListener("input", aplicar);
  form.addEventListener("change", aplicar);
  aplicar();
})();
