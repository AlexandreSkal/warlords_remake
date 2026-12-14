import { el, empty, link } from '../dom.js';
import { unitUrl } from '../urls.js';
import { balanceNumber, balancePanel, balanceTable } from './matrix.js';

const unitLink = unit => link(unit.name, unitUrl(unit));

export function counterCoverage(race) {
  return balancePanel('Counter coverage', { view: 'coverage', race }, ({ coverage }) => {
    if (!coverage.length) return empty('No enemy damage types or tags are recorded.');
    return el('div', {},
      el('p', {}, 'Damage type counters reduce incoming DPS. Tag counters gain DPS against the tag.'),
      balanceTable('Enemy threats', ['Threat', 'Category', 'Best answer', 'Status'],
        coverage.map(({ threat, kind, counter, status }) => [
          threat, kind, counter ? unitLink(counter) : 'Unavailable', status,
        ])));
  });
}

export function effectiveAgainst(unit) {
  return balancePanel('Effective against', { view: 'unit', race: unit.race, id: unit.id }, ({ best, worst }) => {
    if (!best.length) return empty('No comparable enemy units with combat data.');
    const table = (label, rows) => balanceTable(label, ['Target', 'Expected DPS'],
      rows.map(({ target, damage }) => [unitLink(target), balanceNumber(damage)]));
    return el('div', {},
      el('h3', {}, 'Best matchups'), table('Best matchups', best),
      el('h3', {}, 'Worst matchups'), table('Worst matchups', worst));
  });
}
