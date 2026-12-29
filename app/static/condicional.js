// Exibição condicional (padrão M&S, MS-UX11/14): um bloco só aparece quando vale.
//   data-mostrar-se="campo=valor1,valor2"  mostra o bloco quando o campo (radio, checkbox ou select
//                                           do mesmo formulário) tem um desses valores;
//   data-mostrar-se="!campo=valor"         mostra quando NÃO tem;
//   data-mostrar-se="a=on|b=on"            mostra quando uma das regras vale;
//   data-rotulo-por="campo" + data-rotulo-<valor>="texto"  troca o texto do rótulo conforme o campo.
// Sem JavaScript, tudo fica visível. Um bloco com erro (aria-invalid) nunca é escondido.
(function () {
  function valores(form, nome) {
    const campos = form.querySelectorAll(`[name="${CSS.escape(nome)}"]`);
    const v = [];
    campos.forEach((c) => {
      if (c.type === 'radio' || c.type === 'checkbox') { if (c.checked) v.push(c.value); } else v.push(c.value);
    });
    return v;
  }
  function vale(form, regra) {
    // "a=1|b=2": basta uma das regras valer (5ª revisão de UX).
    if (regra.includes('|')) return regra.split('|').some((r) => vale(form, r));
    const negar = regra.startsWith('!');
    const [nome, lista] = (negar ? regra.slice(1) : regra).split('=');
    const aceitos = (lista || '').split(',');
    const ok = valores(form, nome).some((v) => aceitos.includes(v));
    return negar ? !ok : ok;
  }
  function aplicar(form) {
    form.querySelectorAll('[data-mostrar-se]').forEach((el) => {
      const mostrar = vale(form, el.dataset.mostrarSe) || !!el.querySelector('[aria-invalid="true"]');
      el.hidden = !mostrar;
    });
    form.querySelectorAll('[data-rotulo-por]').forEach((el) => {
      const [v] = valores(form, el.dataset.rotuloPor);
      const texto = v && el.getAttribute(`data-rotulo-${v}`);
      if (texto) el.textContent = texto;
    });
  }
  function iniciar(raiz) {
    raiz.querySelectorAll('form').forEach((form) => {
      if (!form.querySelector('[data-mostrar-se], [data-rotulo-por]') || form.dataset.condicional) return;
      form.dataset.condicional = '1';
      form.addEventListener('change', () => aplicar(form));
      aplicar(form);
    });
  }
  document.addEventListener('DOMContentLoaded', () => iniciar(document));
  document.addEventListener('htmx:afterSettle', (e) => iniciar(e.target.closest('form')?.parentNode || e.target));
})();
