// Cadastro do kit: se o recálculo do resumo ao digitar falhar (rede, servidor, 8 s sem resposta), o resumo
// fica esmaecido com um aviso, e o preço da barra do celular e as prévias dos cupons somem, para ninguém
// confiar num valor antigo (R4). A próxima resposta boa volta tudo ao normal.
(function () {
  var form = document.querySelector("form.kit-form[hx-post]");
  var resumo = document.getElementById("kit-resumo");
  if (!form || !resumo) return;
  var aviso = resumo.querySelector("[data-resumo-falha]");
  function falhou() {
    resumo.classList.add("desatualizado");
    if (aviso) aviso.hidden = false;
    var barra = document.getElementById("kit-barra-preco");
    if (barra) barra.textContent = "—";
    form.querySelectorAll("[id^=previa-]").forEach(function (p) { p.hidden = true; });
  }
  ["htmx:sendError", "htmx:responseError", "htmx:timeout"].forEach(function (nome) {
    form.addEventListener(nome, falhou);
  });
  form.addEventListener("htmx:afterRequest", function (ev) {
    if (!ev.detail.successful) return;
    resumo.classList.remove("desatualizado");
    if (aviso) aviso.hidden = true;
  });
})();
