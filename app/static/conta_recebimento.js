// Conta de recebimento (MS-UX03): mostra só os campos do certificado escolhido, o alerta de produção
// quando o ambiente é Produção e as parcelas do Pix Automático quando ele está marcado. Sem JS, tudo aparece.
(function () {
  var form = document.getElementById("form-conta");
  if (!form) return;
  function aplicar() {
    var tipo = (form.querySelector("input[name=certificado_tipo]:checked") || {}).value || "pem";
    form.querySelectorAll("[data-certificado]").forEach(function (c) { c.hidden = c.dataset.certificado !== tipo; });
    var amb = (form.querySelector("input[name=ambiente]:checked") || {}).value;
    var alerta = form.querySelector("[data-ambiente-producao]");
    if (alerta) alerta.hidden = amb !== "producao";
    var auto = form.querySelector("input[name=kits_pix_automatico]");
    var parcelas = form.querySelector("#pix_automatico_parcelas_max");
    if (auto && parcelas) parcelas.closest(".campo").hidden = !auto.checked && !parcelas.matches("[aria-invalid=true]");
  }
  form.addEventListener("change", aplicar);
  aplicar();
})();
