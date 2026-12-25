// Matches (T279): what the game wrote down of each match, by hand or by computers,
// what looks wrong in it, and the sum of a batch.
import { api } from '../api.js';
import { lineChart } from '../components/line-chart.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';
import { el, empty, link, main } from '../dom.js';
import { clock, resources } from '../match-analysis.js';

const index = '/production/matches';
const colours = ['#3987e5', '#e66767', '#199e70', '#c98500', '#9887ef', '#e76624', '#00a8b8', '#e24d8b']; // as the sides in the game
const levelNames = { bug: '✖ Bug', odd: '▲ Odd', look: '⚑ Marked' };
const count = value => Math.round(value).toLocaleString('en');
const nameOf = ({ side, computer, level }, kind) => 'Side ' + side + (kind === 'battle' || kind === 'test' ? '' : computer ? ' (' + (level ? 'computer, ' + level : 'computer') + ')' : ' (player)');
const day = started => new Date(started).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
const words = id => id.replaceAll('-', ' ');

function result({ state, winner, sides, kind }) {
  if (state === 'won') return nameOf(sides.find(({ side }) => side === winner) ?? { side: winner, computer: true }, kind) + ' won';
  return { nobody: 'Nobody left', time: 'No winner in time', quit: 'Left before the end', crash: 'Stopped, maybe a crash', running: 'Being played' }[state] ?? state;
}

const table = (label, head, rows) => el('div', { class: 'table-wrap' }, el('table', { 'aria-label': label },
  el('thead', {}, el('tr', {}, head.map(name => el('th', { scope: 'col' }, name)))),
  el('tbody', {}, rows.map(([first, ...rest]) => el('tr', {}, el('th', { scope: 'row' }, first), rest.map(cell => el('td', {}, cell)))))));

const badge = level => el('span', { class: 'finding-' + level }, levelNames[level]);

function counted(findings) {
  const levels = Object.keys(levelNames).map(level => [level, findings.filter(finding => finding.level === level).length]).filter(([, many]) => many);
  return levels.length ? el('span', { class: 'finding-counts' }, levels.map(([level, many]) => el('span', { class: 'finding-' + level }, levelNames[level] + ' ' + many))) : 'Nothing';
}

const unitRows = units => Object.entries(units).sort(([, a], [, b]) => b.made - a.made)
  .map(([type, tally]) => [words(type), count(tally.made), count(tally.lost), count(tally.killed), count(tally.dealt), count(tally.taken)]);
const unitHead = ['Unit', 'Made', 'Lost', 'Killed', 'Damage done', 'Damage taken'];

function batchPanel(batch) {
  const wins = Object.entries(batch.wins).map(([side, many]) => 'side ' + side + ' won ' + many).join(', ');
  return el('article', { class: 'panel', 'aria-label': 'Batch ' + batch.name },
    el('h2', {}, batch.name),
    el('p', {}, batch.matches + ' matches, ' + batch.ended + ' with a winner' + (wins ? ': ' + wins : '') + '. ' +
      (batch.median === null ? '' : 'Half of them ended within ' + clock(batch.median) + '. ') + (batch.build ? 'Build ' + batch.build + '.' : '')),
    batch.findings.length ? el('ul', { class: 'findings' }, batch.findings.map(({ level, id, text, matches, example }) => el('li', {}, badge(level), ' ',
      id === 'one-side' ? text : ['In ' + matches + ' of ' + batch.matches + ' matches, as: ' + text + ' ', link('See one', index + '/' + example)])))
      : empty('Nothing looked wrong.'),
    el('details', {}, el('summary', {}, 'Units of the whole batch'), table('Units of ' + batch.name, unitHead, unitRows(batch.units))));
}

async function showList() {
  heading('Matches');
  main.append(el('p', {}, 'Every match played in the game window is kept here. In a match, F8 marks a moment to look at later. ',
    'Computers play a batch with ', el('code', {}, 'unreal/scripts/play_matches.sh 10'), ', and big armies meet with ', el('code', {}, 'play_battle.sh 500'), '.'));
  const { matches, batches, broken } = await api('/api/matches');
  if (!matches.length && !broken.length) return main.append(empty('No match yet.'));
  if (broken.length) main.append(el('p', { role: 'alert' }, 'Cannot be read: ' + broken.join(', ')));
  const only = new URLSearchParams(location.search).get('show') ?? 'all';
  const choices = [['all', 'All'], ['player', 'Played by hand'], ['computer', 'Computers'], ['battle', 'Big battles'], ['test', 'Tests']];
  main.append(el('nav', { class: 'actions match-filter', 'aria-label': 'Which matches' }, choices.map(([id, name]) =>
    el('a', { href: id === 'all' ? index : index + '?show=' + id, ...(id === only ? { 'aria-current': 'true' } : {}) }, name))));
  const shown = matches.filter(({ kind }) => only === 'all' || kind === only);
  if (only !== 'player') main.append(...batches.filter(({ kind }) => only === 'all' ? kind !== 'battle' : kind === only).map(batchPanel));
  main.append(shown.length ? table('Matches', ['Match', 'Result', 'Length', 'Found', 'Batch'], shown.map(match => [
    link(day(match.started), index + '/' + match.id), result(match), clock(match.seconds), counted(match.findings), match.batch || ({ player: 'By hand', test: 'Test' }[match.kind] ?? '—')]))
    : empty('No match of this kind yet.'));
}

