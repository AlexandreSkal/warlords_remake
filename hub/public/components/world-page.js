import { api } from '../api.js';
import { main, el, link, list, empty, cards, display } from '../dom.js';
import { heading, missing } from './page.js';
import { section } from './panel.js';
import { commentButton } from './comments.js';
import { entitySection, recordFields } from './entity.js';
import { emptyPage } from './empty-page.js';
import { openTasks } from './map-tasks.js';

function regionList(world, data) {
  if (!world.regions.length) return empty('No regions yet.');
  return el('ul', { 'aria-label': 'Regions' }, world.regions.map((region, index) => {
    const field = 'regions.' + index;
    const title = region.map ? region.name : region.name + ' (no map)';
    return el('li', {},
      el('div', { class: 'section-heading' },
        el('h3', {}, link(title, regionHref(world, region))), commentButton(world.path, field, region.name)),
      regionDetails(world, region, index, data, 'h4'));
  }));
}

function regionHref(world, region) {
  return '/world/' + region.id + (region.id === world.id ? '?region=' + region.id : '');
}

function regionDetails(world, region, index, data, headingTag) {
  const map = data.maps.find(item => item.id === region.map);
  const race = data.races.find(item => item.id === region.homeRace);
  const field = 'regions.' + index;
  const benefit = region.benefit;
  return el('div', {},
    el('div', { class: 'section-heading' }, el(headingTag, {}, 'Description'),
      region.description != null ? commentButton(world.path, field + '.description', region.name + ' description') : null),
    el('p', {}, region.description ?? 'No description yet.'),
    el(headingTag, {}, 'Home race'),
    el('p', {}, race ? link(race.name, '/races/' + race.id) : region.homeRace ? 'Unknown race: ' + region.homeRace : 'None'),
    el(headingTag, {}, 'Adjacent regions'),
    region.adjacent?.length ? list(region.adjacent.map(id => {
      const neighbor = world.regions.find(item => item.id === id);
      return neighbor ? link(neighbor.name, regionHref(world, neighbor)) : 'Unknown region: ' + id;
    })) : empty('No adjacent regions.'),
    el(headingTag, {}, 'Benefit'),
    el('p', {}, benefit && benefit.kind !== 'none'
      ? benefit.kind[0].toUpperCase() + benefit.kind.slice(1) + ': ' + String(benefit.value) : 'None'),
    el('div', { class: 'section-heading' }, el(headingTag, {}, 'Battle map'),
      region.map ? commentButton(world.path, field + '.map', region.name + ' map') : null),
    el('p', {}, map ? link(map.name, '/world/maps/' + map.id)
      : region.map ? 'Unknown map: ' + region.map : 'No battle map yet.'));
}

function conquest(world, data) {
  main.append(entitySection(world, 'Victory', 'victory',
    el('p', {}, world.victory?.rule === 'control-all' ? 'Control every region.' : 'No victory rule recorded.')),
    entitySection(world, 'Regions', 'regions', regionList(world, data)));
}

export async function renderCampaign() {
  const data = await api('/api/content');
  const world = data.worlds.find(item => item.path === 'world/world.json');
  if (!world) return emptyPage({ title: 'World map', subject: 'world map data', path: 'content/world/world.json', task: 'T021' });
  heading('World map', world.path, world.draft);
  main.append(link(world.name, '/world/' + world.id));
  conquest({ ...world, regions: world.regions ?? [] }, data);
}

function mapCard(href, picture, name, ...lines) {
  return el('a', { class: 'card', href }, picture ? el('img', { src: picture, alt: '', loading: 'lazy' }) : null,
    el('strong', {}, name), lines.filter(Boolean).map(line => el('span', {}, line)));
}

// What there is today: the campaign, the maps of the game and the open tasks. Placeholders come last (T715).
async function renderMaps(data) {
  heading('Maps', 'content/world/');
  const campaign = await api('/api/world/provinces').catch(() => null);
  const maps = data.maps.filter(map => !map.draft)
    .sort((a, b) => (a.mode === 'Test') - (b.mode === 'Test'));
  const count = test => campaign.provinces.filter(test).length;
  const usual = campaign && maps.find(map => map.level === campaign.battlefield);
  const own = campaign && count(item => item.battlefield);
  main.append(el('section', { 'aria-label': 'Campaign' }, el('h2', {}, 'Campaign'),
    el('div', { class: 'cards map-list' },
      campaign ? mapCard('/world/provinces', '/world-assets/world/etheria/war/map.jpg', 'Provinces of Etheria',
        campaign.provinces.length + ' provinces · ' + count(item => item.capital) + ' capitals',
        usual && (own ? own + ' with a battlefield of their own, the others on ' : 'Every battle is fought on ') + usual.name,
        campaign.battlefield && 'In the game: start menu, key C') : null),
    list([link('Etheria (WBC2 campaign map)', '/world/etheria'), link('Neutrals', '/world/neutral')])),
  el('section', { 'aria-label': 'Maps of the game' }, el('h2', {}, 'Maps of the game'),
    maps.length ? el('div', { class: 'cards map-list' }, maps.map(map => mapCard('/world/maps/' + map.id,
      map.pictures?.length ? '/world-assets/world/maps/' + map.id + '/' + map.pictures[0].file : null, map.name,
      map.size && [map.size.width + ' × ' + map.size.height + ' m', map.playerSlots && map.playerSlots + ' players', map.mode === 'Test' && 'for tests']
        .filter(Boolean).join(' · '), map.grounds?.join(', ')))) : empty('No maps in content/world/maps/ yet.')),
  openTasks());
  const drafts = data.worlds.filter(world => world.path !== 'world/world.json');
  const draft = data.worlds.find(world => world.path === 'world/world.json');
  if (draft) main.append(el('section', { 'aria-label': 'Placeholders' }, el('h2', {}, 'Placeholders'),
    el('p', {}, 'Made before Etheria to try the pages; not in the game.'), list([link('World map', '/world/campaign'), link(draft.name, '/world/' + draft.id)])));
  if (drafts.length) main.append(cards(drafts, world => '/world/' + world.id));
}

export default async function renderWorld({ world: page }) {
  const data = await api('/api/content');
  if (!page) {
    return renderMaps(data);
  }
  const world = data.worlds.find(item => item.id === page || item.regions?.some(region => region.id === page));
  if (!world) return missing('World', '/world');
  const regionId = new URLSearchParams(location.search).get('region') ?? (page === world.id ? null : page);
  if (regionId) {
    const index = world.regions?.findIndex(region => region.id === regionId) ?? -1;
    if (index < 0) return missing('World map', '/world/campaign');
    const region = world.regions[index];
    heading(region.name, world.path, world.draft, 'regions.' + index);
    main.append(link('World map', '/world/campaign'), regionDetails(world, region, index, data, 'h2'));
    return;
  }
  heading(world.name, world.path, world.draft);
  main.append(...recordFields(world, { description: 'Description', setting: 'Setting', biome: 'Biome' }));
  if (world.path === 'world/world.json') {
    main.append(entitySection(world, 'Maps', 'maps', data.maps.length
      ? list(data.maps.map(map => link(map.name, '/world/maps/' + map.id))) : empty('No maps yet.')));
    conquest({ ...world, regions: world.regions ?? [] }, data);
  } else {
    main.append(section('Maps', world.path, 'maps', world.maps?.length ? list(world.maps.map(display)) : empty('No maps yet.')));
  }
}
