// Salvamento automático do rascunho (HU-141): salva os textos alguns segundos depois de cada
// alteração e mostra "Salvo às HH:MM". Se falhar, o erro aparece uma vez só, no aviso do alto do
// formulário, com Tentar novamente; o cabeçalho mostra o estado breve e o rodapé não repete o erro.
// Salvar e continuar (e Salvar e sair / voltar à revisão) grava antes e só avança com a gravação
// confirmada; se falhar, a pessoa fica na etapa com tudo o que digitou (revisão de UX, 4ª rodada, P0).
// Sem JS, os botões continuam salvando pelo envio normal do formulário.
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
  // Ícones só em Falha ao salvar e Tentar novamente (revisão de UX, 4ª rodada).
  var ICONE_FALHA = '<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'20\' height=\'20\' viewBox=\'0 0 24 24\' fill=\'none\' stroke=\'currentColor\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\' aria-hidden=\'true\' focusable=\'false\' class=\'icone\'><circle cx=\'12\' cy=\'12\' r=\'10\'/><line x1=\'12\' x2=\'12\' y1=\'8\' y2=\'12\'/><line x1=\'12\' x2=\'12.01\' y1=\'16\' y2=\'16\'/></svg>';
  var ICONE_OK = "<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><path d='M20 6 9 17l-5-5' /></svg>";
  var ICONE_TENTAR = '<svg xmlns=\'http://www.w3.org/2000/svg\' width=\'20\' height=\'20\' viewBox=\'0 0 24 24\' fill=\'none\' stroke=\'currentColor\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\' aria-hidden=\'true\' focusable=\'false\' class=\'icone\'><path d=\'M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8\'/><path d=\'M21 3v5h-5\'/></svg>';
  alerta.innerHTML = '<p><strong class="com-icone">' + ICONE_FALHA + 'Não foi possível salvar.</strong> <span class="alerta-detalhe">Seus dados continuam nesta tela; ' +
    'não feche a página antes de salvar.</span></p><button type="button" class="botao com-icone">' + ICONE_TENTAR + 'Tentar novamente</button>';
  form.insertBefore(alerta, form.firstChild);
  alerta.querySelector("button").addEventListener("click", salvar);

  var avancar = form.querySelectorAll('.acoes button[name="acao"][value="proximo"], .acoes button[name="acao"][value="revisao"]');

  function estado(msg, falhou) {
    // Com falha, o rodapé fica calado: o aviso do alto já diz o que houve e como resolver.
    texto.textContent = falhou ? "" : msg;
    tentar.hidden = true;
    alerta.hidden = !falhou;
    // Enquanto não salvou, o botão de avançar deixa de ser a ação em destaque.
    avancar.forEach(function (b) { b.classList.toggle("botao", !falhou); b.classList.toggle("botao-secundario", !!falhou); });
    var ok = /^Salvo às/.test(msg);
    // O topo do assistente acompanha o rodapé, com a cor do estado: salvo, pendente ou falha.
    if (topo && msg !== "Salvando…") {
      if (falhou) { topo.innerHTML = '<span class="com-icone">' + ICONE_FALHA + 'Não salvo</span>'; }
      else if (ok) { topo.innerHTML = '<span class="com-icone">' + ICONE_OK + '</span>'; topo.firstChild.appendChild(document.createTextNode(msg)); }
      else { topo.textContent = "Alterações não salvas"; }
      topo.classList.toggle("salvo-pendente", !ok && !falhou);
      topo.classList.toggle("salvo-erro", !!falhou);
    }
  }

  var emCurso = null;

  // Devolve uma promessa com "ok", "invalido" (o servidor mostra os erros no envio normal) ou "falhou".
  function salvar() {
    clearTimeout(timer);
    if (emAndamento) {
      // Já está salvando: o que mudou depois vai no salvamento seguinte, que começa ao terminar este.
      pendente = true;
      return emCurso.then(function () { return emCurso; });
    }
    emAndamento = true; pendente = false; sujo = false;
    estado("Salvando…", false);
    var dados = new FormData(form);
    dados.delete("imagens");
    dados.set("acao", "autosalvar");
    emCurso = fetch(form.getAttribute("action") || location.pathname, {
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
        return "ok";
      } else if (res.status === 422 || res.status === 409) {
        sujo = true;
        estado(res.j.erro, false);
        return "invalido";
      }
      sujo = true;
      estado(res.j.erro || "Não foi possível salvar", true);
      return "falhou";
    }).catch(function () {
      sujo = true;
      estado("Não foi possível salvar", true);
      return "falhou";
    }).finally(function () {
      emAndamento = false;
      if (pendente) salvar();
    });
    return emCurso;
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

  var confirmado = false;
  form.addEventListener("submit", function (ev) {
    var botao = ev.submitter;
    var acao = botao && botao.name === "acao" ? botao.value : "";
    clearTimeout(timer);
    if (confirmado || ["proximo", "sair", "revisao"].indexOf(acao) < 0) { enviando = true; return; }
    // Grava primeiro; só segue com a gravação confirmada.
    ev.preventDefault();
    var rotulo = botao.textContent;
    botao.disabled = true;
    botao.setAttribute("aria-busy", "true");
    botao.textContent = "Salvando…";
    salvar().then(function (r) {
      botao.disabled = false;
      botao.removeAttribute("aria-busy");
      botao.textContent = rotulo;
      if (r === "falhou") {
        alerta.querySelector(".alerta-detalhe").textContent =
          "Você continua nesta etapa e nada do que digitou se perdeu. Tente de novo antes de seguir.";
        alerta.scrollIntoView({ block: "center" });
        alerta.querySelector("button").focus();
        return;
      }
      confirmado = true;
      enviando = true;
      if (form.requestSubmit) form.requestSubmit(botao); else botao.click();
    });
  });
  window.addEventListener("beforeunload", function (ev) {
    if (sujo && !enviando) { ev.preventDefault(); ev.returnValue = ""; }
  });
})();
