/* Cierro los menús al salir de ellos y devuelvo el foco al pulsar Escape. */
(() => {
  const menus = [...document.querySelectorAll('.account-popover')];
  menus.forEach(menu => menu.addEventListener('toggle', () => {
    menu.querySelector('summary').setAttribute('aria-expanded', String(menu.open));
    if (menu.open) menus.filter(other => other !== menu).forEach(other => { other.open = false; });
  }));
  document.addEventListener('click', event => {
    menus.forEach(menu => { if (!menu.contains(event.target)) menu.open = false; });
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    menus.filter(menu => menu.open).forEach(menu => { menu.open = false; menu.querySelector('summary').focus(); });
  });
})();
