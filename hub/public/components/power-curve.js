import { el, empty, link } from '../dom.js';
import { unitUrl } from '../urls.js';
import { balanceNumber, balancePanel, balanceTable } from './matrix.js';

const colors = ['#1673b1', '#c34e29', '#248053', '#8754ab', '#85641d'];

function rosterEntry(unit) {
  const thumbnail = el('img', {
    src: '/model-assets' + unitUrl(unit) + '/thumbnail.png',
    alt: '', width: '40', height: '40', loading: 'lazy',
    error: event => event.currentTarget.remove(),
  });
  return el('li', {}, thumbnail, link(unit.name, unitUrl(unit)),
    ' · ' + (unit.model ? 'Model recorded' : 'No model recorded'));
}

export function rosterMatrix(races, units) {
  const title = 'Roster matrix';
  const tiers = [...new Set(units.map(unit => unit.derivedTier))].sort((a, b) => a - b);
  const rows = tiers.map(tier => ['Tier ' + tier, ...races.map(race => {
    const roster = units.filter(unit => unit.derivedTier === tier && unit.race === race.id);
    return roster.length ? el('ul', {}, roster.map(rosterEntry)) : 'No units recorded';
  })]);
  return el('section', { class: 'panel', 'aria-label': title }, el('h2', {}, title),
    rows.length ? balanceTable('Units by race and tier', ['Tier', ...races.map(race => race.name)], rows)
      : empty('No units are recorded in content/races/.'));
}

function chart(points) {
  const canvas = el('canvas', {
    width: '640', height: '320', role: 'img', style: 'display:block;width:100%;height:auto',
    'aria-label': 'Cost on the horizontal axis and power on the vertical axis. Unit values are in the table below.',
  });
  const context = canvas.getContext('2d');
  if (!context) return null;
  const maxCost = Math.max(1, ...points.map(point => point.cost));
  const maxPower = Math.max(1, ...points.map(point => point.power));
  const x = cost => 64 + cost / maxCost * 542;
  const y = power => 270 - power / maxPower * 230;
  context.fillStyle = '#fafafa';
  context.fillRect(0, 0, 640, 320);
  context.font = '18px sans-serif';
  context.fillStyle = '#222';
  context.strokeStyle = '#222';
  context.beginPath();
  context.moveTo(64, 37);
  context.lineTo(64, 270);
  context.lineTo(610, 270);
  context.stroke();
  context.fillText('Power', 10, 26);
  context.fillText('Total cost', 290, 305);
  context.fillText(balanceNumber(maxPower), 8, 50);
  context.textAlign = 'right';
  context.fillText(balanceNumber(maxCost), 610, 292);
  const races = [...new Set(points.map(({ unit }) => unit.race))];
  for (const [index, race] of races.entries()) {
    const series = points.filter(({ unit }) => unit.race === race).sort((a, b) => a.cost - b.cost);
    context.strokeStyle = colors[index % colors.length];
    context.fillStyle = context.strokeStyle;
    context.beginPath();
    series.forEach((point, i) => context[i === 0 ? 'moveTo' : 'lineTo'](x(point.cost), y(point.power)));
    context.stroke();
    for (const point of series) {
      context.beginPath();
      context.arc(x(point.cost), y(point.power), 5, 0, 2 * Math.PI);
      context.fill();
    }
  }
  return el('div', {}, canvas, el('ul', {}, races.map((race, index) => el('li', {},
    el('span', { 'aria-hidden': 'true', style: 'color:' + colors[index % colors.length] }, '● '), race))));
}

export function costPowerCurve() {
  return balancePanel('Cost/power curve', { view: 'curve' }, ({ points }) => {
    if (!points.length) return empty('No units have cost, hits and comparable combat data.');
    const tiers = [...new Set(points.map(({ unit }) => unit.derivedTier))].sort((a, b) => a - b);
    return el('div', {},
      el('p', {}, 'Power is mean expected DPS against the same roster of targets for every race, multiplied by hits. A dominated unit costs at least as much as another unit in its race and tier for less power, or costs more for equal power.'),
      tiers.map(tier => {
        const group = points.filter(({ unit }) => unit.derivedTier === tier);
        const label = 'Tier ' + tier;
        return el('section', { 'aria-label': label }, el('h3', {}, label), chart(group),
          balanceTable(label + ' cost and power', ['Unit', 'Race', 'Total cost', 'Power', 'Status'],
            group.map(({ unit, cost, power, status }) => [
              link(unit.name, unitUrl(unit)), unit.race, balanceNumber(cost), balanceNumber(power), status,
            ])));
      }));
  });
}
