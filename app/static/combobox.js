// Combobox do Design System (revisão de UX de 22/12/2026): aprimora <select data-combobox>.
// - select simples: campo com pesquisa (digite para filtrar, setas para navegar, Enter para escolher);
// - select multiple: etiquetas removíveis + pesquisa; a lista fica aberta para marcar várias.
// O <select> original continua no formulário (é ele que vai no envio); sem JavaScript, ele aparece normal.
// Padrão ARIA 1.2 "combobox com listbox": role=combobox no campo, aria-activedescendant na opção ativa.
(function () {
  let sequencia = 0;
  const normalizar = texto => (texto || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();

  function aprimorar(select) {
    if (select.dataset.comboboxPronto) return;
    select.dataset.comboboxPronto = "1";
    const multiplo = select.multiple;
    const id = select.id || `combobox-${++sequencia}`;
    select.id = id;
    const caixa = document.createElement("div");
    caixa.className = "combobox" + (multiplo ? " combobox-multiplo" : "");
    const campo = document.createElement("div");
    campo.className = "combobox-campo";
    const etiquetas = document.createElement("span");
    etiquetas.className = "combobox-etiquetas";
    const entrada = document.createElement("input");
    entrada.type = "text";
    entrada.id = `${id}-busca`;
    entrada.className = "combobox-entrada";
    entrada.autocomplete = "off";
    entrada.setAttribute("role", "combobox");
    entrada.setAttribute("aria-autocomplete", "list");
    entrada.setAttribute("aria-expanded", "false");
    entrada.setAttribute("aria-controls", `${id}-lista`);
    entrada.placeholder = select.dataset.placeholder || (multiplo ? "Escolha" : "Pesquisar");
    ["aria-describedby", "aria-invalid", "aria-required"].forEach(a => {
      if (select.hasAttribute(a)) entrada.setAttribute(a, select.getAttribute(a));
    });
    if (select.disabled) entrada.disabled = true;
    const seta = document.createElement("span");
    seta.className = "combobox-seta";
    seta.setAttribute("aria-hidden", "true");
    const lista = document.createElement("ul");
    lista.id = `${id}-lista`;
    lista.className = "combobox-lista";
    lista.setAttribute("role", "listbox");
    lista.hidden = true;
    if (multiplo) lista.setAttribute("aria-multiselectable", "true");
    const status = document.createElement("span");
    status.className = "oculto";
    status.setAttribute("role", "status");
    if (multiplo) campo.append(etiquetas);
    campo.append(entrada, seta);
    caixa.append(campo, lista, status);
    select.after(caixa);
    select.hidden = true;
    select.tabIndex = -1;
    select.setAttribute("aria-hidden", "true");
    // O rótulo do campo passa a apontar para a entrada.
    document.querySelectorAll(`label[for="${CSS.escape(id)}"]`).forEach(rotulo => {
      rotulo.htmlFor = entrada.id;
      if (!rotulo.id) rotulo.id = `${id}-rotulo`;
      lista.setAttribute("aria-labelledby", rotulo.id);
    });

    let ativa = -1;
    const opcoes = () => Array.from(select.options).filter(o => o.value !== "" || !multiplo);
    const itens = () => Array.from(lista.querySelectorAll('[role="option"]:not([hidden])'));
    // Opção vazia com texto de verdade ("Todas as sessões", "Aberta ao público") entra na lista e no campo;
    // a vazia de enfeite ("—", "Escolha", o próprio placeholder) não.
    const vaziaReal = o => o.value === "" && !multiplo && !/^(—|-|escolha|pesquisar)/i.test(o.textContent.trim())
      && o.textContent.trim() !== (select.dataset.placeholder || "");
    const rotuloSelecionado = () => {
      const o = select.selectedOptions[0];
      return o && (o.value !== "" || vaziaReal(o)) ? o.textContent.trim() : "";
    };

    function avisar() {
      select.dispatchEvent(new Event("change", { bubbles: true }));
    }

    function desenharEtiquetas() {
      if (!multiplo) return;
      etiquetas.replaceChildren(...Array.from(select.selectedOptions).map(o => {
        const etiqueta = document.createElement("span");
        etiqueta.className = "combobox-etiqueta";
        etiqueta.textContent = o.textContent.trim();
        const tirar = document.createElement("button");
        tirar.type = "button";
        tirar.className = "combobox-tirar";
        tirar.setAttribute("aria-label", `Remover ${o.textContent.trim()}`);
        tirar.innerHTML = "<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true' focusable='false' class='icone'><circle cx='12' cy='12' r='10' /><path d='m15 9-6 6' /><path d='m9 9 6 6' /></svg>";  // circle-x do padrão: remover
        tirar.disabled = select.disabled;
        tirar.addEventListener("click", () => {
          o.selected = false;
          desenhar();
          avisar();
          entrada.focus();
          status.textContent = `${o.textContent.trim()} removido`;
        });
        etiqueta.append(tirar);
        return etiqueta;
      }));
      entrada.placeholder = select.selectedOptions.length ? "" : (select.dataset.placeholder || "Escolha");
    }

    function desenharLista() {
      lista.replaceChildren(...opcoes().map((o, i) => {
        const item = document.createElement("li");
        item.id = `${id}-opcao-${i}`;
        item.setAttribute("role", "option");
        item.dataset.valor = o.value;
        item.setAttribute("aria-selected", String(o.selected && (multiplo || o.value !== "" || vaziaReal(o))));
        if (o.disabled) item.setAttribute("aria-disabled", "true");
        const texto = document.createElement("span");
        texto.textContent = o.textContent.trim();
        item.append(texto);
        if (o.dataset.descricao) {
          const descricao = document.createElement("small");
          descricao.textContent = o.dataset.descricao;
          item.append(descricao);
        }
        item.addEventListener("mousedown", evento => evento.preventDefault());  // não tira o foco da entrada
        item.addEventListener("click", () => escolher(o));
        return item;
      }));
      const vazio = document.createElement("li");
      vazio.className = "combobox-vazio";
      vazio.textContent = "Nenhum resultado";
      vazio.hidden = true;
      vazio.dataset.vazio = "1";
      lista.append(vazio);
    }

    function desenhar() {
      desenharEtiquetas();
      desenharLista();
      if (!multiplo && document.activeElement !== entrada) entrada.value = rotuloSelecionado();
      filtrar();
    }

    function filtrar() {
      const termos = normalizar(entrada.value).split(/\s+/).filter(Boolean);  // cada palavra, em qualquer ordem
      const mostrarTudo = !multiplo && entrada.value === rotuloSelecionado();
      let n = 0;
      lista.querySelectorAll('[role="option"]').forEach(item => {
        const valor = item.dataset.valor;
        const texto = normalizar(item.textContent);
        const opcao = Array.from(select.options).find(o => o.value === valor);
        const mostra = (valor !== "" || (opcao && vaziaReal(opcao))) && (mostrarTudo || termos.every(t => texto.includes(t)));
        item.hidden = !mostra;
        if (mostra) n += 1;
      });
      lista.querySelector("[data-vazio]").hidden = n > 0;
      ativa = -1;
      marcarAtiva();
      return n;
    }

    function marcarAtiva() {
      const visiveis = itens();
      visiveis.forEach((item, i) => item.classList.toggle("ativa", i === ativa));
      const item = visiveis[ativa];
      if (item) {
        entrada.setAttribute("aria-activedescendant", item.id);
        item.scrollIntoView({ block: "nearest" });
      } else {
        entrada.removeAttribute("aria-activedescendant");
      }
    }

    // Altura da lista (5ª revisão de UX): cabe no espaço visível entre o campo e o fim da tela ou da janela,
    // descontando os botões presos embaixo e o teclado do celular (visualViewport). Abre para cima quando
    // há mais espaço acima. Sem espaço para duas linhas, sobe o campo para o alto da janela e recalcula.
    // Assim só a lista rola, sem precisar rolar a janela também.
    const LINHA = 44, MAXIMO = 280;
    function espaco() {
      const janela = caixa.closest("dialog");
      const vv = window.visualViewport;
      const topoTela = vv ? vv.offsetTop : 0;
      let baixo = topoTela + (vv ? vv.height : window.innerHeight);
      let alto = topoTela;
      if (janela) {
        const r = janela.getBoundingClientRect();
        baixo = Math.min(baixo, r.bottom);
        alto = Math.max(alto, r.top);
        const acoes = janela.querySelector(".acoes");
        if (acoes && !caixa.contains(acoes)) {
          const a = acoes.getBoundingClientRect();
          if (a.top > campo.getBoundingClientRect().bottom) baixo = Math.min(baixo, a.top);
        }
      }
      const c = campo.getBoundingClientRect();
      return { abaixo: baixo - c.bottom - 12, acima: c.top - alto - 12 };
    }
    function posicionar(subiu) {
      if (lista.hidden) return;
      let { abaixo, acima } = espaco();
      if (!subiu && abaixo < 2 * LINHA && acima < 2 * LINHA && caixa.closest("dialog")) {
        campo.scrollIntoView({ block: "start" });
        return posicionar(true);
      }
      const paraCima = abaixo < 2 * LINHA && acima > abaixo;
      caixa.classList.toggle("lista-acima", paraCima);
      lista.style.maxHeight = Math.max(LINHA, Math.min(MAXIMO, paraCima ? acima : abaixo)) + "px";
    }
    window.visualViewport?.addEventListener("resize", () => posicionar());

    function abrir() {
      if (entrada.disabled) return;
      lista.hidden = false;
      entrada.setAttribute("aria-expanded", "true");
      caixa.classList.add("aberto");
      posicionar();
    }

    function fechar() {
      lista.hidden = true;
      caixa.classList.remove("lista-acima");
      entrada.setAttribute("aria-expanded", "false");
      caixa.classList.remove("aberto");
      ativa = -1;
      marcarAtiva();
    }

    function escolher(opcao) {
      if (opcao.disabled) return;
      if (multiplo) {
        opcao.selected = !opcao.selected;
        entrada.value = "";
        desenhar();
        abrir();
        status.textContent = `${opcao.textContent.trim()} ${opcao.selected ? "adicionado" : "removido"}`;
      } else {
        select.value = opcao.value;
        entrada.value = rotuloSelecionado();
        desenhar();
        fechar();
      }
      avisar();
    }

    // O change nativo da entrada de pesquisa não é do formulário (ex.: filtros que enviam ao mudar).
    entrada.addEventListener("change", evento => evento.stopPropagation());
    entrada.addEventListener("focus", () => {
      if (!multiplo) entrada.select();
    });
    entrada.addEventListener("click", () => {
      if (lista.hidden) {
        filtrar();
        abrir();
      }
    });
    seta.addEventListener("mousedown", evento => {
      evento.preventDefault();
      if (lista.hidden) {
        filtrar();
        abrir();
        entrada.focus();
      } else {
        fechar();
      }
    });
    entrada.addEventListener("input", () => {
      const n = filtrar();
      abrir();
      status.textContent = `${n} resultado${n === 1 ? "" : "s"}`;
    });
    entrada.addEventListener("keydown", evento => {
      const visiveis = itens();
      if (evento.key === "ArrowDown" || evento.key === "ArrowUp") {
        evento.preventDefault();
        if (lista.hidden) {
          filtrar();
          abrir();
        }
        const total = itens().length;
        if (!total) return;
        ativa = evento.key === "ArrowDown" ? (ativa + 1) % total : (ativa <= 0 ? total - 1 : ativa - 1);
        marcarAtiva();
      } else if (evento.key === "Enter") {
        if (!lista.hidden && visiveis[ativa]) {
          evento.preventDefault();
          const opcao = opcoes().find(o => o.value === visiveis[ativa].dataset.valor);
          if (opcao) escolher(opcao);
        } else if (!lista.hidden) {
          evento.preventDefault();  // Enter com a lista aberta não envia o formulário
          if (visiveis.length === 1) {
            const opcao = opcoes().find(o => o.value === visiveis[0].dataset.valor);
            if (opcao) escolher(opcao);
          }
        }
      } else if (evento.key === "Escape") {
        if (!lista.hidden) {
          evento.preventDefault();
          evento.stopPropagation();  // não fecha a janela em volta
          if (!multiplo) entrada.value = rotuloSelecionado();
          fechar();
        }
      } else if (evento.key === "Backspace" && multiplo && !entrada.value && select.selectedOptions.length) {
        const ultima = select.selectedOptions[select.selectedOptions.length - 1];
        ultima.selected = false;
        desenhar();
        avisar();
        status.textContent = `${ultima.textContent.trim()} removido`;
      } else if (evento.key === "Tab") {
        fechar();
      }
    });
    entrada.addEventListener("blur", () => {
      if (!multiplo) {
        // Apagar o texto de um campo opcional volta para "nenhum"; texto solto volta para o escolhido.
        if (!entrada.value.trim() && Array.from(select.options).some(o => o.value === "") && !vaziaReal(select.options[0])) {
          if (select.value !== "") {
            select.value = "";
            avisar();
          }
        }
        entrada.value = rotuloSelecionado();
      } else {
        entrada.value = "";
      }
      fechar();
    });
    campo.addEventListener("click", evento => {
      if (evento.target === campo || evento.target === etiquetas) entrada.focus();
    });
    // Quem muda as opções do select por código avisa com este evento.
    select.addEventListener("combobox:atualizar", desenhar);
    select.form?.addEventListener("reset", () => setTimeout(desenhar));
    desenhar();
  }

  function aprimorarTudo(raiz) {
    (raiz || document).querySelectorAll("select[data-combobox]").forEach(aprimorar);
  }

  document.addEventListener("htmx:afterSwap", evento => aprimorarTudo(evento.target));
  // Switch (role=switch): o texto ao lado acompanha o estado (Ativo/Inativo).
  document.addEventListener("change", evento => {
    const chave = evento.target.closest?.("input[role=switch][data-switch]");
    const texto = chave?.closest("label")?.querySelector("[data-switch-texto]");
    if (texto) texto.textContent = chave.checked ? texto.dataset.ligado : texto.dataset.desligado;
  });
  window.Combobox = { aprimorar: aprimorarTudo, atualizar: select => select.dispatchEvent(new Event("combobox:atualizar")) };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => aprimorarTudo());
  else aprimorarTudo();
})();