function findingItem({ level, text, side, t, times, places, picture }) {
  const facts = [side ? 'side ' + side : null, t === null || t === undefined ? null : 'at ' + clock(t), times > 1 ? times + ' times' : null,
    places?.length ? 'near ' + places.map(([x, y]) => Math.round(x) + ', ' + Math.round(y)).join('; ') + ' m' : null].filter(Boolean);
  return el('li', {}, badge(level), ' ', text, facts.length ? el('small', {}, ' ' + facts.join(' · ')) : null,
    picture ? el('a', { href: '/match-pictures/' + picture }, el('img', { src: '/match-pictures/' + picture, alt: 'The screen at ' + clock(t), loading: 'lazy' })) : null);
}

const sum = amounts => amounts.reduce((total, amount) => total + amount, 0);
const measures = [
  ['Army, by its price', now => now.worth], ['Soldiers', now => now.soldiers], ['Units lost', now => now.lost],
  ['Resources in stock, together', now => sum(now.stock)], ['Resources earned, together', now => sum(now.earned)], ['Mines', now => now.mines],
];

async function showMatch(id) {
  heading('Match');
  const match = await api('/api/matches/' + encodeURIComponent(id));
  const { sides, samples, events, findings } = match;
  const title = day(match.started);
  main.querySelector('h1').textContent = title;
  document.title = 'Match ' + title + ' · Warlords Hub';
  main.append(link('All matches', index),
    el('p', {}, el('strong', {}, result(match)), ' after ' + clock(match.seconds) + '. ', match.map + ', seed ' + match.seed + (match.build ? ', build ' + match.build : '') + (match.batch ? ', batch ' + match.batch : '') + '.'),
    el('section', { class: 'panel', 'aria-label': 'What was found' }, el('h2', {}, 'What was found'),
      findings.length ? el('ul', { class: 'findings' }, findings.map(findingItem)) : empty('Nothing looked wrong.')));
  const times = samples.map(({ t }) => t);
  const valueOf = (sample, side, read) => { const now = sample.sides.find(entry => entry.side === side); return now ? read(now) : 0; };
  if (samples.length > 1) {
    main.append(el('section', { class: 'charts', 'aria-label': 'Over time' }, measures.map(([name, read]) => lineChart({ title: name, times, clock, format: count,
      series: sides.map((side, order) => ({ name: nameOf(side, match.kind), colour: colours[order % colours.length], values: samples.map(sample => valueOf(sample, side.side, read)) })) })),
      lineChart({ title: 'Milliseconds a frame', times: times.slice(1), clock, format: count, series: [
        { name: 'on average', colour: '#c4c4c4', values: samples.slice(1).map(({ frame }) => frame) },
        { name: 'the longest', colour: '#d28e05', values: samples.slice(1).map(({ worst }) => worst) }] })));
    main.append(el('details', { class: 'panel' }, el('summary', {}, 'The numbers'), table('Numbers over time',
      ['Time', ...sides.flatMap(({ side }) => ['Side ' + side + ' ' + resources.join(' / '), 'Soldiers', 'Army'])],
      samples.map(sample => [clock(sample.t), ...sides.flatMap(({ side }) => {
        const now = sample.sides.find(entry => entry.side === side);
        return now ? [now.stock.join(' / '), String(now.soldiers), now.army + ' of ' + now.armyLimit] : ['—', '—', '—'];
      })]))));
  }
  for (const side of sides) {
    main.append(el('section', { class: 'panel', 'aria-label': nameOf(side, match.kind) }, el('h2', {}, nameOf(side, match.kind)), table('Units of side ' + side.side, unitHead, unitRows(side.units ?? {}))));
  }
  main.append(el('details', { class: 'panel' }, el('summary', {}, 'What happened (' + events.length + ')'),
    table('What happened', ['Time', 'Side', 'What', ''], events.map(event => [clock(event.t), String(event.side), event.kind, event.text]))));
}

export default ({ match }) => (match ? showMatch(match) : showList());
