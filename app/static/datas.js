// Máscara dos campos de data e hora: dd/mm/aaaa hh:mm, sempre em 24 h, seja qual for o idioma
// do navegador. Só arruma o que foi digitado (números, barras, espaço e dois-pontos); a
// validação fica no servidor. Sem JS, o campo aceita o texto como digitado.
(function () {
  var MOLDES = { "data-hora": "dd/mm/aaaa hh:mm", "data": "dd/mm/aaaa", "hora": "hh:mm" };

  function aplicar(valor, molde) {
    var digitos = valor.replace(/\D/g, ""), saida = "", i = 0;
    for (var p = 0; p < molde.length && i < digitos.length; p++) {
      saida += /[dmah]/.test(molde[p]) ? digitos[i++] : molde[p];
    }
    return saida;
  }

  document.addEventListener("input", function (ev) {
    var campo = ev.target, molde = campo.getAttribute && MOLDES[campo.getAttribute("data-mascara")];
    if (!molde || ev.inputType === "deleteContentBackward") return;
    var novo = aplicar(campo.value, molde);
    if (novo !== campo.value) campo.value = novo;
  }, true);
})();
