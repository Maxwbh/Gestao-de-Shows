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

  var topo = document.querySelector(".assistente-topo .salvo");

  // Falha ao salvar: um aviso no alto do formulário, que não some sozinho, diz que nada se
  // perdeu e oferece Tentar novamente (revisão de UX, P0). Some quando um salvamento dá certo.
  var alerta = document.createElement("div");
  alerta.className = "alerta-salvamento";
  alerta.setAttribute("role", "alert");
  alerta.hidden = true;
  alerta.innerHTML = '<p><strong>Não foi possível salvar.</strong> Seus dados continuam nesta tela; ' +
    'não feche a página antes de salvar.</p><button type="button" class="botao">Tentar novamente</button>';
  form.insertBefore(alerta, form.firstChild);
  alerta.querySelector("button").addEventListener("click", salvar);

  function estado(msg, falhou) {
    texto.textContent = msg;
    tentar.hidden = !falhou;
    alerta.hidden = !falhou;
    var ok = /^Salvo às/.test(msg);
    // O topo do assistente acompanha o rodapé, com a cor do estado: salvo, pendente ou falha.
    if (topo && msg !== "Salvando…") {
      topo.textContent = ok ? "✓ " + msg : falhou ? "⚠ Não foi possível salvar" : "Alterações não salvas";
      topo.classList.toggle("salvo-pendente", !ok && !falhou);
      topo.classList.toggle("salvo-erro", !!falhou);
    }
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
        // Sessão ou ingresso criado agora: guarda o id para o próximo salvamento não criar outro.
        Object.keys(res.j.campos || {}).forEach(function (nome) {
          var campo = form.elements[nome];
          if (campo) campo.value = res.j.campos[nome];
        });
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
    if (ev.target.type === "file" || (ev.target.name || "").indexOf("novo-") === 0) return;
    sujo = true;
    estado("Alterações não salvas", false);
    clearTimeout(timer);
    timer = setTimeout(salvar, ESPERA);
  }

  if (form.hasAttribute("data-pendente")) {
    // A tela voltou do servidor sem salvar (ex.: + Adicionar sessão): salva o que veio digitado.
    sujo = true;
    estado("Alterações não salvas", false);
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
