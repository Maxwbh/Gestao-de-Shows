// Janelas de alerta e de confirmação (<dialog open> no HTML): sem JS aparecem na página; com JS viram modal.
// Alerta: o × (form method="dialog") fecha. Confirmação ({% confirmar_acao %}): Esc, o × e Cancelar fazem o mesmo;
// Cancelar com link para âncora da própria página só fecha a janela (o que foi digitado continua na tela).
document.addEventListener("DOMContentLoaded", () => {
  for (const d of document.querySelectorAll("dialog.alerta-dialogo[open], dialog[data-modal][open]")) {
    if (typeof d.showModal !== "function") continue;
    d.close();
    d.showModal();
    d.querySelector("[autofocus]")?.focus();
    const cancelar = d.querySelector("a[data-cancelar]");
    if (!cancelar) continue;
    const sair = (ev) => {
      const href = cancelar.getAttribute("href") || "";
      if (href.startsWith("#")) {
        ev?.preventDefault();
        d.close();
        document.querySelector(href)?.scrollIntoView({ block: "start" });
        document.querySelector(href)?.focus({ preventScroll: true });
      }
    };
    for (const a of d.querySelectorAll("a[data-cancelar]")) a.addEventListener("click", sair);
    d.addEventListener("cancel", (ev) => {
      ev.preventDefault();
      if ((cancelar.getAttribute("href") || "").startsWith("#")) sair();
      else window.location.href = cancelar.href;
    });
  }
});
