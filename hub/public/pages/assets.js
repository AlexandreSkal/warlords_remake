import { api } from '../api.js';
import { el, link, empty, main, valueText } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';

export default function render() {
  heading('Assets', 'content/');
  const race = new URLSearchParams(location.search).get('race');
  const query = race ? '?' + new URLSearchParams({ race }) : '';
  main.append(asyncPanel('Asset library', race ? link('All assets', '/production/assets') : null, async () => {
    const { assets, truncated } = await api('/api/assets' + query);
    const warning = truncated ? el('p', { role: 'status' }, 'Asset scan reached its limit. Results may be incomplete.') : null;
    if (!assets.length) return el('div', {}, warning,
      empty('No assets found in ' + (race ? 'content/races/' + race + '/' : 'content/') + '.'));
    const columns = ['File', 'Owner', 'Type', 'Size (bytes)', 'Triangles', 'Clips', 'Validation'];
    const rows = assets.map(({ path, owner, type, size, triangles, clips, validation }) => {
      const ownerName = owner?.path.split('/').at(-2);
      const cells = [owner?.url ? link(ownerName, owner.url) : valueText(owner?.path),
        type, String(size), valueText(triangles), valueText(clips.join(', ')), validation];
      return el('tr', {}, el('th', { scope: 'row' }, path), cells.map(cell => el('td', {}, cell)));
    });
    return el('div', {}, warning,
      el('div', { class: 'table-wrap', tabindex: '0', role: 'region', 'aria-label': 'Asset details' },
        el('table', { 'aria-label': 'Assets' },
          el('thead', {}, el('tr', {}, columns.map(label => el('th', { scope: 'col' }, label)))),
          el('tbody', {}, rows))));
  }, 'Could not load assets.'));
}
