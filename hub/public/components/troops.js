import { button, el } from '../dom.js';
import { swatch } from './province-map.js';

// One troop for each race that has a capital (T644). A troop goes from a province to a neighbour; its march is the list of
// provinces it went through, from its capital, and going back takes the last step away. This browser remembers the marches.
const store = 'etheria-troops';
export const slug = race => race.toLowerCase().replaceAll(' ', '-');
export const neighbours = item => [...item.land, ...item.sea];

export function armies(provinces) {
  const byId = new Map(provinces.map(item => [item.id, item]));
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(store)) ?? {}; } catch { /* nothing usable was saved */ }
  const troops = provinces.filter(item => item.capital).map(capital => {
    const march = saved[capital.owner];
    const possible = Array.isArray(march) && march[0] === capital.id
      && march.every((id, i) => byId.has(id) && (!i || neighbours(byId.get(march[i - 1])).includes(id)));
    return { race: capital.owner, capital, march: possible ? march.map(id => byId.get(id)) : [capital],
      get at() { return this.march.at(-1); } };
  });
  const save = () => {
    try { localStorage.setItem(store, JSON.stringify(Object.fromEntries(troops.map(troop => [troop.race, troop.march.map(item => item.id)])))); }
    catch { /* the marches last until the page closes */ }
  };
  return { troops,
    // How many moves away each province is from the troop.
    steps(troop) {
      const far = new Map([[troop.at, 0]]);
      for (const item of far.keys())                                      // grows while it is read
        for (const id of neighbours(item)) if (!far.has(byId.get(id))) far.set(byId.get(id), far.get(item) + 1);
      return far;
    },
    reach: troop => neighbours(troop.at).map(id => byId.get(id)),
    move(troop, item) {
      if (!neighbours(troop.at).includes(item.id)) return false;
      if (troop.march.at(-2) === item) troop.march.pop();
      else troop.march.push(item);
      save();
      return true;
    },
    home() {
      for (const troop of troops) troop.march = [troop.capital];
      save();
    } };
}

// The same moves without the map: a list, for a small screen or a keyboard.
export function troopList({ troops, reach }, { move, home }) {
  const rows = el('ul', {});
  function refresh() {
    rows.replaceChildren(...troops.map(troop => {
      const pick = el('select', { 'aria-label': 'Move the troop of the ' + troop.race }, el('option', { value: '' }, 'Move to…'),
        reach(troop).map((item, i) => el('option', { value: i }, item.name + (troop.at.sea.includes(item.id) ? ' (by sea)' : ''))));
      pick.addEventListener('change', () => {
        if (pick.value === '') return;
        move(troop, reach(troop)[pick.value]);
        rows.querySelector(`[aria-label="Move the troop of the ${troop.race}"]`)?.focus();
      });
      return el('li', {}, swatch(troop.race), ' ' + troop.race + ' in ' + troop.at.name + ' ', pick);
    }));
  }
  refresh();
  return { refresh, node: el('section', { class: 'etheria-legend etheria-troops', 'aria-label': 'Troops' }, el('h2', {}, 'Troops'),
    el('p', {}, 'Drag a troop on the map to a neighbouring province, or click it and then the province. This browser remembers where they are.'),
    rows, button('Troops back to their capitals', home)) };
}
