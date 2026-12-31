// Contagem regressiva da reserva/Pix e botão "Copiar código Pix" (B05, B06). Sem JS, a tela mostra o horário.
(function () {
  function atualizar() {
    document.querySelectorAll(".cronometro[data-fim]").forEach(function (el) {
      var resta = Math.max(0, Math.floor((new Date(el.dataset.fim) - new Date()) / 1000));
      var alvo = el.querySelector(".restante");
      if (!alvo) return;
      var m = String(Math.floor(resta / 60)).padStart(2, "0"), s = String(resta % 60).padStart(2, "0");
      alvo.textContent = resta ? " · faltam " + m + ":" + s : " · prazo encerrado, atualize a página";
    });
  }
  setInterval(atualizar, 1000);
  atualizar();
  // Só confirma a cópia que deu certo (3.1ª revisão de UX): navigator.clipboard ou, sem ele, execCommand.
  // Na falha, o código fica selecionado e o aviso ensina a copiar à mão.
  function copiarAntigo(campo) {
    try { campo.focus(); campo.select(); return document.execCommand("copy"); } catch (e) { return false; }
  }
  function anunciar(botao, ok) {
    var rotulo = botao.querySelector("[data-rotulo]") || botao;
    if (!botao.dataset.rotuloOriginal) botao.dataset.rotuloOriginal = rotulo.textContent;
    var ancora = botao.closest(".linha-botoes") || botao;
    var aviso = ancora.parentNode.querySelector("[data-copiar-aviso]");
    if (!aviso) {
      aviso = document.createElement("p");
      aviso.setAttribute("role", "status");
      aviso.setAttribute("data-copiar-aviso", "");
      aviso.className = "apoio copiar-aviso";
      ancora.insertAdjacentElement("afterend", aviso);
    }
    botao.classList.toggle("copiado-ok", ok);
    aviso.classList.toggle("copiar-falhou", !ok);
    var pix = /pix|código/i.test(botao.dataset.rotuloOriginal);
    rotulo.textContent = ok ? (pix ? "Código copiado" : "Link copiado") : botao.dataset.rotuloOriginal;
    // O leitor de tela ouve o resultado nos dois casos; o "copiado" já aparece no botão, então o aviso some da vista.
    aviso.classList.toggle("oculto", ok);
    aviso.textContent = ok ? rotulo.textContent + "." : "Não foi possível copiar. Toque e segure " + (pix ? "o código" : "o link") + " para copiar.";
  }
  document.addEventListener("click", function (ev) {
    var botao = ev.target.closest("[data-copiar]");
    if (!botao) return;
    var campo = document.querySelector(botao.dataset.copiar);
    if (!campo) return;
    var tentativa = navigator.clipboard && window.isSecureContext
      ? navigator.clipboard.writeText(campo.value).then(function () { return true; }, function () { return copiarAntigo(campo); })
      : Promise.resolve(copiarAntigo(campo));
    tentativa.then(function (ok) {
      if (!ok) { campo.focus(); campo.select(); }
      anunciar(botao, !!ok);
    });
  });
})();

// Forma de pagamento (B06, K04, HU-054): o botão mostra o total do meio e das parcelas escolhidos.
// Sem JS, as parcelas aparecem todas e o botão diz "Continuar".
(function () {
  document.querySelectorAll(".form-meios").forEach(function (form) {
    var botao = form.querySelector("#botao-pagar"), detalhe = form.querySelector("#parcela-detalhe");
    var parcelas = form.querySelector("#parcelas"), soPix = form.querySelector(".so-pix");
    var parcelasPa = form.querySelector("#parcelas-pa"), detalhePa = form.querySelector("#parcela-pa-detalhe");
    if (!botao || /Tentar de novo/.test(botao.textContent)) return;
    function atualizar() {
      var meio = form.querySelector("input[name=meio]:checked");
      var cartao = meio && meio.value === "cartao";
      var auto = meio && meio.value === "pix_auto";
      if (parcelas) parcelas.hidden = !cartao;
      if (parcelasPa) parcelasPa.hidden = !auto;
      if (soPix) soPix.hidden = cartao || auto;
      if (auto) {
        // Parcelas em lista suspensa: a opção é curta; o texto completo vai na linha de detalhe.
        var pa = form.querySelector("select[name=parcelas_pa] option:checked");
        if (!pa) return;
        if (detalhePa) detalhePa.textContent = pa.dataset.texto;
        botao.textContent = "Gerar Pix da 1ª parcela de R$ " + pa.dataset.primeira;
      } else if (cartao) {
        var p = form.querySelector("select[name=parcelas] option:checked");
        if (!p) return;
        if (detalhe) { detalhe.textContent = p.dataset.texto; detalhe.hidden = !p.dataset.texto; }
        botao.textContent = "Pagar R$ " + p.dataset.total + (p.value === "1" ? " no cartão" : " em " + p.value + "x");
      } else {
        botao.textContent = "Gerar Pix de R$ " + form.dataset.total;
      }
    }
    form.addEventListener("change", atualizar);
    atualizar();
  });
})();
