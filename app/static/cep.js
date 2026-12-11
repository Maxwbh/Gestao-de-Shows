// Busca o endereço ao sair do CEP com 8 dígitos e endereço vazio (HU-020).
// Sem JavaScript, o botão "Buscar endereço" faz o mesmo.
document.addEventListener('DOMContentLoaded', () => {
  const cep = document.getElementById('cep');
  const botao = document.getElementById('buscar-cep');
  const endereco = document.getElementById('logradouro');
  if (!cep || !botao || !endereco) return;
  cep.addEventListener('change', () => {
    if (cep.value.replace(/\D/g, '').length === 8 && !endereco.value.trim()) botao.click();
  });
});
