// One rule type of the mechanics catalog: parameters, lookup tables, the
// attributes that drive it and the units that use it.
import { designNotes } from '../components/design-notes.js';
import { entityColumns } from '../components/entity.js';
import { heading, missing } from '../components/page.js';
import { el, empty, link, list, main } from '../dom.js';
import { loadBalance } from '../balance-data.js';
import { unitUrl } from '../urls.js';

function table(name, columns, rows) {
  return el('div', { class: 'table-wrap' }, el('table', { 'aria-label': name },
    el('caption', {}, name),
    el('thead', {}, el('tr', {}, columns.map(column => el('th', { scope: 'col' }, column)))),
    el('tbody', {}, rows.map(row => el('tr', {}, row.map(value => el('td', {}, String(value ?? '—'))))))));
}

const panel = (name, ...children) => el('section', { class: 'panel', 'aria-label': name }, el('h2', {}, name), ...children);

export default async function render({ mechanic: id }) {
  const data = await loadBalance();
  const mechanic = data.mechanicsById.get(id);
  if (!mechanic) return missing('Mechanics map', '/game/mechanics');
  main.append(link('Back to the Mechanics map', '/game/mechanics'));
  heading(mechanic.name, 'mechanics/' + id + '.json');
  const attributes = [...data.attributesById.values()].filter(attribute => attribute.mechanics?.includes(id));
  const units = data.units.map(entry => entry.document).filter(unit => unit.rules?.some(rule => rule.mechanic === id))
    .sort((a, b) => a.name.localeCompare(b.name));
  main.append(entityColumns([
    panel('Rule', el('p', {}, el('span', { class: 'status-badge status-' + mechanic.status }, mechanic.status),
      mechanic.category ? ' · ' + mechanic.category : ''), el('p', {}, mechanic.summary),
    mechanic.notes ? el('p', { class: 'muted' }, mechanic.notes) : null,
    el('p', {}, link('Edit this mechanic', '/edit/mechanics/' + id))),
    mechanic.parameters?.length ? panel('Parameters', table('Parameters', ['Parameter', 'Type', 'Default', 'Description'],
      mechanic.parameters.map(parameter => [parameter.id, parameter.type, parameter.default, parameter.description]))) : null,
    ...(mechanic.tables ?? []).map(lookup => panel(lookup.name, table(lookup.name, lookup.columns, lookup.rows))),
  ], [
    panel('Used by',
      el('h3', {}, 'Attributes'), attributes.length
        ? list(attributes.map(attribute => link(attribute.name, '/attributes/' + attribute.id))) : empty('No attribute links here yet.'),
      el('h3', {}, 'Units'), units.length
        ? list(units.map(unit => link(unit.name, unitUrl(unit)))) : empty('No unit has this rule yet.')),
    designNotes('/mechanics/' + id),
  ]));
}
