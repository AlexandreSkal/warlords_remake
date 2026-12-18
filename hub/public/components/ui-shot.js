import { el } from '../dom.js';

const percent = value => (Math.round(value * 10000) / 100) + '%';

// An image covering screen.frame with numbered boxes; regions are in screen pixels.
export function shot(screen, src, { regions = screen.regions, alt = screen.title, maxWidth = 1024 } = {}) {
  const [left, top, width, height] = screen.frame;
  const boxes = regions.map(({ box: [x, y, w, h], number }, index) => el('span', {
    class: 'ui-region', 'aria-hidden': 'true',
    style: `left: ${percent((x - left) / width)}; top: ${percent((y - top) / height)}; `
      + `width: ${percent(w / width)}; height: ${percent(h / height)}`,
  }, el('span', { class: 'ui-region-number' }, String(number ?? index + 1))));
  const small = width < 600;
  return el('div', {
    class: 'ui-shot' + (small ? ' ui-shot-detail' : ''),
    style: `max-width: ${Math.min(maxWidth, small ? width * 3 : width)}px`,
  }, el('img', { src, alt, width, height }), boxes);
}

// The regions of a screen as a table; adds a Source column when regions carry one.
export function regionTable(screen) {
  if (!screen.regions.length) return null;
  const sourced = screen.regions.some(region => region.source);
  const labels = ['#', 'Region', 'Position (x, y)', 'Size (w × h)', ...(sourced ? ['Source'] : []), 'What sits there'];
  return el('div', { class: 'ui-table-wrap' }, el('table', {},
    el('caption', {}, 'Regions of ' + screen.title),
    el('thead', {}, el('tr', {}, labels.map(label => el('th', { scope: 'col' }, label)))),
    el('tbody', {}, screen.regions.map(({ label, box: [x, y, w, h], text, source }, index) => el('tr', {},
      el('td', {}, String(index + 1)), el('th', { scope: 'row' }, label),
      el('td', {}, `${x}, ${y}`), el('td', {}, `${w} × ${h}`),
      sourced ? el('td', {}, source === 'approximate' ? 'approximate' : 'layout file') : null,
      el('td', {}, text ?? ''))))));
}
