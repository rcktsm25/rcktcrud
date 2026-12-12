/* Abro el menú móvil sin modificar los scripts de formularios y permisos de Django. */
(() => {
  const sidebar = document.querySelector('.admin-sidebar');
  const toggle = document.querySelector('.admin-menu-toggle');
  const close = document.querySelector('.admin-menu-close');
  const backdrop = document.querySelector('.admin-menu-backdrop');
  if (!sidebar || !toggle) return;
  const media = matchMedia('(max-width: 900px)');
  const setOpen = open => {
    sidebar.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    backdrop.hidden = !open;
    sidebar.inert = media.matches && !open;
    if (open) close.focus();
    else if (media.matches) toggle.focus();
  };
  toggle.addEventListener('click', () => setOpen(true));
  close.addEventListener('click', () => setOpen(false));
  backdrop.addEventListener('click', () => setOpen(false));
  document.addEventListener('keydown', event => {
    if (!sidebar.classList.contains('is-open')) return;
    if (event.key === 'Escape') setOpen(false);
    if (event.key === 'Tab') {
      const items = [...sidebar.querySelectorAll('a,button')];
      const first = items[0], last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
      if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
    }
  });
  media.addEventListener('change', () => { sidebar.classList.remove('is-open'); backdrop.hidden = true; toggle.setAttribute('aria-expanded', 'false'); sidebar.inert = media.matches; });
  sidebar.inert = media.matches;
})();
