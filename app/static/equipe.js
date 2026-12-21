// Equipe (A1/A2): resumo do acesso, filtro de eventos, validação antes do envio e aviso de mudanças não salvas.
// Sem JavaScript o formulário continua funcionando: o servidor valida e devolve o mesmo resumo.
const acessoEquipe = document.querySelector("[data-acesso-equipe]");
if (acessoEquipe) {
  const form = acessoEquipe.closest("form");
  const todos = acessoEquipe.querySelector('[name="todos"]');
  const eventos = Array.from(acessoEquipe.querySelectorAll('[name="eventos"]'));
  const resumo = acessoEquipe.querySelector("[data-resumo-acesso]");
  const erroEventos = acessoEquipe.querySelector("[data-erro-eventos]");
  const campoNome = form.querySelector("#nome");
  const filtro = acessoEquipe.querySelector("[data-filtro-eventos]");
  const busca = acessoEquipe.querySelector("#busca-eventos");
  const contagem = acessoEquipe.querySelector("[data-contagem-eventos]");
  const verSelecionados = acessoEquipe.querySelector("[data-ver-selecionados]");
  const SEM_EVENTO = "Escolha pelo menos um evento ou marque Todos os eventos.";
  const SEM_EVENTO_PORTARIA = "Escolha pelo menos um evento. A Portaria só valida ingressos dos eventos marcados.";
  const inicial = new FormData(form);

  const normalizar = texto => texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
  const nomeEvento = caixa => caixa.closest("label").textContent.trim();
  const perfilEscolhido = () => acessoEquipe.querySelector('[name="perfil"]:checked');

  function mostrarErro(texto) {
    erroEventos.textContent = texto;
    erroEventos.hidden = !texto;
  }

  function filtrar() {
    if (!filtro) return;
    const termo = normalizar(busca.value);
    const soMarcados = verSelecionados.getAttribute("aria-pressed") === "true";
    let visiveis = 0;
    eventos.forEach(caixa => {
      // "Ver selecionados" mostra todos os marcados, com ou sem busca.
      const mostra = soMarcados ? caixa.checked : (!termo || normalizar(nomeEvento(caixa)).includes(termo));
      caixa.closest("label").hidden = !mostra;  // escondido continua marcado e vai no envio
      if (mostra) visiveis += 1;
    });
    const marcados = eventos.filter(caixa => caixa.checked);
    const fora = marcados.filter(caixa => caixa.closest("label").hidden).length;
    contagem.textContent = `${marcados.length} selecionado${marcados.length === 1 ? "" : "s"}`
      + (fora ? ` (${fora} fora da busca)` : "") + ` · mostrando ${visiveis} de ${eventos.length}`;
  }

  function atualizarAcesso() {
    const perfil = perfilEscolhido();
    const portaria = perfil?.value === "portaria";
    if (portaria) todos.checked = false;
    todos.disabled = portaria;
    todos.closest("label").hidden = portaria;
    const marcados = eventos.filter(caixa => caixa.checked);
    let alcance = "Escolha os eventos";
    if (todos.checked) alcance = "Todos os eventos";
    else if (marcados.length > 3) alcance = `${marcados.length} eventos`;
    else if (marcados.length) alcance = marcados.map(nomeEvento).join(", ");
    const nome = campoNome ? campoNome.value.trim() : acessoEquipe.dataset.nome;
    const rotulo = perfil ? perfil.closest("label").querySelector("strong").textContent : "Escolha um perfil";
    resumo.textContent = [nome, rotulo, alcance].filter(Boolean).join(" · ");
    if (todos.checked || marcados.length) mostrarErro("");
    filtrar();
  }

  acessoEquipe.addEventListener("change", event => {
    if (event.target === todos && todos.checked) {
      eventos.forEach(caixa => { caixa.checked = false; });
    } else if (event.target.name === "eventos" && event.target.checked) {
      todos.checked = false;
    }
    atualizarAcesso();
  });
  campoNome?.addEventListener("input", atualizarAcesso);

  if (filtro) {
    filtro.hidden = false;
    busca.addEventListener("input", filtrar);
    acessoEquipe.querySelector("[data-limpar-busca]").addEventListener("click", () => {
      busca.value = "";
      filtrar();
      busca.focus();
    });
    verSelecionados.addEventListener("click", () => {
      const ligado = verSelecionados.getAttribute("aria-pressed") !== "true";
      verSelecionados.setAttribute("aria-pressed", String(ligado));
      verSelecionados.textContent = ligado ? "Ver todos" : "Ver selecionados";
      filtrar();
    });
    acessoEquipe.querySelector("[data-desmarcar]").addEventListener("click", () => {
      eventos.forEach(caixa => { caixa.checked = false; });
      atualizarAcesso();
    });
  }

  // Sem nenhum evento o envio para aqui: vazio nunca vira "todos" (o servidor também recusa).
  form.addEventListener("submit", event => {
    const acao = event.submitter?.value;
    if (acao && acao !== "salvar") return;
    if (!todos.checked && !eventos.some(caixa => caixa.checked)) {
      event.preventDefault();
      mostrarErro(perfilEscolhido()?.value === "portaria" ? SEM_EVENTO_PORTARIA : SEM_EVENTO);
      (eventos.find(caixa => !caixa.closest("label").hidden) || todos).focus();
      return;
    }
    if (form.dataset.enviando) {
      event.preventDefault();
      return;
    }
    form.dataset.enviando = "1";
    if (event.submitter) event.submitter.setAttribute("aria-disabled", "true");
  });

  // Mudanças não salvas antes de reativar (A1): o primeiro clique avisa, o segundo confirma.
  const situacao = document.querySelector("[data-situacao-acesso]");
  const avisoPendente = situacao?.querySelector("[data-aviso-pendente]");
  if (avisoPendente) {
    const alterado = () => {
      const agora = new FormData(form);
      const chaves = ["perfil", "todos", "eventos"];
      return chaves.some(chave => inicial.getAll(chave).join(",") !== agora.getAll(chave).join(","));
    };
    situacao.addEventListener("submit", event => {
      if (alterado() && avisoPendente.hidden) {
        event.preventDefault();
        avisoPendente.hidden = false;
      }
    });
  }

  window.addEventListener("pageshow", () => {
    delete form.dataset.enviando;
    atualizarAcesso();
  });
  atualizarAcesso();
}
