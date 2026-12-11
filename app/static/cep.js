// Busca ao sair do campo, sem precisar do botão (HU-003, HU-020). Sem JavaScript,
// os botões "Buscar endereço" e "Buscar CNPJ" fazem o mesmo.
document.addEventListener('DOMContentLoaded', () => {
  const ligar = (campo, botao, vazio, tamanho, limpar) => {
    const c = document.getElementById(campo), b = document.getElementById(botao), v = document.getElementById(vazio);
    if (!c || !b || !v) return;
    c.addEventListener('change', () => {
      if (limpar(c.value).length === tamanho && !v.value.trim()) b.click();
    });
  };
  ligar('cep', 'buscar-cep', 'logradouro', 8, t => t.replace(/\D/g, ''));
  // CNPJ numérico ou alfanumérico (IN RFB 2.229/2024).
  ligar('cnpj', 'buscar-cnpj', 'razao_social', 14, t => t.toUpperCase().replace(/[^A-Z0-9]/g, ''));
});
