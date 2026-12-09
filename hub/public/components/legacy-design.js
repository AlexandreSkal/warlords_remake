import { api } from '../api.js';
import { main, el, link, empty, cards, display, list } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { heading, missing } from '../components/page.js';
import { section } from '../components/panel.js';
import { unitReference } from './unit-reference.js';

import { unitUrl, modelUrl } from '../urls.js';
const raceUrl = race => '/design/races/' + race.id;

function renderRace(data, race) {
  main.append(link('All races', '/design/races'));
  heading(race.name, race.path, race.draft);
  const worlds = data.worlds.filter(world => world.regions?.some(region => region.homeRace === race.id) ||
    race.worlds?.includes(world.id));
  const units = data.units.filter(unit => unit.race === race.id);
  main.append(
    section('Description', race.path, 'description', el('p', {}, race.description)),
    el('section', { class: 'panel', 'aria-label': 'Worlds' }, el('h2', {}, 'Worlds'),
      worlds.length ? list(worlds.map(world => link(world.name, '/levels/' + world.id))) : empty('No home region yet.')),
    section('Units', race.path, 'units', units.length ? cards(units, unitUrl) : empty('No units yet.')));
}

function stats(unit) {
  const entries = Object.entries(unit.stats ?? {});
  return entries.length ? el('dl', {}, entries.map(([key, value]) =>
    el('div', { class: 'stat' }, el('dt', {}, key), el('dd', {}, display(value)),
      commentButton(unit.path, 'stats.' + key, key)))) : empty('No stats recorded yet.');
}

function renderUnit(unit, race) {
  main.append(link(race.name, raceUrl(race)));
  heading(unit.name, unit.path, unit.draft);
  main.append(
    section('Description', unit.path, 'description', el('p', {}, unit.description)),
    section('Role', unit.path, 'role', el('p', {}, unit.role)),
    section('Stats', unit.path, 'stats', stats(unit)),
    ...(unit.notes ? [section('Notes', unit.path, 'notes', el('p', {}, unit.notes))] : []),
    section('3D model', unit.path, 'model', link('Open model page', modelUrl(unit))));
  main.append(unitReference(unit));
}

export default async function renderDesign(page, raceId, unitId) {
  const data = await api('/api/content');
  if (!raceId) {
    heading(page ? 'Races' : 'Game Design', 'content/races/');
    if (!page) main.append(link('Races', '/design/races'));
    main.append(cards(data.races, raceUrl));
    return;
  }
  const race = data.races.find(item => item.id === raceId);
  if (!race) return missing();
  if (!unitId) return renderRace(data, race);
  const unit = data.units.find(item => item.race === raceId && item.id === unitId);
  if (unit) return renderUnit(unit, race);
  return missing();
}
