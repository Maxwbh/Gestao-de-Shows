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
  document.addEventListener("click", function (ev) {
    var botao = ev.target.closest("[data-copiar]");
    if (!botao) return;
    var campo = document.querySelector(botao.dataset.copiar);
    campo.select();
    (navigator.clipboard ? navigator.clipboard.writeText(campo.value) : Promise.reject()).catch(function () {
      document.execCommand("copy");
    }).finally(function () { botao.textContent = "Código copiado"; });
  });
})();

// Forma de pagamento (B06, K04, HU-054): o botão mostra o total do meio e das parcelas escolhidos.
// Sem JS, as parcelas aparecem todas e o botão diz "Continuar".
(function () {
  document.querySelectorAll(".form-meios").forEach(function (form) {
    var botao = form.querySelector("#botao-pagar"), detalhe = form.querySelector("#parcela-detalhe");
    var parcelas = form.querySelector("#parcelas"), soPix = form.querySelector(".so-pix");
    if (!botao || /Tentar de novo/.test(botao.textContent)) return;
    function atualizar() {
      var meio = form.querySelector("input[name=meio]:checked");
      var cartao = meio && meio.value === "cartao";
      if (parcelas) parcelas.hidden = !cartao;
      if (soPix) soPix.hidden = cartao;
      if (cartao) {
        var p = form.querySelector("input[name=parcelas]:checked");
        if (!p) return;
        if (detalhe) detalhe.textContent = p.dataset.texto;
        botao.textContent = "Pagar R$ " + p.dataset.total + (p.value === "1" ? " no cartão" : " em " + p.value + "x");
      } else {
        botao.textContent = "Gerar Pix de R$ " + form.dataset.total;
      }
    }
    form.addEventListener("change", atualizar);
    atualizar();
  });
})();
