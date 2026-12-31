// Usuários (regra de perfis múltiplos, 22/12/2026): perfis cumulativos, permissões por espetáculo,
// resumo do acesso, máscara do telefone, situação e validação antes do envio.
// Sem JavaScript o formulário continua funcionando: Adicionar e Remover recarregam a tela, e o servidor decide.
const acessoEquipe = document.querySelector("[data-acesso-equipe]");
if (acessoEquipe) {
  const form = acessoEquipe.closest("form");
  const perfis = acessoEquipe.querySelector("#perfis");
  const secao = acessoEquipe.querySelector("[data-permissoes]");
  const corpo = secao.querySelector("[data-linhas]");
  const semLinhas = secao.querySelector("[data-sem-linhas]");
  const modelo = secao.querySelector("[data-modelo-linha]");
  const novoEvento = secao.querySelector("[data-novo-evento]");
  const erroAcessos = secao.querySelector("[data-erro-acessos]");
  const resumo = acessoEquipe.querySelector("[data-resumo-acesso]");
  const campoNome = form.querySelector("#nome");
  const OPERACIONAIS = { portaria: "Portaria", bilheteria: "Bilheteria" };

  const escolhidos = () => Array.from(perfis.selectedOptions);
  const operacionais = () => escolhidos().map(o => o.value).filter(v => v in OPERACIONAIS);
  const linhas = () => Array.from(corpo.querySelectorAll("tr[data-linha]"));
  const nomeDaLinha = linha => linha.querySelector("th").textContent.trim();

  function mostrarErro(texto) {
    erroAcessos.textContent = texto;
    erroAcessos.hidden = !texto;
  }

  function nomes(lista) {
    return lista.length > 3 ? `${lista.length} espetáculos` : lista.join(", ");
  }

  function atualizar() {
    const ops = operacionais();
    // A seção aparece quando a pessoa tem Portaria ou Bilheteria; só as colunas dos perfis escolhidos ficam.
    secao.hidden = !ops.length;
    Object.keys(OPERACIONAIS).forEach(perfil => {
      const ligado = ops.includes(perfil);
      secao.querySelectorAll(`[data-coluna="${perfil}"]`).forEach(celula => {
        celula.hidden = !ligado;
        celula.querySelectorAll("input").forEach(caixa => { caixa.disabled = !ligado; });
      });
    });
    semLinhas.hidden = linhas().length > 0;
    const partes = [];
    const nome = campoNome ? campoNome.value.trim() : acessoEquipe.dataset.nome;
    if (nome) partes.push(nome);
    const sistema = escolhidos().filter(o => o.dataset.sistema === "1").map(o => o.textContent.trim());
    if (sistema.length) partes.push(`${sistema.join(", ")} (todos os espetáculos)`);
    ops.forEach(perfil => {
      const marcados = linhas().filter(l => l.querySelector(`[name="${perfil}"]`)?.checked).map(nomeDaLinha);
      partes.push(marcados.length ? `${OPERACIONAIS[perfil]} em ${nomes(marcados)}` : `${OPERACIONAIS[perfil]}: selecione os espetáculos`);
    });
    if (!escolhidos().length) partes.push("Escolha pelo menos um perfil");
    resumo.textContent = partes.join(" · ");
    // MS-UX09: o alcance total fica explícito, porque muda o que a pessoa pode ver e fazer.
    const alcance = acessoEquipe.querySelector("[data-alcance-total]");
    if (alcance) alcance.hidden = !sistema.length;
    if (ops.every(perfil => linhas().some(l => l.querySelector(`[name="${perfil}"]`)?.checked))) mostrarErro("");
  }

  function devolverOpcao(valor, nome) {
    const opcao = new Option(nome, valor);
    const depois = Array.from(novoEvento.options).find(o => o.value && o.textContent.localeCompare(nome, "pt-BR") > 0);
    novoEvento.insertBefore(opcao, depois || null);
    window.Combobox?.atualizar(novoEvento);
  }

  secao.addEventListener("click", evento => {
    const adicionar = evento.target.closest("[data-adicionar-espetaculo]");
    const remover = evento.target.closest("[data-remover]");
    if (adicionar) {
      evento.preventDefault();
      const opcao = novoEvento.selectedOptions[0];
      if (!opcao || !opcao.value) {
        mostrarErro("Escolha o espetáculo para adicionar");
        form.querySelector(`#${novoEvento.id}-busca`)?.focus();
        return;
      }
      const linha = modelo.content.firstElementChild.cloneNode(true);
      linha.dataset.linha = opcao.value;
      linha.querySelector('[name="linha"]').value = opcao.value;
      linha.querySelector("[data-nome]").textContent = opcao.textContent.trim();
      linha.querySelector(".oculto").textContent = `Remover ${opcao.textContent.trim()}`;
      Object.entries(OPERACIONAIS).forEach(([perfil, rotulo]) => {
        const caixa = linha.querySelector(`[name="${perfil}"]`);
        caixa.value = opcao.value;
        caixa.setAttribute("aria-label", `${rotulo} em ${opcao.textContent.trim()}`);
        caixa.checked = operacionais().length === 1 && operacionais()[0] === perfil;
      });
      corpo.insertBefore(linha, semLinhas);
      opcao.remove();
      novoEvento.value = "";
      window.Combobox?.atualizar(novoEvento);
      atualizar();
      linha.querySelector("input[type=checkbox]:not(:disabled)")?.focus();
    } else if (remover) {
      evento.preventDefault();
      const linha = remover.closest("tr");
      devolverOpcao(linha.dataset.linha, nomeDaLinha(linha));
      const vizinha = linha.nextElementSibling?.matches("[data-linha]") ? linha.nextElementSibling : linha.previousElementSibling;
      linha.remove();
      atualizar();
      (vizinha?.querySelector("[data-remover]") || form.querySelector(`#${novoEvento.id}-busca`))?.focus();
    }
  });

  acessoEquipe.addEventListener("change", atualizar);
  campoNome?.addEventListener("input", atualizar);

  // Telefone: (31) 99999-9999 enquanto digita.
  const telefone = form.querySelector("[data-mascara-telefone]");
  telefone?.addEventListener("input", () => {
    const d = telefone.value.replace(/\D/g, "").slice(0, 11);
    if (!d) { telefone.value = ""; return; }
    const meio = d.length > 10 ? 7 : 6;
    telefone.value = d.length <= 2 ? `(${d}` : d.length <= meio ? `(${d.slice(0, 2)}) ${d.slice(2)}` : `(${d.slice(0, 2)}) ${d.slice(2, meio)}-${d.slice(meio)}`;
  });

  // Portaria e Bilheteria sem espetáculo marcado: o envio para aqui (o servidor também recusa).
  form.addEventListener("submit", evento => {
    const acao = evento.submitter?.value;
    if (acao && !["salvar", "1"].includes(acao)) return;
    const faltam = operacionais().filter(perfil => !linhas().some(l => l.querySelector(`[name="${perfil}"]`)?.checked));
    if (faltam.length) {
      evento.preventDefault();
      mostrarErro(`Marque pelo menos um espetáculo na coluna ${faltam.map(p => OPERACIONAIS[p]).join(" e ")}`);
      secao.focus();
      return;
    }
    if (form.dataset.enviando) {
      evento.preventDefault();
      return;
    }
    form.dataset.enviando = "1";
    if (evento.submitter) evento.submitter.setAttribute("aria-disabled", "true");
  });

  window.addEventListener("pageshow", () => {
    delete form.dataset.enviando;
    atualizar();
  });
  atualizar();
}
