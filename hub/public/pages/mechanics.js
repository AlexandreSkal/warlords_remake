// Mechanics: one catalog. The Combat, Economy and Progression overviews head
// their category; every rule type from content/mechanics/ is listed under its
// category with its status.
import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { mechanicCategories } from '../editable.js';

export const mechanics = [
  { id: 'combat', name: 'Combat' },
  { id: 'economy', name: 'Economy' },
  { id: 'progression', name: 'Progression' },
];

const title = category => category[0].toUpperCase() + category.slice(1);

export function mechanicItems(documents) {
  return el('ul', { class: 'catalog-list' }, documents.map(mechanic => el('li', {},
    link(mechanic.name, '/mechanics/' + mechanic.id), ' ',
    el('span', { class: 'status-badge status-' + mechanic.status }, mechanic.status),
    el('p', { class: 'muted' }, mechanic.summary))));
}

export default async function render() {
  document.title = 'Mechanics · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, 'Mechanics'));
  const { mechanics: entries } = await api('/api/balance');
  const documents = entries.map(entry => entry.document).sort((a, b) => a.name.localeCompare(b.name));
  const groups = [...mechanicCategories, null].map(category => {
    const overview = mechanics.find(system => system.id === category);
    const items = documents.filter(mechanic => (mechanic.category ?? null) === category);
    if (!overview && !items.length) return null;
    const name = category ? title(category) : 'Other';
    return el('section', { class: 'catalog-group', 'aria-label': name },
      el('h2', {}, overview ? link(overview.name, '/mechanics/' + overview.id) : name),
      items.length ? mechanicItems(items) : empty('No rule types yet.'));
  });
  main.append(el('section', { class: 'panel', 'aria-label': 'Mechanic catalog' },
    el('p', {}, 'Rule types the simulation understands or will understand. Status: proposed, accepted (owner decided), ',
      'implemented (the simulation does it today), verified (tested in play). Units use them as rules on their ',
      link('balance sheets', '/balance'), '.'),
    groups));
}
