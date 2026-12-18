// Etapa 4 (Revisar e publicar): mostra as datas só com "Agendar abertura" e a data da publicação só
// com "Agendar", e o botão diz o que o clique faz (revisão de UX, P0). Sem JS, tudo aparece.
(function () {
  var campo = document.querySelector('input[name="ingressos_escolha"]');
  var form = campo && campo.form;
  if (!form) return;
  function marcado(nome) {
    var r = form.querySelector('input[name="' + nome + '"]:checked');
    return r ? r.value : "";
  }
  function atualizar() {
    form.querySelectorAll("[data-mostrar-se]").forEach(function (el) {
      var par = el.getAttribute("data-mostrar-se").split("=");
      // Um campo com erro continua visível para o erro não sumir da tela.
      el.hidden = marcado(par[0]) !== par[1] && !el.querySelector('[aria-invalid="true"]');
    });
    // O selo "Ao publicar" segue a escolha feita na tela, antes de salvar.
    form.querySelectorAll("[data-selo]").forEach(function (selo) {
      var nome = selo.getAttribute("data-selo"), escolha = marcado(nome);
      var inicio = form.elements[nome.replace("_escolha", "_inicio")];
      var m = inicio && /^(\d\d)\/(\d\d)\/(\d{4}) (\d\d):(\d\d)$/.exec(inicio.value);
      var jaComecou = m && new Date(+m[3], m[2] - 1, +m[1], +m[4], +m[5]) <= new Date();
      var podeAbrir = !selo.hasAttribute("data-sem-abrir");
      var texto = escolha === "abrir" ? (podeAbrir ? "Aberta" : "Fechada")
        : escolha === "por_data" ? (!m ? "Fechada" : jaComecou ? (podeAbrir ? "Aberta" : "Fechada") : "Agendada")
        : escolha ? "Fechada" : selo.textContent;
      selo.textContent = texto;
      selo.className = "selo selo-" + texto.toLowerCase();
    });
    var botao = document.getElementById("botao-publicar");
    if (!botao) return;
    // Abre ao publicar: "Abrir ao publicar" ou "Agendar abertura" já começada (o selo diz "Aberta").
    function abre(nome) {
      var selo = form.querySelector('[data-selo="' + nome + '"]');
      return selo ? selo.textContent === "Aberta" : marcado(nome) === "abrir";
    }
    function agenda(nome) {
      var selo = form.querySelector('[data-selo="' + nome + '"]');
      return selo ? selo.textContent === "Agendada" : false;
    }
    var kits = abre("kits_escolha"), ingressos = abre("ingressos_escolha");
    var kitsAg = agenda("kits_escolha"), ingressosAg = agenda("ingressos_escolha");
    botao.textContent = marcado("publicacao") === "agendar" ? "Agendar publicação"
      : kits && ingressos ? "Publicar e abrir as vendas"
      : ingressos ? "Publicar e abrir venda de ingressos"
      : kits ? "Publicar e abrir venda de kits"
      : kitsAg && ingressosAg ? "Publicar e agendar as vendas"
      : ingressosAg ? "Publicar e agendar venda de ingressos"
      : kitsAg ? "Publicar e agendar venda de kits" : "Publicar evento";
  }
  form.addEventListener("change", atualizar);
  form.addEventListener("input", atualizar);
  atualizar();
})();
