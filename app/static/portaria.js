// P01: câmera (BarcodeDetector, quando o navegador tem), modos Câmera e Leitor (UX-014) e aviso de sem conexão.
// Sem JS a tela funciona: o leitor Bluetooth ou a digitação preenchem o campo.
(function () {
  const form = document.querySelector("[data-leitura]");
  if (!form) return;
  const campo = form.querySelector("#codigo");
  const semConexao = form.querySelector("[data-sem-conexao]");

  const caixa = form.querySelector("[data-camera]");
  const video = caixa.querySelector("video");
  const digitar = form.querySelector("[data-modo-leitor]");
  const modos = form.querySelector("[data-modos]");
  const aviso = form.querySelector("[data-camera-aviso]");
  const temCamera = "BarcodeDetector" in window && !!navigator.mediaDevices;
  let fluxo = null;

  // UX-014: modo Câmera (campo escondido, sem teclado por cima) ou Leitor ou digitar (foco no campo).
  // A escolha fica no aparelho, num cookie, para a tela seguinte já abrir no mesmo modo.
  const guardar = (modo) => { document.cookie = `portaria_modo=${modo}; path=/portaria/; max-age=31536000; SameSite=Lax`; };
  const pararCamera = () => { if (fluxo) fluxo.getTracks().forEach((t) => t.stop()); fluxo = null; };
  function modoLeitor(focar = true) {
    pararCamera();
    caixa.hidden = true; digitar.hidden = false;
    marcar("leitor");
    if (focar) campo.focus();
  }
  function marcar(modo) {
    if (modos) modos.querySelectorAll("[data-modo]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.modo === modo)));
  }
  async function modoCamera() {
    marcar("camera");
    caixa.hidden = false; digitar.hidden = true; aviso.hidden = true;
    campo.blur();
    try {
      fluxo = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      video.srcObject = fluxo; await video.play();
      const detector = new BarcodeDetector({ formats: ["qr_code"] });
      const procurar = async () => {
        if (!fluxo) return;
        const achados = await detector.detect(video).catch(() => []);
        if (achados.length) {
          pararCamera();
          campo.value = achados[0].rawValue;
          form.requestSubmit();
          return;
        }
        requestAnimationFrame(procurar);
      };
      procurar();
    } catch (e) {
      // Câmera negada ou sem câmera: volta a digitar, sem perder a sessão confirmada.
      guardar("leitor");
      aviso.textContent = "Câmera indisponível · use o leitor ou digite o código.";
      aviso.hidden = false;
      modoLeitor();
    }
  }

  // "Ler próximo QR Code": fecha o resultado e volta à leitura no mesmo modo, sem recarregar.
  const proximo = document.querySelector("[data-ler-proximo]");
  if (proximo) proximo.addEventListener("click", (ev) => {
    ev.preventDefault();
    const res = document.querySelector("[data-resultado]");
    if (res) res.remove();
    campo.value = "";
    if (temCamera && modos && modos.querySelector('[data-modo="camera"]').getAttribute("aria-pressed") === "true") modoCamera();
    else modoLeitor();
  });

  // Com o teclado aberto no celular, o Validar continua à vista.
  campo.addEventListener("focus", () => {
    if (!window.visualViewport) return;
    const mostrar = () => form.querySelector("[data-validar]").scrollIntoView({ block: "nearest" });
    window.visualViewport.addEventListener("resize", mostrar, { once: true });
  });

  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const botoes = form.querySelectorAll("button");
    botoes.forEach((b) => (b.disabled = true));
    try {
      const resposta = await fetch(form.action, { method: "POST", body: new FormData(form), credentials: "same-origin" });
      const html = await resposta.text();
      pararCamera();
      document.open(); document.write(html); document.close();
    } catch (e) {
      semConexao.hidden = false;
      botoes.forEach((b) => (b.disabled = false));
      semConexao.querySelector("button").focus();
    }
  });

  // O leitor físico digita no campo com foco; depois do document.write o autofocus nem sempre vale.
  const emCamera = temCamera && modos && modos.querySelector('[data-modo="camera"]').getAttribute("aria-pressed") === "true";
  if (!emCamera) campo.focus();

  if (!temCamera) return;
  modos.hidden = false;
  form.querySelectorAll("[data-modo]").forEach((b) => b.addEventListener("click", () => {
    guardar(b.dataset.modo);
    if (b.dataset.modo === "camera") modoCamera(); else modoLeitor();
  }));
  // Abre já no modo Câmera se foi o escolhido; com um resultado na tela, espera o "Ler próximo"
  // (o mesmo QR ainda na frente da câmera seria lido de novo).
  if (emCamera) {
    if (document.querySelector("[data-resultado]")) { digitar.hidden = true; }
    else modoCamera();
  }
})();
