import { button, el } from '../dom.js';
import { swatch } from './province-map.js';
import { warTable } from './war-table.js';

// The table of war-table.js, remembered by this browser, and its moves as a list, for a small screen or a keyboard.
const store = 'etheria-lands';
export const slug = race => race.toLowerCase().replaceAll(' ', '-');

export const armies = provinces => warTable(provinces, {
  load() { try { return JSON.parse(localStorage.getItem(store)); } catch { return null; } },
  save(data) { try { localStorage.setItem(store, JSON.stringify(data)); } catch { /* it lasts until the page closes */ } },
});

export function troopList(army, { move, undo, home }) {
  const rows = el('ul', {});
  const back = button('Undo', undo);
  const choices = (label, items) => items.length ? el('optgroup', { label },
    items.sort((a, b) => a.name.localeCompare(b.name)).map(item => el('option', { value: item.id }, item.name))) : null;
  function refresh() {
    back.disabled = !army.canUndo();
    rows.replaceChildren(...army.troops.map(troop => {
      if (!troop.at) return el('li', {}, swatch(troop.race), ' ' + troop.race + ': no provinces left');
      const targets = army.targets(troop);
      const reach = army.reach(troop);
      const pick = el('select', { 'aria-label': 'Move the troop of the ' + troop.race }, el('option', { value: '' }, 'Move to…'),
        choices('Attack', [...targets]), choices('Its provinces', reach.filter(item => !targets.has(item))));
      pick.addEventListener('change', () => {
        const item = reach.find(other => other.id === pick.value);
        if (!item) return;
        move(troop, item);
        rows.querySelector(`[aria-label="Move the troop of the ${troop.race}"]`)?.focus();
      });
      const count = troop.lands.size + (troop.lands.size === 1 ? ' province' : ' provinces');
      return el('li', {}, swatch(troop.race), el('span', {}, `${troop.race}: ${count}, troop in ${troop.at.name}`), pick);
    }));
  }
  refresh();
  return { refresh, node: el('section', { class: 'etheria-legend etheria-troops', 'aria-label': 'Troops' }, el('h2', {}, 'Troops'),
    el('p', {}, 'Drag a troop on the map, or click it and then the province. It goes anywhere inside its provinces and attacks any '
      + 'province on their border. This browser remembers the table.'),
    rows, el('div', { class: 'etheria-controls' }, back, button('Start again', home))) };
}
