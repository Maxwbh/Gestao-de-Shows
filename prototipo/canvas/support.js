/* Abre os quadros *.dc.html direto no navegador (fora do canvas).
   Lê o código-fonte do próprio quadro e o desenha com capturas/runtime.js,
   o mesmo renderizador usado para gerar as imagens das HUs. */
(function () {
  if (window.__dcSupport) return; window.__dcSupport = true;
  var base = (document.currentScript && document.currentScript.src || '').replace(/[^\/]*$/, '');
  document.write('<plaintext id="__dc_src" style="display:none">');
  document.addEventListener('DOMContentLoaded', function () {
    var el = document.getElementById('__dc_src'); var src = el ? el.textContent : '';
    if (el) el.remove();
    var s = document.createElement('script'); s.src = base + '../capturas/runtime.js';
    s.onload = function () {
      var st = document.createElement('style'); st.textContent = 'body{margin:0}#dc-root>div{min-height:100vh}'; document.head.appendChild(st);
      window.__render(src);
    };
    document.head.appendChild(s);
  });
})();
