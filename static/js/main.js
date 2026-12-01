// Выпадающий список языков: открыть по кнопке, закрыть по клику вне меню или Esc
document.querySelectorAll("[data-lang]").forEach((box) => {
    const btn = box.querySelector(".lang__btn");
    const close = () => {
      box.classList.remove("is-open");
      btn.setAttribute("aria-expanded", "false");
    };
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const open = box.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("click", close);
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
  });