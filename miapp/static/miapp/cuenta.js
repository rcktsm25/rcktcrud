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

  const dateEl = document.querySelector('.account-date[data-clock-url]');
  const clockEl = dateEl ? dateEl.querySelector('.account-clock') : null;
  if (!dateEl || !clockEl) return;

  const url = dateEl.dataset.clockUrl;
  const formatter = new Intl.DateTimeFormat('es-CL', {
    timeZone: 'America/Santiago',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
  let offset = 0;

  const renderClock = () => {
    clockEl.textContent = formatter.format(new Date(Date.now() + offset));
  };

  const syncClock = () => {
    fetch(url, { credentials: 'same-origin', cache: 'no-store' })
      .then(res => (res.ok ? res.json() : null))
      .then(data => {
        if (!data || typeof data.timestamp !== 'number') return;
        offset = data.timestamp - Date.now();
        renderClock();
      })
      .catch(() => { /* Si falla la red, el reloj sigue avanzando con la hora local. */ });
  };

  syncClock();
  setInterval(renderClock, 1000);
  setInterval(() => { if (document.visibilityState === 'visible') syncClock(); }, 60000);
})();
