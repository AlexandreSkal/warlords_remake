import { api } from '../api.js';
import { el, link, empty, main, cards } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';
import { raceUrl } from '../urls.js';
import { artName } from '../art-compare.js';
import { levelPictures } from '../components/building-levels.js';

export function regenerate() {
  return el('div', {}, empty('Reference unavailable. Run these commands from the project root:'),
    el('pre', {}, `python3 reverse-engineering/scripts/extract_manuals.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/xcr_tool.py extract-all game-files/wbc2 reverse-engineering/extracted/xcr
python3 reverse-engineering/scripts/parse_units.py reverse-engineering/extracted
python3 reverse-engineering/scripts/parse_buildings.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/parse_spells.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/parse_heroes.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/extract_combat.py game-files/wbc2 reverse-engineering/extracted
python3 reverse-engineering/scripts/build_icons.py reverse-engineering/extracted`));
}

function icon(record) {
  const placeholder = el('span', { class: 'catalog-icon', 'aria-hidden': 'true' }, '-');
  return record.icon ? el('img', { class: 'catalog-icon', alt: '', loading: 'lazy',
    src: '/reference-assets/' + record.icon, error: event => event.target.replaceWith(placeholder) }) : placeholder;
}

export function destinations(race) {
  const url = '/races/' + race.id;
  return el('div', { class: 'catalog-links' }, link('Buildings', url + '/buildings'),
    link('Units', url + '/units'), link('Tech tree', url + '/tech-tree'), link('Reference', url + '/reference'));
}

export async function getRace(id) {
  const { races } = await api('/api/catalog');
  return races.find(race => race.id === id);
}

// A design with buildings has its own race page and tree. Without them it is only a draft, and
// the race looks like the others (T619).
export function hasDesign({ races, buildings }, id) {
  const race = races.find(record => record.id === id);
  return Boolean(race && buildings.some(item => item.race === id || (!item.race && race.sharedBuildings?.includes(item.id))));
}

// `ours` is what the page adds at the end of a card.
export function recordCard(race, kind, record, ours = null) {
  const building = kind === 'buildings';
  const place = building && { M: 'Mine', Q: 'Quest building', G: 'Guardian', E: 'Eggs', S: 'Summoned building' }[record.tier]; // never built
  const other = building ? 'units' : 'buildings';
  const relations = building ? record.trains : record.trainedAt;
  const path = '/races/' + race.id + '/';
  const reference = code => link('WBC2 reference →', record.manualIndex != null
    ? '/reference/manual/' + record.manualIndex : '/reference/' + kind + '/' + code);
  const stats = ['hits','combat','speed','damage'].filter(key => record[key] != null);
  const cost = level => Object.entries(level.cost).filter(([,v]) => v != null).map(([k,v]) => v + ' ' + k).join(', ') || 'Cost unavailable';
  const levels = building && levelPictures(record, level => [place ? null : el('span', {}, cost(level)),
    level.hits == null ? null : el('span', {}, level.hits + ' hits'), reference(level.code)]);
  return el('article', { class: 'card catalog-record' + (levels ? ' catalog-grows' : '') },
    levels ? null : icon(record), el('h3', {}, link(artName(record), path + kind + '/' + record.id)),
    record.notes && el('p', {}, record.notes),
    building ? el('div', {}, record.tier === 'C' ? 'Common' : place || 'Tier ' + record.tier, levels ?? record.levels.map(level =>
      el('p', {}, 'Level ' + level.level + (place ? '' : ' · ' + cost(level)), ' ', reference(level.code)))) : el('div', {}, el('p', {}, stats.map(k => k + ' ' + record[k]).join(' · ')), reference(record.code)),
    place ? null : el('strong', {}, building ? 'Trains' : 'Trained at'),
    place ? null : relations.length ? relations.map(id => {
      const target = race[other].find(item => item.id === id);
      return el('a', { class: 'catalog-relation', href: path + other + '/' + id }, icon(target), target.name);
    }) : empty('None recorded.'), ours);
}

export function catalogGrid(race, kind, ours = () => null) {
  if (!race[kind].length) return regenerate();
  const grid = rows => el('div', { class: 'cards' }, rows.map(row => recordCard(race, kind, row, ours(row))));
  if (kind === 'units') return grid(race.units);
  const tiers = [...new Set(race.buildings.map(b => String(b.tier)))].sort();
  return el('div', {}, tiers.map(tier => el('section', {},
    el('h2', {}, ({ T: 'Towers', W: 'Walls', C: 'Common buildings', M: 'Mines', Q: 'Quest buildings', G: 'Guardians', E: 'Eggs', S: 'Summoned buildings' })[tier] ?? 'Tier ' + tier),
    grid(race.buildings.filter(b => String(b.tier) === tier)))));
}

export default function render() {
  heading('Races', 'content/races/');
  main.append(asyncPanel('Race directory', null, async () => {
    const [{ races }, data] = await Promise.all([api('/api/catalog'), api('/api/content')]);
    const extra = data.races.filter(item => !races.some(race => race.id === item.id));
    return el('div', {}, races.length ? el('div', { class: 'cards race-catalog' }, races.map(race =>
      el('article', { class: 'card' }, icon(race), link(race.name, raceUrl(race)),
        el('span', {}, race.buildings.length + ' buildings · ' + race.units.length + ' units'),
        destinations(race)))) : regenerate(), extra.length ? cards(extra, raceUrl) : null);
  }, 'Could not load races.'));
}
