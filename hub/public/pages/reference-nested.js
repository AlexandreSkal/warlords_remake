import { display, el, empty, list } from '../dom.js';
import { fieldLabel } from '../reference-data.js';

function namedSection(label, content) {
  return el('section', { class: 'panel', 'aria-label': label }, el('h2', {}, label), content);
}

export function referenceTechTree(rows) {
  return rows.filter(group => typeof group?.race === 'string').map(({ race, buildings }) => {
    const entries = Array.isArray(buildings) ? buildings.filter(Boolean) : [];
    return namedSection(race, entries.length ? el('div', { class: 'table-wrap' },
      el('table', { 'aria-label': race + ' construction' },
        el('thead', {}, el('tr', {}, ['Building', 'Code', 'Tier'].map(label => el('th', { scope: 'col' }, label)))),
        el('tbody', {}, entries.map(({ name, code, tier }) =>
          el('tr', {}, el('th', { scope: 'row' }, display(name)), el('td', {}, display(code)), el('td', {}, display(tier)))))))
      : empty('No construction entries.'));
  });
}

function combatValue(value, field) {
  if (Array.isArray(value)) {
    return field === 'rules' || field === 'damage_types'
      ? list(value.map(entry => combatValue(entry)))
      : el('ol', { start: '0' }, value.map(entry => el('li', {}, combatValue(entry))));
  }
  if (value && typeof value === 'object') {
    return el('dl', {}, Object.entries(value).map(([key, entry]) =>
      el('div', {}, el('dt', {}, fieldLabel('combat', key)), el('dd', {}, combatValue(entry, key)))));
  }
  return display(value);
}

export function referenceCombat(document) {
  return Object.entries(document ?? {}).map(([field, value]) =>
    namedSection(fieldLabel('combat', field), combatValue(value, field)));
}
