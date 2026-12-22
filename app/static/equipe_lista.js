// Usuários › lista: menu de ações por linha e a janela compacta de Liberar espetáculo.
// Sem JavaScript, o menu (details) abre do mesmo jeito e Liberar espetáculo abre como página.
(function () {
  const menus = Array.from(document.querySelectorAll("[data-menu-acoes]"));
  const fecharMenus = (exceto) => menus.forEach(m => { if (m !== exceto) m.open = false; });
  menus.forEach(menu => {
    menu.addEventListener("toggle", () => {
      if (!menu.open) return;
      fecharMenus(menu);
      menu.querySelector(".menu-acoes-itens a, .menu-acoes-itens button")?.focus();
    });
    menu.addEventListener("keydown", evento => {
      if (evento.key === "Escape" && menu.open) {
        menu.open = false;
        menu.querySelector("summary").focus();
      }
    });
  });
  document.addEventListener("click", evento => {
    if (!evento.target.closest("[data-menu-acoes]")) fecharMenus();
  });

  const dialogo = document.querySelector("[data-janela-dialogo]");
  if (!dialogo || typeof dialogo.showModal !== "function") return;
  const conteudo = dialogo.querySelector("[data-janela-conteudo]");
  let origem = null;
  document.addEventListener("click", async evento => {
    const link = evento.target.closest("a[data-janela]");
    if (link) {
      evento.preventDefault();
      origem = link.closest("[data-menu-acoes]")?.querySelector("summary") || link;
      fecharMenus();
      try {
        const resposta = await fetch(link.href, { headers: { "HX-Request": "true" }, credentials: "same-origin" });
        if (!resposta.ok) throw new Error(String(resposta.status));
        conteudo.innerHTML = await resposta.text();
      } catch (erro) {
        window.location.href = link.href;  // sem a janela, a página compacta resolve
        return;
      }
      window.Combobox?.aprimorar(conteudo);
      dialogo.showModal();
      conteudo.querySelector("input:not([type=hidden]), select, button")?.focus();
      return;
    }
    if (evento.target.closest("[data-fechar-janela]") && dialogo.open) {
      evento.preventDefault();
      dialogo.close();
    }
  });
  dialogo.addEventListener("close", () => {
    conteudo.replaceChildren();
    origem?.focus();
  });
})();
