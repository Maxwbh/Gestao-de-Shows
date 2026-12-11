// Busca ao sair do campo, sem precisar do botão (HU-003, HU-020). Sem JavaScript,
// os botões "Buscar endereço" e "Buscar CNPJ" fazem o mesmo.
document.addEventListener('DOMContentLoaded', () => {
  const ligar = (campo, botao, vazio, tamanho) => {
    const c = document.getElementById(campo), b = document.getElementById(botao), v = document.getElementById(vazio);
    if (!c || !b || !v) return;
    c.addEventListener('change', () => {
      if (c.value.replace(/\D/g, '').length === tamanho && !v.value.trim()) b.click();
    });
  };
  ligar('cep', 'buscar-cep', 'logradouro', 8);
  ligar('cnpj', 'buscar-cnpj', 'razao_social', 14);
});
