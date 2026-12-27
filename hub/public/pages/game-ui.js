import { api } from '../api.js';
import { el, link, main, empty } from '../dom.js';
import { heading } from '../components/page.js';
import { artUrl } from '../art-data.js';
import { commentButton } from '../components/comments.js';
import { panelsPanel, screensPanel } from '../components/screen-options.js';

const positions = {
  'corner-top-left': [12,12,220,142], top: [244,12,472,64], 'corner-top-right': [728,12,220,142],
  left: [12,166,220,208], right: [728,166,220,208],
  'corner-bottom-left': [12,386,220,142], bottom: [244,386,472,142], 'corner-bottom-right': [728,386,220,142],
};

function svg(tag, attrs, ...children) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  node.append(...children);
  return node;
}

function wireframe(records) {
  const screen = svg('svg', { viewBox: '0 0 960 540', width: '100%', 'aria-label': 'HUD layout' },
    svg('rect', { width: 960, height: 540, rx: 12, fill: '#10161c', stroke: '#637781', 'stroke-width': 3 }),
    svg('text', { x: 480, y: 275, 'text-anchor': 'middle', fill: '#aab7c1', 'font-size': 24 }, 'Battlefield'));
  for (const [area, items] of Object.entries(Object.groupBy(records, item => item.area))) {
    if (!Object.hasOwn(positions, area)) continue;
    const [x, top, width, total] = positions[area];
    const height = total / items.length;
    items.forEach(({id, name}, index) => {
      const y = top + index * height;
      const anchor = svg('a', { href: '#' + id, 'aria-label': name },
        svg('rect', { x, y, width, height: height - 3, rx: 8, fill: '#20313e', stroke: '#ebc783', 'stroke-width': 2 }),
        svg('text', { x: x + width / 2, y: y + height / 2, fill: '#ebc783', 'font-size': 23,
          'text-anchor': 'middle', 'dominant-baseline': 'middle' }, name));
      anchor.addEventListener('click', () => document.getElementById(id).focus());
      screen.append(anchor);
    });
  }
  return screen;
}

export default async function render() {
  heading('UI');
  main.append(el('p', {}, link('Layout of the match screen', '/game/ui/layout'), ' · where each part sits at 1920x1080 and 1280x720, and the keys (T543).'));
  const [arts, { races }] = await Promise.all([api('/api/art').catch(() => []), api('/api/catalog').catch(() => ({ races: [] }))]);
  main.append(screensPanel(arts));
  if (races.length) main.append(panelsPanel(arts, races, run => location.assign(artUrl(run.race, run.unit))));
  const { ui = [] } = await api('/api/content');
  if (!ui.length) return main.append(empty('No interface designs yet.'));
  main.append(el('p', {}, 'HUD components · 16:9 schematic. Select an area to inspect its record.'),
    wireframe(ui), ...ui.map(item => el('article', { id: item.id, class: 'panel', tabindex: -1 },
      el('div', { class: 'section-heading' }, el('h2', {}, item.name), commentButton(item.path, null, item.path)),
      el('small', {}, (item.draft ? 'Draft · ' : '') + item.area),
      el('p', {}, item.purpose), el('p', {}, item.notes),
      item.wbc2 && el('p', {}, 'WBC2 · ' + item.wbc2))));
}
