// Mostrar senha / Ocultar senha (APP-22, APP-30). Sem JS, o botão fica escondido e o campo continua normal.
document.querySelectorAll("[data-mostrar-senha]").forEach((botao) => {
  const campo = document.getElementById(botao.dataset.mostrarSenha);
  if (!campo) return;
  botao.hidden = false;
  botao.addEventListener("click", () => {
    const mostrar = campo.type === "password";
    campo.type = mostrar ? "text" : "password";
    botao.setAttribute("aria-pressed", String(mostrar));
    botao.setAttribute("aria-label", mostrar ? "Ocultar senha" : "Mostrar senha");
    botao.querySelector('[data-icone="mostrar"]').hidden = mostrar;
    botao.querySelector('[data-icone="ocultar"]').hidden = !mostrar;
  });
});
