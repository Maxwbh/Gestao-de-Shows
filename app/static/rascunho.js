// Salvamento automático do rascunho (HU-141): salva os textos alguns segundos depois de cada
// alteração e mostra "Salvo às HH:MM". Se falhar, mostra "Não foi possível salvar" com
// Tentar novamente e mantém o que foi digitado. Sem JS, os botões continuam salvando.
(function () {
  var form = document.querySelector("form[data-autosalvar]");
  if (!form) return;
  var texto = form.querySelector(".estado-texto");
  var tentar = form.querySelector(".tentar-de-novo");
  var ESPERA = 2500;
  var timer = null, emAndamento = false, pendente = false, sujo = false, enviando = false;

  function estado(msg, falhou) {
    texto.textContent = msg;
    tentar.hidden = !falhou;
  }

  function salvar() {
    clearTimeout(timer);
    if (emAndamento) { pendente = true; return; }
    emAndamento = true; pendente = false; sujo = false;
    estado("Salvando…", false);
    var dados = new FormData(form);
    dados.delete("imagens");
    dados.set("acao", "autosalvar");
    fetch(form.getAttribute("action") || location.pathname, {
      method: "POST", body: dados, credentials: "same-origin", headers: { "X-Requested-With": "fetch" }
    }).then(function (r) {
      return r.json().then(function (j) { return { status: r.status, j: j }; });
    }).then(function (res) {
      if (res.j.ok) {
        estado("Salvo às " + res.j.hora, false);
        if (res.j.url && location.pathname !== res.j.url) {
          // Evento criado agora: os próximos envios vão para ele, não para "novo".
          history.replaceState(null, "", res.j.url);
          form.setAttribute("action", res.j.url);
        }
      } else if (res.status === 422) {
        sujo = true;
        estado(res.j.erro, false);
      } else {
        sujo = true;
        estado(res.j.erro || "Não foi possível salvar", res.status !== 409);
      }
    }).catch(function () {
      sujo = true;
      estado("Não foi possível salvar", true);
    }).finally(function () {
      emAndamento = false;
      if (pendente) salvar();
    });
  }

  function alterou(ev) {
    if (ev.target.type === "file") return;
    sujo = true;
    estado("Alterações não salvas", false);
    clearTimeout(timer);
    timer = setTimeout(salvar, ESPERA);
  }

  form.addEventListener("input", alterou);
  form.addEventListener("change", alterou);
  tentar.addEventListener("click", salvar);
  form.addEventListener("submit", function () { enviando = true; clearTimeout(timer); });
  window.addEventListener("beforeunload", function (ev) {
    if (sujo && !enviando) { ev.preventDefault(); ev.returnValue = ""; }
  });
})();
