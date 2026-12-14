import { api } from '../api.js';
import { el, empty } from '../dom.js';
import { asyncPanel } from './panel.js';

const format = new Intl.NumberFormat('en', { maximumSignificantDigits: 4 });
export const balanceNumber = value => Number.isFinite(value) ? format.format(value) : 'Unavailable';
export const balanceEmpty = () => empty('Balance analysis needs combat data in content/systems/combat.json and a roster in content/races/. See T023.');

export function balancePanel(label, params, render) {
  return asyncPanel(label, null, async () => {
    const result = await api('/api/balance?' + new URLSearchParams(params));
    return result.unavailable ? balanceEmpty() : render(result);
  }, 'Could not load balance data.');
}

export function balanceTable(label, columns, rows, scrollLabel = label + ' scroll area') {
  const table = el('table', { 'aria-label': label },
    el('thead', {}, el('tr', {}, columns.map(column => el('th', { scope: 'col' }, column)))),
    el('tbody', {}, rows.map(([first, ...rest]) => el('tr', {},
      el('th', { scope: 'row' }, first), rest.map(value => el('td', {}, value))))));
  return el('div', { class: 'table-wrap', role: 'region', 'aria-label': scrollLabel, tabindex: '0' }, table);
}

const matrixTitle = 'Effective damage matrix';

function matrixContent({ units, values }) {
  if (!units.length) return balanceEmpty();
  function filter(label, options) {
    const select = el('select', { change: refresh },
      el('option', { value: '' }, 'All'), options.map(value => el('option', { value }, String(value))));
    return { select, field: el('label', {}, label + ' ', select) };
  }
  const race = filter('Race', [...new Set(units.map(unit => unit.race))].sort());
  const tier = filter('Tier', [...new Set(units.map(unit => unit.derivedTier))].sort((a, b) => a - b));
  const body = el('div');
  function refresh() {
    const rows = units.flatMap((unit, index) =>
      (!race.select.value || race.select.value === unit.race) &&
      (!tier.select.value || Number(tier.select.value) === unit.derivedTier)
        ? [[unit.name, ...values[index].map(balanceNumber)]] : []);
    body.replaceChildren(rows.length
      ? balanceTable('DPS per cost', ['Attacker', ...units.map(unit => unit.name)], rows, 'Matchup table scroll area')
      : empty('No attackers match these filters.'));
  }
  refresh();
  return el('div', {}, el('p', {}, 'Expected damage per second per total resource cost. Filters apply to attackers.'),
    race.field, ' ', tier.field, body);
}

export function damageMatrix() {
  return balancePanel(matrixTitle, { view: 'matrix' }, matrixContent);
}
