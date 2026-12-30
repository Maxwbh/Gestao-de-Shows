// Popup de alerta (<dialog open> no HTML): sem JS ele aparece na página; com JS vira modal.
// O × (form method="dialog") fecha nos dois casos.
document.addEventListener("DOMContentLoaded", () => {
  for (const d of document.querySelectorAll("dialog.alerta-dialogo[open]")) {
    if (typeof d.showModal !== "function") continue;
    d.close();
    d.showModal();
    d.querySelector("[autofocus]")?.focus();
  }
});
