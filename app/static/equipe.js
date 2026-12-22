// Usuários (A1/A2): campo Espetáculos só para Portaria e Bilheteria, resumo do acesso, pesquisa de
// espetáculos que preserva as escolhas, validação antes do envio e aviso de mudanças não salvas.
// Sem JavaScript o formulário continua funcionando: o campo aparece sempre e o servidor decide.
const acessoEquipe = document.querySelector("[data-acesso-equipe]");
if (acessoEquipe) {
  const form = acessoEquipe.closest("form");
  const campo = acessoEquipe.querySelector("[data-campo-espetaculos]");
  const eventos = Array.from(acessoEquipe.querySelectorAll('[name="eventos"]'));
  const resumo = acessoEquipe.querySelector("[data-resumo-acesso]");
  const erroEventos = acessoEquipe.querySelector("[data-erro-eventos]");
  const avisoAbrangencia = acessoEquipe.querySelector("[data-aviso-abrangencia]");
  const vinculosSalvos = Number(acessoEquipe.dataset.vinculosSalvos || 0);
  const campoNome = form.querySelector("#nome");
  const filtro = acessoEquipe.querySelector("[data-filtro-eventos]");
  const busca = acessoEquipe.querySelector("#busca-eventos");
  const contagem = acessoEquipe.querySelector("[data-contagem-eventos]");
  const verSelecionados = acessoEquipe.querySelector("[data-ver-selecionados]");
  const SEM_ESPETACULO = "Selecione pelo menos um espetáculo.";
  const inicial = new FormData(form);
  const perfilInicial = inicial.get("perfil");

  const normalizar = texto => texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
  const nomeEvento = caixa => caixa.closest("label").textContent.trim();
  const perfilEscolhido = () => acessoEquipe.querySelector('[name="perfil"]:checked');
  const ehSistema = perfil => perfil?.dataset.sistema === "1";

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
      const mostra = soMarcados ? caixa.checked : (!termo || normalizar(nomeEvento(caixa)).includes(termo));
      caixa.closest("label").hidden = !mostra;  // escondido continua marcado e vai no envio
      if (mostra) visiveis += 1;
    });
    const marcados = eventos.filter(caixa => caixa.checked);
    const fora = marcados.filter(caixa => caixa.closest("label").hidden).length;
    contagem.textContent = `${marcados.length} selecionado${marcados.length === 1 ? "" : "s"}`
      + (fora ? ` (${fora} fora da pesquisa)` : "") + ` · mostrando ${visiveis} de ${eventos.length}`;
  }

  function atualizarAcesso() {
    const perfil = perfilEscolhido();
    const sistema = ehSistema(perfil);
    // Perfil de sistema: o campo some (o servidor descarta os vínculos); operacional: aparece e é obrigatório.
    campo.hidden = !perfil || sistema;
    acessoEquipe.querySelector("[data-obrigatorio]").textContent = "*";
    const saiDeOperacional = sistema && perfilInicial && !ehSistema(acessoEquipe.querySelector(`[name="perfil"][value="${perfilInicial}"]`));
    if (avisoAbrangencia) avisoAbrangencia.hidden = !(saiDeOperacional && vinculosSalvos);
    const marcados = eventos.filter(caixa => caixa.checked);
    let alcance = "Selecione os espetáculos";
    if (sistema) alcance = "Sistema (todos os espetáculos)";
    else if (marcados.length > 3) alcance = `${marcados.length} espetáculos`;
    else if (marcados.length) alcance = marcados.map(nomeEvento).join(", ");
    const nome = campoNome ? campoNome.value.trim() : acessoEquipe.dataset.nome;
    const rotulo = perfil ? perfil.closest("label").querySelector("strong").textContent : "Escolha um perfil";
    resumo.textContent = [nome, rotulo, perfil ? alcance : ""].filter(Boolean).join(" · ");
    if (sistema || marcados.length) mostrarErro("");
    filtrar();
  }

  acessoEquipe.addEventListener("change", atualizarAcesso);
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

  // Portaria e Bilheteria sem espetáculo: o envio para aqui (o servidor também recusa).
  form.addEventListener("submit", event => {
    const acao = event.submitter?.value;
    if (acao && !["salvar", "1"].includes(acao)) return;
    const perfil = perfilEscolhido();
    if (perfil && !ehSistema(perfil) && !eventos.some(caixa => caixa.checked)) {
      event.preventDefault();
      mostrarErro(SEM_ESPETACULO);
      (eventos.find(caixa => !caixa.closest("label").hidden) || campo).focus();
      return;
    }
    if (form.dataset.enviando) {
      event.preventDefault();
      return;
    }
    form.dataset.enviando = "1";
    if (event.submitter) event.submitter.setAttribute("aria-disabled", "true");
  });

  // Mudanças não salvas antes de reativar: o primeiro clique avisa, o segundo confirma.
  const situacao = document.querySelector("[data-situacao-acesso]");
  const avisoPendente = situacao?.querySelector("[data-aviso-pendente]");
  if (avisoPendente) {
    const alterado = () => {
      const agora = new FormData(form);
      return ["perfil", "eventos"].some(chave => inicial.getAll(chave).join(",") !== agora.getAll(chave).join(","));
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
