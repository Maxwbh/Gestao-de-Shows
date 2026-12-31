// Participantes (B05): carrossel de eventos, progresso, "Usar dados de outra sessão",
// botão principal que leva ao próximo ingresso vazio e resumo da compra no celular.
// Sem JS, os eventos ficam um abaixo do outro e o formulário envia como sempre.
(function () {
  var form = document.querySelector("[data-participantes]");
  if (!form) return;
  form.classList.add("js");
  var secoes = Array.prototype.slice.call(form.querySelectorAll(".part-evento"));
  var fichas = Array.prototype.slice.call(form.querySelectorAll("fieldset.participante"));
  var carrossel = form.querySelector("[data-carrossel]");
  var nav = form.querySelector(".part-nav");
  var atual = 0;
  form.querySelectorAll("fieldset.participante input[aria-invalid=true]").forEach(function (i) { i.dataset.erroValor = i.value; });

  function campos(f) { return { nome: f.querySelector("input[id^=nome-]"), email: f.querySelector("input[id^=email-]") }; }
  function letras(t) { return (t.match(/\p{L}/gu) || []).length; }
  // Pendente = nome ou e-mail vazio. Com erro = e-mail fora do formato ou campo que o servidor recusou e ainda não
  // mudou. Só o válido conta no progresso (2ª revisão de UX: com e-mail recusado, mostrava 3/3 e "Ir para pagamento").
  // A validação definitiva continua no servidor.
  var FORMATO = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  function completo(f) { var c = campos(f); return letras(c.nome.value) >= 2 && c.email.value.trim() !== ""; }
  function recusado(i) { return i.dataset.erroValor !== undefined && i.value === i.dataset.erroValor; }
  function campoComErro(f) {
    var c = campos(f), e = c.email.value.trim();
    if (recusado(c.nome)) return c.nome;
    if (recusado(c.email) || (e && !FORMATO.test(e))) return c.email;
    return null;
  }
  function valido(f) { return completo(f) && !campoComErro(f); }
  function comErro() { return fichas.filter(function (f) { return campoComErro(f); })[0]; }
  function secaoDe(el) { return secoes.indexOf(el.closest(".part-evento")); }

  function mostrar(k) {
    if (!carrossel) return;
    atual = (k + secoes.length) % secoes.length;
    secoes.forEach(function (s, j) {
      var antes = s.hidden;
      s.hidden = j !== atual;
      if (antes && !s.hidden) { s.classList.remove("part-entrando"); void s.offsetWidth; s.classList.add("part-entrando"); }
    });
    nav.querySelectorAll("[data-ponto]").forEach(function (b, j) {
      b.setAttribute("aria-current", j === atual ? "true" : "false");
      if (j === atual && b.scrollIntoView) b.scrollIntoView({ block: "nearest", inline: "nearest" });
    });
    nav.querySelector(".part-posicao").textContent = "Evento " + (atual + 1) + " de " + secoes.length;
    atualizar();
  }

  function pendente() {
    // Primeiro ingresso vazio, começando pelo evento à vista.
    var ordem = fichas.filter(function (f) { return secaoDe(f) === atual; }).concat(fichas.filter(function (f) { return secaoDe(f) !== atual; }));
    return ordem.filter(function (f) { return !completo(f); })[0];
  }

  function outros(f) {
    // Pessoas já preenchidas em outras sessões (sem repetir), para copiar nome e e-mail.
    var vistas = {}, lista = [];
    fichas.forEach(function (o) {
      if (o.dataset.sessao === f.dataset.sessao || !valido(o)) return;
      var c = campos(o), chave = c.nome.value.trim().toLowerCase() + "|" + c.email.value.trim().toLowerCase();
      if (vistas[chave]) return;
      vistas[chave] = true;
      lista.push({ nome: c.nome.value.trim(), email: c.email.value.trim() });
    });
    return lista;
  }

  function atualizar() {
    var feitos = 0, ruim = comErro();
    fichas.forEach(function (f) {
      var c = campos(f), ok = valido(f), errado = campoComErro(f);
      if (ok) feitos++;
      f.classList.toggle("part-completo", ok);
      // Erro do servidor some quando o campo muda; o de formato aparece quando o e-mail perde o foco.
      [c.nome, c.email].forEach(function (i) {
        if (i.dataset.erroValor !== undefined && !recusado(i)) {
          i.removeAttribute("aria-invalid");
          var p = document.getElementById(i.id + "-erro");
          if (p) p.hidden = true;
        } else if (recusado(i)) {
          i.setAttribute("aria-invalid", "true");
          var q = document.getElementById(i.id + "-erro");
          if (q) q.hidden = false;
        }
      });
      if (errado === c.email && !recusado(c.email) && c.email.dataset.saiu) c.email.setAttribute("aria-invalid", "true");
      else if (!recusado(c.email) && c.email.getAttribute("aria-invalid") === "true" && !errado) c.email.removeAttribute("aria-invalid");
      f.querySelector(".part-reusar").hidden = !!(c.nome.value.trim() || c.email.value.trim()) || !outros(f).length;
      var alvo = form.querySelector('[data-resumo-item="' + f.dataset.item + '"]');
      if (alvo) alvo.textContent = c.nome.value.trim() || "Falta preencher";
    });
      var ICONE_OK = "<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><path d='M20 6 9 17l-5-5' /></svg>";
    // Abas: "2/3" por evento; ícone check quando o evento está completo.
    secoes.forEach(function (s, k) {
      var el = form.querySelector('[data-prog="' + k + '"]');
      if (!el) return;
      var dele = fichas.filter(function (f) { return secaoDe(f) === k; });
      var ok = dele.filter(valido).length;
      var tudo = ok === dele.length;
      if (tudo) el.innerHTML = ICONE_OK; else el.textContent = ok + "/" + dele.length;
      el.closest(".part-aba").classList.toggle("part-aba-completa", tudo);
      el.closest(".part-aba").setAttribute("aria-label", s.querySelector("h2").textContent.trim() + ": " +
        (tudo ? "todos preenchidos" : ok + " de " + dele.length + " válidos"));
    });
    var palavra = ruim ? " válido" : " preenchido", plural = fichas.length > 1 ? "s" : "";
    var progresso = form.querySelector(".part-progresso");
    if (progresso) progresso.textContent = feitos + "/" + fichas.length + palavra + plural;
    var barraProg = form.querySelector("[data-barra-prog]");
    if (barraProg) barraProg.textContent = feitos + " de " + fichas.length + palavra + plural;
    var p = pendente(), texto;
    if (ruim) texto = "Corrigir " + rotulo(ruim).toLowerCase();
    else if (!p) texto = form.dataset.textoFinal;
    else if (carrossel && secaoDe(p) !== atual) texto = "Ir ao próximo evento";
    else texto = "Preencher " + p.querySelector("legend").firstChild.textContent.trim().toLowerCase();
    form.querySelectorAll("[data-principal]").forEach(function (b) { b.textContent = texto; });
  }

  function focar(f) {
    var c = campos(f), alvo = letras(c.nome.value) >= 2 ? c.email : c.nome;
    alvo.focus();
  }

  // Ingresso preenchido vira uma linha "Nome · e-mail · Editar" quando o foco sai dele; com erro do servidor fica aberto
  // (avaliação com 100 contas, 30/12/2026: 6 ingressos ocupavam 3.000 px no celular).
  function rotulo(f) { return f.querySelector("legend").firstChild.textContent.trim(); }
  function abrirFicha(f) { f.classList.remove("part-recolhido"); f.querySelector(".part-linha").hidden = true; }
  function recolher(f) {
    var c = campos(f), pode = valido(f) && !f.querySelector("[aria-invalid=true]") && !f.contains(document.activeElement);
    var linha = f.querySelector(".part-linha");
    f.classList.toggle("part-recolhido", pode);
    linha.hidden = !pode;
    if (!pode) return;
    linha.querySelector(".part-linha-nome").textContent = c.nome.value.trim();
    linha.querySelector(".part-linha-email").textContent = c.email.value.trim();
    linha.setAttribute("aria-label", "Editar " + rotulo(f).toLowerCase() + ": " + c.nome.value.trim() + ", " + c.email.value.trim());
  }
  fichas.forEach(function (f) {
    var linha = document.createElement("button");
    linha.type = "button";
    linha.className = "part-linha";
    linha.hidden = true;
    linha.innerHTML = "<span class='part-linha-dados'><strong class='part-linha-nome'></strong> <small class='part-linha-email'></small></span><span class='part-linha-editar'>Editar</span>";
    f.querySelector("legend").after(linha);
    linha.addEventListener("click", function () { abrirFicha(f); campos(f).nome.focus(); });
    f.addEventListener("focusout", function () { setTimeout(function () { if (!f.contains(document.activeElement)) recolher(f); }, 0); });
    recolher(f);
  });
  // Links para um campo (resumo de erros e da compra) abrem o ingresso antes de rolar.
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest('a[href^="#nome-"], a[href^="#email-"]');
    var alvo = a && document.getElementById(a.getAttribute("href").slice(1));
    if (alvo && alvo.closest("fieldset.participante")) abrirFicha(alvo.closest("fieldset.participante"));
  }, true);

  form.dataset.textoFinal = form.querySelector("[data-principal]").textContent.trim();
  // Com JS, o próprio botão principal vira "Corrigir ingresso N"; o atalho do servidor (para quem está sem JS) sai.
  var atalho = form.querySelector("[data-corrigir-servidor]");
  if (atalho) {
    atalho.hidden = true;
    form.querySelectorAll(".acao-final [data-principal]").forEach(function (b) { b.className = "botao"; });
  }
  // Formato do e-mail: marca o erro quando o campo perde o foco, não a cada letra.
  fichas.forEach(function (f) {
    campos(f).email.addEventListener("blur", function (ev) { ev.target.dataset.saiu = "1"; atualizar(); });
  });
  form.addEventListener("input", atualizar);
  form.querySelector(".part-barra").hidden = false;

  // Botão principal: enquanto faltar alguém, leva ao ingresso vazio; depois, envia.
  form.querySelectorAll("[data-principal]").forEach(function (b) {
    b.addEventListener("click", function (ev) {
      var ruim = comErro();
      if (ruim) {
        ev.preventDefault();
        if (carrossel && secaoDe(ruim) !== atual) mostrar(secaoDe(ruim));
        abrirFicha(ruim);
        var alvo = campoComErro(ruim);
        alvo.dataset.saiu = "1";
        atualizar();
        alvo.scrollIntoView({ block: "center" });
        alvo.focus();
        return;
      }
      var p = pendente();
      if (!p) return;
      ev.preventDefault();
      if (carrossel && secaoDe(p) !== atual) {
        mostrar(secaoDe(p));
        carrossel.scrollIntoView({ block: "start" });
        nav.querySelector(".part-posicao").focus();
        return;
      }
      p.scrollIntoView({ block: "center" });
      focar(p);
    });
  });

  // Carrossel: setas, pontos, teclado e deslizar o dedo no cartão do evento.
  if (carrossel) {
    nav.hidden = false;
    nav.querySelector(".part-posicao").tabIndex = -1;
    nav.querySelectorAll("[data-ir]").forEach(function (b) { b.addEventListener("click", function () { mostrar(atual + Number(b.dataset.ir)); }); });
    nav.querySelectorAll("[data-ponto]").forEach(function (b) { b.addEventListener("click", function () { mostrar(Number(b.dataset.ponto)); }); });
    nav.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowLeft" || ev.key === "ArrowRight") { ev.preventDefault(); mostrar(atual + (ev.key === "ArrowLeft" ? -1 : 1)); }
    });
    secoes.forEach(function (s) {
      var x0 = 0, y0 = 0, bilhete = s.querySelector(".part-bilhete");
      bilhete.addEventListener("touchstart", function (ev) { x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY; }, { passive: true });
      bilhete.addEventListener("touchend", function (ev) {
        var dx = ev.changedTouches[0].clientX - x0, dy = ev.changedTouches[0].clientY - y0;
        if (Math.abs(dx) > 35 && Math.abs(dx) > Math.abs(dy)) mostrar(atual + (dx < 0 ? 1 : -1));
      });
    });
    // Links para um campo (resumo de erros, resumo da compra) mostram o evento dele antes de rolar.
    document.addEventListener("click", function (ev) {
      var a = ev.target.closest('a[href^="#nome-"], a[href^="#email-"]');
      var alvo = a && document.getElementById(a.getAttribute("href").slice(1));
      if (alvo && secaoDe(alvo) >= 0) mostrar(secaoDe(alvo));
    }, true);
    var erro = form.querySelector(".part-evento [aria-invalid=true]");
    mostrar(erro ? secaoDe(erro) : 0);
  } else {
    atualizar();
  }

  // Diálogos: resumo (celular) e pessoas de outras sessões.
  function abrir(d) { d.showModal(); d.scrollTop = 0; }
  document.querySelectorAll(".part-dialogo [data-fechar]").forEach(function (b) { b.addEventListener("click", function () { b.closest("dialog").close(); }); });
  var dResumo = document.getElementById("dialogo-resumo");
  form.querySelectorAll("[data-abrir-resumo]").forEach(function (b) {
    b.addEventListener("click", function () {
      var corpo = dResumo.querySelector(".part-dialogo-corpo");
      corpo.replaceChildren();
      form.querySelectorAll(".part-resumo-lista, .part-resumo-total").forEach(function (el) { corpo.append(el.cloneNode(true)); });
      abrir(dResumo);
    });
  });
  dResumo.addEventListener("click", function (ev) {
    var a = ev.target.closest("a[href^='#nome-']");
    if (!a) return;
    ev.preventDefault();
    dResumo.close();
    var alvo = document.getElementById(a.getAttribute("href").slice(1));
    abrirFicha(alvo.closest("fieldset"));
    if (carrossel) mostrar(secaoDe(alvo));
    alvo.closest("fieldset").scrollIntoView({ block: "center" });
    alvo.focus({ preventScroll: true });
  });

  var dReusar = document.getElementById("dialogo-reusar"), destino = null;
  fichas.forEach(function (f) {
    f.querySelector(".part-reusar").addEventListener("click", function () {
      destino = f;
      var ul = dReusar.querySelector(".part-pessoas");
      ul.replaceChildren();
      outros(f).forEach(function (pessoa) {
        var li = document.createElement("li"), b = document.createElement("button");
        b.type = "button";
        b.className = "part-pessoa";
        var nome = document.createElement("strong"), email = document.createElement("small");
        nome.textContent = pessoa.nome;
        email.textContent = pessoa.email;
        b.append(nome, email);
        b.addEventListener("click", function () {
          var c = campos(destino);
          abrirFicha(destino);
          c.nome.value = pessoa.nome;
          c.email.value = pessoa.email;
          dReusar.close();
          atualizar();
          c.nome.focus();
        });
        li.append(b);
        ul.append(li);
      });
      abrir(dReusar);
    });
  });
})();
