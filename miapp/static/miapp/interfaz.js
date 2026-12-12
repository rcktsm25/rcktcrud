/* Uso JavaScript para la búsqueda, el resumen y la confirmación, sin cambiar las rutas del CRUD. */
(() => {
  'use strict';
  if (window.bootstrap) {
    document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(element => {
      new bootstrap.Tooltip(element, {trigger: 'hover focus'});
    });
  }
  const rows = [...document.querySelectorAll('[data-record]')];
  const search = document.querySelector('#buscar');
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('es');
  if (search) {
    search.addEventListener('input', () => {
      const term = normalize(search.value.trim());
      let visible = 0;
      rows.forEach(row => {
        const matches = normalize(`${row.dataset.name} #${row.dataset.id}`).includes(term);
        row.hidden = !matches;
        if (matches) visible++;
      });
      document.querySelector('#sin-resultados').hidden = visible > 0 || rows.length === 0;
      document.querySelector('#result-count').textContent = `${visible} de ${rows.length} registros`;
    });
  }
  if (document.querySelector('#value-chart')) {
    const values = rows.map(row => Number(row.dataset.value));
    const sum = values.reduce((total, value) => total + value, 0);
    const format = new Intl.NumberFormat('es-CL', {maximumFractionDigits: 2});
    document.querySelector('#total-valores').textContent = format.format(sum);
    document.querySelector('#promedio-valores').textContent = values.length ? format.format(sum / values.length) : '—';
    // Dibujo los valores reales en SVG. La escala incluye el cero y admite valores negativos.
    const chart = document.querySelector('#value-chart');
    const chartRows = [...rows].sort((a, b) => Number(a.dataset.id) - Number(b.dataset.id)).slice(0, 8);
    if (chartRows.length) {
      chart.setAttribute('role', 'img');
      chart.setAttribute('aria-label', 'Valores por registro: ' + chartRows.map(row => `${row.dataset.name}: ${row.dataset.value}`).join('; '));
      const drawChart = () => {
        const width = Math.max(chart.clientWidth, 240);
        const height = 177;
        const low = Math.min(0, ...chartRows.map(row => Number(row.dataset.value)));
        const high = Math.max(1, ...chartRows.map(row => Number(row.dataset.value)));
        const y = value => 135 - (value - low) / (high - low) * 105;
        const points = chartRows.map((row, index) => ({
          x: chartRows.length === 1 ? width / 2 : 35 + index * (width - 64) / (chartRows.length - 1),
          y: y(Number(row.dataset.value)), row,
        }));
        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.classList.add('line-chart');
        svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
        svg.setAttribute('aria-hidden', 'true');
        // Creo cada nodo por separado para que los nombres se inserten siempre como texto.
        const node = (tag, attrs, text, parent = svg) => {
          const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
          Object.entries(attrs).forEach(([key, value]) => element.setAttribute(key, value));
          if (text !== undefined) element.textContent = text;
          parent.append(element);
          return element;
        };
        const defs = node('defs', {});
        const pattern = node('pattern', {id:'chart-hatch', width:4, height:4, patternUnits:'userSpaceOnUse'}, undefined, defs);
        node('path', {d:'M 0 0 L 0 4', stroke:'#111', 'stroke-width':0.6, opacity:0.3}, undefined, pattern);
        [low, (low + high) / 2, high].forEach(value => {
          node('line', {x1:30, x2:width - 15, y1:y(value), y2:y(value), stroke:'#aaa99f', 'stroke-width':0.6, 'stroke-dasharray':'2 3'});
          node('text', {x:0, y:y(value) + 3, fill:'#55554d', 'font-size':9, 'font-family':'Arial'}, format.format(value));
        });
        const route = points.map(point => `${point.x},${point.y}`).join(' ');
        node('polygon', {points:`${points[0].x},${y(0)} ${route} ${points[points.length - 1].x},${y(0)}`, fill:'url(#chart-hatch)'});
        node('polyline', {points:route, fill:'none', stroke:'#111', 'stroke-width':1.8, 'stroke-linejoin':'round'});
        points.forEach((point, index) => {
          const dot = node('circle', {cx:point.x, cy:point.y, r:3.5, fill:index === points.length - 1 ? '#c8f000' : '#111', stroke:'#111'});
          node('title', {}, `${point.row.dataset.name}: ${point.row.dataset.value}`, dot);
          node('text', {x:point.x, y:point.y - 10, 'text-anchor':'middle', fill:'#111', 'font-size':10, 'font-family':'Arial', 'font-weight':700}, format.format(Number(point.row.dataset.value)));
          const name = point.row.dataset.name;
          const maxLetters = Math.max(4, Math.floor((width - 60) / chartRows.length / 5));
          node('text', {x:point.x, y:157, 'text-anchor':'middle', fill:'#111', 'font-size':9, 'font-family':'Arial'}, name.length > maxLetters ? name.slice(0, maxLetters) + '…' : name);
        });
        chart.replaceChildren(svg);
      };
      drawChart();
      if (window.ResizeObserver) new ResizeObserver(drawChart).observe(chart);
    }
  }

  const modalElement = document.querySelector('#delete-modal');
  if (modalElement && window.bootstrap) {
    const modal = new bootstrap.Modal(modalElement);
    let trigger;
    document.querySelectorAll('[data-delete-name]').forEach(link => {
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        trigger = link;
        bootstrap.Tooltip.getInstance(link)?.hide();
        // Uso textContent para mostrar el nombre como texto, aunque contenga etiquetas HTML.
        document.querySelector('#delete-name').textContent = link.dataset.deleteName;
        document.querySelector('#delete-form').action = link.href;
        modal.show();
      });
    });
    modalElement.addEventListener('hidden.bs.modal', () => trigger?.focus());
  }
})();
