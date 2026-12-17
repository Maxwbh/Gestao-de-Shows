// P01: câmera (BarcodeDetector, quando o navegador tem) e aviso de sem conexão.
// Sem JS a tela funciona: o leitor Bluetooth ou a digitação preenchem o campo.
(function () {
  const form = document.querySelector("[data-leitura]");
  if (!form) return;
  const campo = form.querySelector("#codigo");
  const semConexao = form.querySelector("[data-sem-conexao]");

  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const botoes = form.querySelectorAll("button");
    botoes.forEach((b) => (b.disabled = true));
    try {
      const resposta = await fetch(form.action, { method: "POST", body: new FormData(form), credentials: "same-origin" });
      const html = await resposta.text();
      document.open(); document.write(html); document.close();
    } catch (e) {
      semConexao.hidden = false;
      botoes.forEach((b) => (b.disabled = false));
    }
  });

  if (!("BarcodeDetector" in window) || !navigator.mediaDevices) return;
  const abrir = form.querySelector("[data-abrir-camera]");
  const caixa = form.querySelector("[data-camera]");
  const video = caixa.querySelector("video");
  abrir.hidden = false;
  abrir.addEventListener("click", async () => {
    try {
      const fluxo = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      video.srcObject = fluxo; caixa.hidden = false; abrir.hidden = true; await video.play();
      const detector = new BarcodeDetector({ formats: ["qr_code"] });
      const procurar = async () => {
        const achados = await detector.detect(video).catch(() => []);
        if (achados.length) {
          fluxo.getTracks().forEach((t) => t.stop());
          campo.value = achados[0].rawValue;
          form.requestSubmit();
          return;
        }
        requestAnimationFrame(procurar);
      };
      procurar();
    } catch (e) {
      abrir.textContent = "Câmera indisponível · use o leitor ou digite o código";
      abrir.disabled = true;
    }
  });
})();
