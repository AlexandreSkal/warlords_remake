import { api } from '../api.js';
import { main, el, link, list, empty, cards, display } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { section } from '../components/panel.js';
import { commentButton } from '../components/comments.js';

function regionList(world, maps) {
  return el('ul', { 'aria-label': 'Regions' }, world.regions.map((region, index) => {
    const map = maps.find(item => item.id === region.map);
    const field = 'regions.' + index;
    const title = map ? region.name : region.name + ' (no map)';
    return el('li', {},
      el('div', { class: 'section-heading' },
        el('h3', {}, title), commentButton(world.path, field, title)),
      el('section', {},
        el('div', { class: 'section-heading' },
          el('h4', {}, 'Description'), commentButton(world.path, field + '.description', 'Description')),
        el('p', {}, region.description)),
      map && el('div', { class: 'section-heading' },
        el('p', {}, map.name), commentButton(world.path, field + '.map', 'Map')));
  }));
}

export async function renderLevels(page) {
  const data = await api('/api/content');
  if (!page) {
    heading('Level Design', 'content/world/');
    main.append(cards(data.worlds, world => '/levels/' + world.id));
    return;
  }
  const world = data.worlds.find(item => item.id === page || item.regions?.some(region => region.id === page));
  if (!world) return missing();
  main.append(link('All worlds', '/levels'));
  heading(world.name, world.path, world.draft);
  main.append(section('Description', world.path, 'description', el('p', {}, world.description)),
    world.regions ? section('Regions', world.path, 'regions', regionList(world, data.maps))
      : section('Maps', world.path, 'maps', world.maps?.length ? list(world.maps.map(display)) : empty('No maps yet.')));
}
