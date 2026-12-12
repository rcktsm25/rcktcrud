/* Guardo el mismo tema para el CRUD y el administrador, sin cambiar la sesión de Django. */
(() => {
  const key = 'rckt-theme';
  let current = 'light';
  try { current = localStorage.getItem(key) === 'dark' ? 'dark' : 'light'; } catch (_) { /* Mantengo el modo claro si el navegador bloquea el almacenamiento. */ }
  const apply = theme => {
    current = theme;
    document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    document.querySelectorAll('[data-theme-toggle]').forEach(button => {
      const dark = theme === 'dark';
      const labelText = dark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro';
      button.setAttribute('aria-pressed', String(dark));
      button.setAttribute('aria-label', labelText);
      button.setAttribute('title', labelText);
      const label = button.querySelector('[data-theme-label]');
      const icon = button.querySelector('[data-theme-icon]');
      if (label) label.textContent = dark ? 'Modo claro' : 'Modo oscuro';
      if (icon) icon.className = dark ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    });
  };
  apply(current);
  document.addEventListener('DOMContentLoaded', () => {
    apply(current);
    document.querySelectorAll('[data-theme-toggle]').forEach(button => button.addEventListener('click', () => {
      const next = current === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, next); } catch (_) { /* El botón sigue funcionando sin persistencia. */ }
      apply(next);
    }));
  });
  window.addEventListener('storage', event => { if (event.key === key) apply(event.newValue === 'dark' ? 'dark' : 'light'); });
})();
