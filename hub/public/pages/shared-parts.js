// What units and buildings share, so that it is made once (T645): content/art/shared-parts.json.
import { api } from '../api.js';
import { artUrl } from '../art-data.js';
import { heading } from '../components/page.js';
import { el, empty, link, main } from '../dom.js';

const states = { todo: 'Not made yet', made: 'Made, not approved', approved: 'Approved' };
const title = race => race.split('-').map(word => word[0].toUpperCase() + word.slice(1)).join(' ');
const artLink = (name, art) => (art ? link(name, artUrl(...art.split('/'))) : name);

function table(labels, rows) {
  return el('div', { class: 'table-wrap' }, el('table', {},
    el('thead', {}, el('tr', {}, labels.map(label => el('th', { scope: 'col' }, label)))),
    el('tbody', {}, rows.map(([first, ...rest]) => el('tr', {}, el('th', { scope: 'row' }, first), rest.map(cell => el('td', {}, cell)))))));
}

function groupPanel(group, levels) {
  const { base } = group;
  return el('section', { class: 'panel', 'aria-label': group.name, id: group.id }, el('h2', {}, group.name + ' (' + group.uses.length + ')'),
    el('p', {}, group.summary),
    el('p', {}, el('strong', {}, 'Base: '), ...(base ? [artLink(base.art, base.art), ', ' + base.slot + ' ', el('span', { class: 'status-badge' }, states[base.state])] : ['not chosen yet'])),
    group.open ? el('p', { class: 'standard-warning', role: 'note' }, el('strong', {}, 'Owner decision open. '), group.open) : null,
    table(['Who', 'Civilization', 'Shares', 'Its own'], group.uses.map(use => [artLink(use.name, use.art), use.race ? title(use.race) : '', levels[use.how], use.own])));
}

export default async function render() {
  heading('Shared parts', 'content/art/shared-parts.json');
  const shared = await api('/api/shared-parts').catch(() => null);
  if (!shared) return main.append(empty('No list of shared parts: write content/art/shared-parts.json.'));
  main.append(el('p', {}, shared.summary),
    el('section', { class: 'panel', 'aria-label': 'Rules' }, el('h2', {}, 'Rules'), el('ul', {}, shared.rules.map(rule => el('li', {}, rule)))),
    ...shared.groups.map(group => groupPanel(group, shared.levels)),
    el('section', { class: 'panel', 'aria-label': 'Same unit in several civilizations' }, el('h2', {}, 'Same unit in several civilizations (' + shared.same.length + ')'),
      el('p', {}, 'One art for all of them; only the colour of the player changes.'),
      table(['Unit', 'Civilizations', 'Art'], shared.same.map(unit => [unit.name, unit.races.map(title).join(', '), unit.art ? artLink(unit.art, unit.art) : 'Not started']))),
    el('section', { class: 'panel', 'aria-label': 'A model of its own' }, el('h2', {}, 'A model of its own (' + shared.own.length + ')'),
      el('p', {}, 'Nothing to share was found beyond the skeleton of their kind. Add a group to the file when one shows up.'),
      el('p', {}, shared.own.flatMap((unit, index) => [index ? ', ' : '', artLink(unit.name, unit.art)]))));
}
