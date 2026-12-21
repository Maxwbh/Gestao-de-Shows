// A seleção explícita evita que desmarcar o último evento libere todos.
const acessoEquipe = document.querySelector("[data-acesso-equipe]");
if (acessoEquipe) {
  const todos = acessoEquipe.querySelector('[name="todos"]');
  const eventos = Array.from(acessoEquipe.querySelectorAll('[name="eventos"]'));
  const resumo = acessoEquipe.querySelector("[data-resumo-acesso]");

  function atualizarAcesso() {
    const perfil = acessoEquipe.querySelector('[name="perfil"]:checked');
    const portaria = perfil?.value === "portaria";
    if (portaria) todos.checked = false;
    todos.disabled = portaria;
    todos.closest("label").style.display = portaria ? "none" : "";
    const nome = perfil?.closest("label").querySelector("strong").textContent;
    const marcados = eventos.filter(evento => evento.checked);
    const nomes = marcados.map(evento => evento.closest("label").textContent.trim());
    const alcance = todos.checked ? "Todos os eventos" : nomes.join(", ");
    resumo.textContent = [nome || "Escolha um perfil", alcance || "Escolha os eventos"].join(" · ");
  }

  acessoEquipe.addEventListener("change", event => {
    if (event.target === todos && todos.checked) {
      eventos.forEach(evento => { evento.checked = false; });
    } else if (event.target.name === "eventos" && event.target.checked) {
      todos.checked = false;
    }
    atualizarAcesso();
  });
  window.addEventListener("pageshow", atualizarAcesso);
  atualizarAcesso();
}
