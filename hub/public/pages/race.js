import { getRace, hasDesign, catalogGrid, destinations, regenerate } from './races.js';
import { api } from '../api.js';
import { main, el, cards, link, empty, list, display } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { entitySection, entityColumns, appearsIn, changesPanel } from '../components/entity.js';
import { commentButton } from '../components/comments.js';
import { buildingUrl, raceUrl, unitUrl } from '../urls.js';
import { raceStyleLink, raceStylePanel } from '../components/race-style.js';
import { allStyles, stylePicker } from '../components/style-picker.js';
import { chosenStyle, inStyle } from '../building-styles.js';
import { artUrl, lightPicture } from '../art-data.js';
import { panelsLink } from '../components/screen-options.js';
import { catalogUnit } from '../art-compare.js';
import { racePanel } from '../components/race-run.js';
import { referencePanel } from '../components/reference-panel.js';

// The buildings of a race with our art of each one in the chosen style (T369).
async function styledGrid(catalog) {
  const styles = await allStyles().catch(() => ({}));
  const own = styles[catalog.id];
  if (!own) return catalogGrid(catalog, 'buildings');
  const arts = (await api('/api/art')).filter(art => art.race === catalog.id && art.kind === 'building');
  const grid = el('div');
  function draw(style) {
    const shown = inStyle(arts, styles, style);
    grid.replaceChildren(catalogGrid(catalog, 'buildings', record => {
      const found = shown.filter(art => catalogUnit({ races: [catalog] }, art) === record);
      return el('div', { class: 'building-art' }, found.length ? found.map(art => el('a', { href: artUrl(art.race, art.unit) },
        art.cover ? el('img', { src: art.cover, ...lightPicture(art.cover, art.coverHash, '18rem'), alt: '', loading: 'lazy' }) : null,
        'Our art · ' + art.styleName))
        : el('span', { class: 'muted' }, style ? 'No art in this style yet.' : 'No art yet.'));
    }));
  }
  const asked = chosenStyle();
  const first = own.some(style => style.id === asked) ? asked : '';
  draw(first);
  return el('div', {}, stylePicker(own, first, draw, { all: true }), grid);
}

export default async function render({ race: id, category }) {
  const data = await api('/api/content');
  const panels = category ? null : panelsLink(await api('/api/art').catch(() => []), id);
  const race = data.races.find(record => record.id === id);
  const catalog = await getRace(id);
  if (category || !race || (catalog && !hasDesign(data, id))) {
    const { races } = await api('/api/navigation');
    const record = races.find(item => item.id === id);
    if (!record) return missing('Races', '/races');
    heading(category ? category[0].toUpperCase() + category.slice(1) : record.name);
    if (!catalog) main.append(regenerate());
    else main.append(category === 'buildings' ? await styledGrid(catalog) : category ? catalogGrid(catalog, category) : destinations(record));
    const style = await raceStylePanel(id);
    if (style && category === 'units') main.querySelector('h1').after(el('p', {}, raceStyleLink(id)));
    else if (style && !category) main.append(style);
    if (!category) main.append(panels ?? '');
    if (!category && catalog && id !== 'common') main.append(racePanel(id, record.name));
    if (!category && race) main.append(el('details', { class: 'panel race-design' },
      el('summary', {}, 'Design draft'), designRecord(race, data)));
    return;
  }
  heading(race.name, race.path, race.draft);
  main.append(catalog ? destinations(race) : '', catalog && id !== 'common' ? racePanel(id, race.name) : '', designRecord(race, data, [await raceStylePanel(id), panels]));
}

function designRecord(race, data, art = []) {
  const { id } = race;
  const hero = data.raceHeroes.find(record => record.race === id);
  const tiers = new Map();
  for (const unit of data.units.filter(record => record.race === id)) {
    const tier = unit.derivedTier;
    if (!tiers.has(tier)) tiers.set(tier, []);
    tiers.get(tier).push(unit);
  }
  const roster = [...tiers].sort(([a], [b]) => a - b).map(([tier, units]) =>
    el('div', {}, el('h3', {}, 'Tier ' + tier), cards(units, unitUrl)));
  const buildings = data.buildings.filter(building => building.race === id || race.sharedBuildings?.includes(building.id));
  const buildingsList = buildings.map(building => building.race
    ? link(building.name, buildingUrl(building))
    : building.name + ' (shared)');
  return entityColumns([
    entitySection(race, 'Identity', 'description', el('div', {},
      el('p', {}, race.description || 'No description recorded.'),
      race.playstyle ? el('p', {}, race.playstyle) : null,
      race.heroClasses?.length ? el('div', {}, el('h3', {}, 'Hero classes'),
        list(race.heroClasses.map(hero => link(hero, '/heroes/classes/' + hero)))) : null,
      race.schools?.length ? el('div', {}, el('h3', {}, 'Magic schools'),
        list(race.schools.map(school => link(school, '/magic/' + school)))) : null)),
    ...art,
    entitySection(race, 'Economy', 'resources', race.resources ? display(race.resources) : null),
    entitySection(race, 'Roster', 'units', roster.length ? el('div', {}, roster) : null),
    entitySection(race, 'Buildings', null, buildingsList.length ? list(buildingsList) : null),
    entitySection(race, 'Race hero', null, hero
      ? cards([hero], () => raceUrl(race) + '/hero')
      : empty('No race hero in content/races/' + id + '/hero.json. See T020.')),
    appearsIn(race, data.worlds, data.maps),
    entitySection(race, 'Counter coverage', null, empty('Combat matchups are planned in T023.')),
  ], [
    el('section', { class: 'panel', 'aria-label': 'Comments' }, el('h2', {}, 'Comments'),
      commentButton(race.path, null, race.name + ' comments')),
    referencePanel(race, 'hero-races'),
    entitySection(race, 'Design notes', null, list([link('Faction asymmetry', '/guide/factions-asymmetry')])),
    changesPanel(race),
  ]);
}
