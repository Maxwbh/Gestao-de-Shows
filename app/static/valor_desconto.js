// Valor do desconto (cupom e lote): só números e uma vírgula, até 2 casas; a unidade
// (R$ antes, % depois) acompanha o Tipo de desconto. Sem JavaScript, o campo segue aceitando o texto.
(function () {
  function limpar(v) {
    let s = v.replace(/\./g, ",").replace(/[^\d,]/g, "");
    const i = s.indexOf(",");
    if (i >= 0) s = s.slice(0, i + 1) + s.slice(i + 1).replace(/,/g, "").slice(0, 2);
    return s;
  }
  function unidade(form) {
    const tipo = form.querySelector('[name="tipo_desconto"]');
    form.querySelectorAll("[data-unidade-por]").forEach((el) => {
      el.classList.toggle("unidade-depois", tipo && tipo.value === "percentual");
    });
  }
  document.addEventListener("input", (e) => {
    if (!e.target.matches("[data-mascara-valor]")) return;
    const novo = limpar(e.target.value);
    if (novo !== e.target.value) e.target.value = novo;
  });
  document.addEventListener("change", (e) => { if (e.target.name === "tipo_desconto" && e.target.form) unidade(e.target.form); });
  document.addEventListener("DOMContentLoaded", () => document.querySelectorAll("form").forEach(unidade));
})();
