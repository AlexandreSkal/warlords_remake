import { button, el } from '../dom.js';
import { warTable } from './war-table.js';

// The table of war-table.js, remembered by this browser, and the list of who holds what.
const store = 'etheria-realms';
export const slug = race => race.toLowerCase().replaceAll(' ', '-');

export const loadTable = provinces => warTable(provinces, {
  random: Math.random,
  load() { try { return JSON.parse(localStorage.getItem(store)); } catch { return null; } },
  save(data) { try { localStorage.setItem(store, JSON.stringify(data)); } catch { /* it lasts until the page closes */ } },
});

const told = events => events.map(({ race, item, from }) => `${race} took ${item.name}${from ? ' from the ' + from : ''}.`).join(' ');

// `banner(race)` is the address of its banner, `point(realm)` is called to show its lands on the map.
export function realmList(table, { banner, point, undo, home }) {
  const rows = el('ul', {});
  const news = el('p', { role: 'status' });
  const back = button('Undo', undo);
  function refresh(events = []) {
    back.disabled = !table.canUndo();
    news.textContent = told(events);
    rows.replaceChildren(...[...table.realms].sort((a, b) => b.lands.size - a.lands.size || a.race.localeCompare(b.race)).map(realm => {
      const crowns = [...realm.lands].reduce((sum, item) => sum + item.tribute, 0);
      return el('li', { class: realm.lands.size ? '' : 'gone' }, el('img', { src: banner(realm.race), alt: '', width: 24, height: 36 }),
        button(realm.race, () => point(realm), { title: 'Show the lands of the ' + realm.race }),
        el('span', {}, ` ${realm.lands.size} ${realm.lands.size === 1 ? 'province' : 'provinces'}, ${crowns} ${crowns === 1 ? 'crown' : 'crowns'}`));
    }));
  }
  refresh();
  return { refresh, node: el('section', { class: 'etheria-realms', 'aria-label': 'Realms' }, el('h2', {}, 'Realms'), news, rows,
    el('div', { class: 'etheria-controls' }, back, button('Start again', home))) };
}
