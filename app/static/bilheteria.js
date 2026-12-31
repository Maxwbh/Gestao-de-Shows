// Bilheteria (E4): total ao vivo, troco do dinheiro e um único envio por venda.
// Sem JavaScript o total aparece ao conferir, e a chave do formulário impede a venda em dobro no servidor.
const formVenda = document.querySelector("[data-bilheteria]");
if (formVenda) {
  const linhas = Array.from(formVenda.querySelectorAll("tr[data-preco]"));
  const caixaTotal = formVenda.querySelector("[data-total]");
  const valorTotal = formVenda.querySelector("[data-total-valor]");
  const qtdTotal = formVenda.querySelector("[data-total-qtd]");
  const troco = formVenda.querySelector("[data-troco]");
  const recebido = formVenda.querySelector("#recebido");
  const textoTroco = formVenda.querySelector("[data-troco-texto]");
  const botao = formVenda.querySelector("[data-registrar]");
  const brl = valor => valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  let total = 0;

  // Quantidade com − e + (o campo continua editável; sem JS, só o campo).
  linhas.forEach(linha => {
    const campo = linha.querySelector("input");
    const nome = linha.querySelector("label").textContent.trim();
    const caixa = document.createElement("span");
    caixa.className = "bilheteria-qtd";
    const botaoPasso = (passo, texto, rotulo) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "bilheteria-passo";
      b.textContent = texto;
      b.setAttribute("aria-label", `${rotulo} ${nome}`);
      b.addEventListener("click", () => {
        const atual = parseInt(campo.value, 10) || 0;
        campo.value = String(Math.min(99, Math.max(0, atual + passo)) || "");
        campo.dispatchEvent(new Event("input", { bubbles: true }));
      });
      return b;
    };
    campo.before(caixa);
    caixa.append(botaoPasso(-1, "−", "Menos 1"), campo, botaoPasso(1, "+", "Mais 1"));
    campo.placeholder = "0";
  });

  function calcular() {
    let quantidade = 0;
    total = 0;
    linhas.forEach(linha => {
      const n = parseInt(linha.querySelector("input").value, 10);
      if (n > 0) {
        quantidade += n;
        total += n * parseFloat(linha.dataset.preco);
      }
    });
    caixaTotal.hidden = quantidade === 0;
    valorTotal.textContent = brl(total);
    qtdTotal.textContent = `(${quantidade} ingresso${quantidade === 1 ? "" : "s"})`;
    const dinheiro = formVenda.querySelector('[name="meio"][value="dinheiro"]')?.checked;
    troco.hidden = !(dinheiro && total > 0);
    const pago = parseFloat((recebido.value || "").replace(/\./g, "").replace(",", "."));
    if (!recebido.value || Number.isNaN(pago)) textoTroco.textContent = "";
    else if (pago < total) textoTroco.textContent = `Faltam ${brl(total - pago)}.`;
    else textoTroco.textContent = `Troco: ${brl(pago - total)}.`;
  }

  formVenda.addEventListener("input", calcular);
  formVenda.addEventListener("change", calcular);
  formVenda.addEventListener("submit", event => {
    if (formVenda.dataset.enviando) {
      event.preventDefault();
      return;
    }
    formVenda.dataset.enviando = "1";
    botao.setAttribute("aria-disabled", "true");
    botao.textContent = "Registrando…";
  });
  window.addEventListener("pageshow", () => {
    delete formVenda.dataset.enviando;
    botao.removeAttribute("aria-disabled");
    botao.textContent = "Registrar venda e liberar entrada";
    calcular();
  });
  calcular();
}
