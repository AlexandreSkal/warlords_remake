import { api } from '../api.js';
import { el, empty, link, list, main } from '../dom.js';
import { entitySection, recordFields } from '../components/entity.js';
import { asyncPanel } from '../components/panel.js';
import { commentButton } from '../components/comments.js';
import { heading } from '../components/page.js';
import { emptyPage } from '../components/empty-page.js';

function placements(map, records, kind, label, field) {
  return asyncPanel(label, map[field] && commentButton(map.path, field, map.name + ' ' + label.toLowerCase()), async () => {
    if (!map[field]?.length) return empty('No ' + label.toLowerCase() + ' placed.');
    const { [kind]: catalog } = await records();
    return list(map[field].map(placement => {
      const id = typeof placement === 'string' ? placement : placement.id;
      const record = catalog.find(item => item.id === id);
      const position = Number.isFinite(placement.x) && Number.isFinite(placement.y)
        ? ' (' + placement.x + ', ' + placement.y + ')' : '';
      return [record ? link(record.name, '/world/neutral/' + kind + '/' + id) : 'Unknown neutral: ' + id, position];
    }));
  }, 'Could not load ' + label.toLowerCase() + '.');
}

const at = ({ x, y }) => x + ' m, ' + y + ' m';

// A map of the Unreal game (T715).
function gameMap(map, picture) {
  const { size, starts, mines } = map;
  const total = mines && Object.values(mines).reduce((sum, count) => sum + count, 0);
  main.append(el('p', {}, map.about),
    el('div', { class: 'map-pictures' }, (map.pictures ?? []).map(({ file, text }) => el('figure', {},
      el('a', { href: '/world-assets/world/maps/' + map.id + '/' + file, target: '_blank' }, picture(file, map.name + ': ' + text)),
      el('figcaption', {}, text)))),
    el('dl', {}, [
      ['In the game', 'Start menu, key M until "' + map.name + '" (' + map.level + ')'],
      ['Size', size.width + ' × ' + size.height + ' m'],
      ['Grounds', map.grounds?.join(', ')],
      ['Players', map.playerSlots],
      ['Starts, from the middle', starts?.map(at).join(' and ')],
      ['Mines', mines && total + ': ' + Object.entries(mines).map(([kind, count]) => count + ' ' + kind).join(', ')],
    ].filter(([, value]) => value).flatMap(([title, value]) => [el('dt', {}, title), el('dd', {}, String(value))])),
    link('All maps', '/world'));
}

export default async function render({ world, map: id }) {
  const data = await api('/api/content');
  const owner = data.worlds.find(item => item.id === world && item.path === 'world/world.json');
  const map = (!world || owner) && data.maps.find(item => item.id === id);
  if (!map) return emptyPage({ title: 'Map', subject: 'map data', path: 'content/world/maps/' + id + '/map.json',
    task: 'T021' });

  heading(map.name, map.path, map.draft);
  const folder = '/world-assets/world/maps/' + id + '/';
  const picture = (file, alt) => {
    const image = el('img', { class: 'model-thumbnail', alt, src: folder + file });
    image.addEventListener('error', () => image.replaceWith(empty('No picture in content/world/maps/' + id + '/' + file + '.')));
    return image;
  };
  if (map.level) return gameMap(map, picture);
  const preview = picture('preview.png', map.name + ' preview');
  let catalog;
  const neutrals = () => catalog ??= api('/api/world/neutrals').catch(error => {
    catalog = undefined;
    throw error;
  });
  main.append(entitySection(map, 'Preview', null, preview),
    ...recordFields(map, { size: 'Size', playerSlots: 'Player slots', starts: 'Starts', mode: 'Mode' }),
    entitySection(map, 'Races present', 'races', map.races?.length ? list(map.races.map(id => {
      const race = data.races.find(item => item.id === id);
      return race ? link(race.name, '/races/' + id) : 'Unknown race: ' + id;
    })) : null),
    placements(map, neutrals, 'objects', 'Neutral objects', 'neutralObjects'),
    placements(map, neutrals, 'units', 'Neutral units', 'neutralUnits'));
}
