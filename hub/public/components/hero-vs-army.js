import { el, empty, link } from '../dom.js';
import { balanceNumber, balancePanel, balanceTable } from './matrix.js';

const percent = value => Number.isFinite(value) ? balanceNumber(value * 100) + '%' : 'Unavailable';

export function heroVsArmy(id) {
  return balancePanel('Hero vs army', { view: 'hero', id }, ({ band, series }) => {
    if (!series.some(hero => hero.rows.length)) return empty('No race hero or progression levels are recorded.');
    return el('div', {},
      band ? el('p', {}, 'Target hero share ' + percent(band.min) + ' to ' + percent(band.max) + '. ',
        link('Balance decision', '/design/decisions/hero-army-power'))
        : empty('No decided target band in content/design/decisions/hero-army-power.md.'),
      el('p', {}, 'Army power is the sum for one unit of each type in the race and tier. Hero share uses combined hero and army power.'),
      series.filter(hero => hero.rows.length).map(({ name, rows }) => el('section', { 'aria-label': name },
        el('h3', {}, name), balanceTable(name + ' by level',
          ['Level', 'XP', 'Tier', 'Hero power', 'Army power', 'Hero share', 'Status'],
          rows.map(({ level, xp, tier, power, army, share, status }) =>
            [String(level), balanceNumber(xp), balanceNumber(tier), balanceNumber(power),
              balanceNumber(army), percent(share), status])))));
  });
}
