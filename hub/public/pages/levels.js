import { api } from '../api.js';
import { main, el, link, list, empty, cards, display } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { section } from '../components/panel.js';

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
  const maps = world.regions ? world.regions.map(region =>
    data.maps.find(map => map.id === region.map)?.name ?? region.name) : world.maps;
  main.append(section('Description', world.path, 'description', el('p', {}, world.description)),
    section('Maps', world.path, world.regions ? 'regions' : 'maps', maps?.length ? list(maps.map(display)) : empty('No maps yet.')));
}
