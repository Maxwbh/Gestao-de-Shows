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
