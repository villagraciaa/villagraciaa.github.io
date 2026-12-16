function toggleMenu() {
  const menu = document.querySelector(".menu-links");
  const icon = document.querySelector(".hamburger-icon");
  if (!menu || !icon) return;
  const open = menu.classList.toggle("open");
  icon.classList.toggle("open", open);
  icon.setAttribute("aria-expanded", String(open));
}
document.addEventListener("keydown", function (event) {
  const icon = document.querySelector(".hamburger-icon");
  if (event.key === "Escape" && icon && icon.getAttribute("aria-expanded") === "true") {
    toggleMenu();
    icon.focus();
  }
});
