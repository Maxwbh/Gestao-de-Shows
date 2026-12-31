// Participantes (B05): carrossel por evento e sessão (melhoria 2 da 3.1ª revisão), progresso, "Usar dados de outra sessão",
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
  // Mesmas regras do validate_email do Django (3ª revisão de UX: "ana..lima@" ficava verde e o servidor recusava):
  // parte local em "dot-atom" (sem ponto no início, no fim ou repetido) e domínio com rótulos de até 63 caracteres,
  // sem hífen nas pontas, e terminação com pelo menos 2 caracteres. Letras acentuadas no domínio são aceitas (IDN).
  var LOCAL = /^[-!#$%&'*+/=?^_`{}|~0-9a-z]+(\.[-!#$%&'*+/=?^_`{}|~0-9a-z]+)*$/i;
  var ROTULO = /^[\p{L}\p{N}](?:[\p{L}\p{N}-]{0,61}[\p{L}\p{N}])?$/u;
  function emailValido(e) {
    var arroba = e.lastIndexOf("@");
    if (arroba < 1 || e.length > 320) return false;
    var local = e.slice(0, arroba), rotulos = e.slice(arroba + 1).split(".");
    if (!LOCAL.test(local) || rotulos.length < 2) return false;
    var fim = rotulos[rotulos.length - 1];
    if (fim.length < 2 || /^\d+$/.test(fim)) return false;
    return rotulos.every(function (r) { return ROTULO.test(r); });
  }
  function completo(f) { var c = campos(f); return letras(c.nome.value) >= 2 && c.email.value.trim() !== ""; }
  function recusado(i) { return i.dataset.erroValor !== undefined && i.value === i.dataset.erroValor; }
  function campoComErro(f) {
    var c = campos(f), e = c.email.value.trim();
    if (recusado(c.nome)) return c.nome;
    if (recusado(c.email) || (e && !emailValido(e))) return c.email;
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
    nav.querySelector(".part-posicao").textContent = "Sessão " + (atual + 1) + " de " + secoes.length;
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
      el.closest(".part-aba").setAttribute("aria-label", el.closest(".part-aba").title + ": " +
        (tudo ? "todos preenchidos" : ok + " de " + dele.length + " válidos"));
      var faltam = form.querySelector('[data-faltam="' + k + '"]'), resta = dele.length - ok;
      if (faltam) faltam.textContent = resta ? (resta > 1 ? "Faltam " : "Falta ") + resta + " nesta sessão" : "Sessão completa";
    });
    var palavra = ruim ? " válido" : " preenchido", plural = fichas.length > 1 ? "s" : "";
    var progresso = form.querySelector(".part-progresso");
    if (progresso) progresso.textContent = feitos + "/" + fichas.length + palavra + plural;
    var barraProg = form.querySelector("[data-barra-prog]");
    if (barraProg) barraProg.textContent = feitos + " de " + fichas.length + palavra + plural;
    var p = pendente(), texto;
    if (ruim) texto = "Corrigir " + rotulo(ruim).toLowerCase();
    else if (!p) texto = form.dataset.textoFinal;
    else if (carrossel && secaoDe(p) !== atual) texto = "Ir à próxima sessão";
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
    // Abas que passam da largura: a borda esmaece do lado em que ainda há sessões (3.3ª revisão de UX).
    var abas = nav.querySelector(".part-abas");
    var bordas = function () {
      abas.classList.toggle("mais-esq", abas.scrollLeft > 2);
      abas.classList.toggle("mais-dir", abas.scrollLeft + abas.clientWidth < abas.scrollWidth - 2);
    };
    abas.addEventListener("scroll", bordas, { passive: true });
    window.addEventListener("resize", bordas);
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
    bordas();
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

  // Reserva vencida (3ª revisão de UX): quando o contador local chega a zero ou a pessoa volta de outra aba, o
  // servidor confirma. Vencida, o topo, a barra e os botões mudam juntos para "Reserva expirada" e "Verificar
  // disponibilidade", e as fichas ficam guardadas nesta aba para a próxima reserva.
  var reserva = document.querySelector("[data-reserva-url]");
  var cron = document.querySelector(".cronometro[data-fim]");
  var RASCUNHO = "gs-participantes-rascunho", expirada = false, consultando = false, ultima = 0;
  // Rascunho preso à conta e aos ingressos da reserva vencida (3.1ª revisão de UX): só é oferecido numa reserva
  // da mesma conta com os mesmos ingressos (sessão, entrada e tipo, na mesma ordem), em até 30 min, e só preenche
  // depois de a pessoa pedir. Some ao usar, ao descartar, ao enviar a página ou se não servir.
  var VALIDADE_RASCUNHO = 30 * 60 * 1000;
  function assinatura(f) { return [f.dataset.sessao, f.dataset.entrada, f.dataset.tipo].join(":"); }
  function guardarFichas() {
    try {
      sessionStorage.setItem(RASCUNHO, JSON.stringify({
        conta: reserva.dataset.conta, origem: reserva.dataset.pedido, em: Date.now(),
        itens: fichas.map(function (f) {
          var c = campos(f);
          return { chave: assinatura(f), nome: c.nome.value.trim(), email: c.email.value.trim() };
        }),
      }));
    } catch (erro) { /* armazenamento indisponível: segue sem guardar */ }
  }
  function apagarRascunho() { try { sessionStorage.removeItem(RASCUNHO); } catch (erro) { /* nada a apagar */ } }
  function marcarExpirada() {
    if (expirada) return;
    expirada = true;
    guardarFichas();
    var verificar = reserva.dataset.verificarUrl;
    if (cron) {
      cron.removeAttribute("data-fim");
      cron.setAttribute("role", "alert");
      cron.classList.add("cronometro-vencido");
      cron.textContent = "Reserva expirada. Os lugares podem ter voltado para a venda; suas fichas ficam guardadas.";
    }
    var prazo = form.querySelector("[data-barra-prazo]");
    if (prazo) prazo.textContent = "Reserva expirada";
    form.querySelectorAll('button[name="acao"][value="pagar"]').forEach(function (b) {
      var a = document.createElement("a");
      a.className = "botao";
      a.href = verificar;
      a.textContent = "Verificar disponibilidade";
      b.hidden = true;
      b.after(a);
    });
    form.querySelectorAll("[data-corrigir-servidor]").forEach(function (p) { p.hidden = true; });
  }
  function conferir() {
    if (!reserva || expirada || consultando) return;
    consultando = true;
    ultima = Date.now();
    fetch(reserva.dataset.reservaUrl, { credentials: "same-origin", headers: { Accept: "application/json" }, cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d) return;
        if (d.vencida) marcarExpirada();
        else if (cron && d.fim) cron.dataset.fim = new Date(Date.now() + d.segundos * 1000).toISOString();
      })
      .catch(function () { /* sem rede: tenta de novo no próximo ciclo */ })
      .finally(function () { consultando = false; });
  }
  if (reserva && cron) {
    setInterval(function () {
      if (!expirada && cron.dataset.fim && new Date(cron.dataset.fim) <= new Date() && Date.now() - ultima > 15000) conferir();
    }, 1000);
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible") conferir(); });
    form.addEventListener("submit", function (ev) {
      if (expirada) { ev.preventDefault(); window.location.href = reserva.dataset.verificarUrl; }
    });
  }
  // Fichas de uma reserva que venceu nesta aba: oferecidas na reserva seguinte, nunca preenchidas sem pedir.
  try {
    var guardado = JSON.parse(sessionStorage.getItem(RASCUNHO) || "null");
    var serve = guardado && reserva && Array.isArray(guardado.itens)
      && guardado.conta === reserva.dataset.conta && guardado.origem !== reserva.dataset.pedido
      && Date.now() - guardado.em < VALIDADE_RASCUNHO
      && guardado.itens.length === fichas.length
      && guardado.itens.every(function (p, k) { return p.chave === assinatura(fichas[k]); })
      && guardado.itens.some(function (p) { return p.nome || p.email; });
    if (guardado && reserva && guardado.origem !== reserva.dataset.pedido && !serve) apagarRascunho();
    if (serve) {
      var oferta = document.createElement("div");
      oferta.className = "aviso aviso-info part-rascunho";
      oferta.setAttribute("role", "status");
      var texto = document.createElement("p");
      texto.textContent = "Sua reserva anterior venceu com os mesmos ingressos. Quer usar os participantes que você tinha preenchido?";
      var botoes = document.createElement("div");
      botoes.className = "linha-botoes";
      var usar = document.createElement("button");
      usar.type = "button"; usar.className = "botao-secundario"; usar.textContent = "Usar participantes anteriores";
      var descartar = document.createElement("button");
      descartar.type = "button"; descartar.className = "link"; descartar.textContent = "Descartar";
      botoes.append(usar, descartar);
      oferta.append(texto, botoes);
      form.before(oferta);
      descartar.addEventListener("click", function () { apagarRascunho(); oferta.remove(); });
      usar.addEventListener("click", function () {
        var preenchidas = 0, mantidas = 0;
        fichas.forEach(function (f, k) {
          var p = guardado.itens[k], c = campos(f);
          if (!p || !(p.nome || p.email)) return;
          // Ficha já editada nesta página fica como está (a 1ª pode vir com os dados da conta: essa pode ser trocada).
          var editada = c.nome.value !== c.nome.defaultValue || c.email.value !== c.email.defaultValue;
          if (editada) { mantidas++; return; }
          c.nome.value = p.nome; c.email.value = p.email; preenchidas++;
        });
        apagarRascunho();
        texto.textContent = preenchidas + (preenchidas === 1 ? " ficha preenchida" : " fichas preenchidas")
          + (mantidas ? "; " + mantidas + " que você já tinha mudado ficaram como estavam" : "") + ". Confira antes de continuar.";
        botoes.remove();
        atualizar();
      });
    }
  } catch (erro) { apagarRascunho(); }
  form.addEventListener("submit", function () { if (!expirada) apagarRascunho(); });
})();
