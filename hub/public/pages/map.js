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

export default async function render({ world, map: id }) {
  const data = await api('/api/content');
  const owner = data.worlds.find(item => item.id === world && item.path === 'world/world.json');
  const map = (!world || owner) && data.maps.find(item => item.id === id);
  if (!map) return emptyPage({ title: 'Map', subject: 'map data', path: 'content/world/maps/' + id + '/map.json',
    task: 'T021' });

  heading(map.name, map.path, map.draft);
  const preview = el('img', { class: 'model-thumbnail', alt: map.name + ' preview',
    src: '/world-assets/world/maps/' + id + '/preview.png' });
  preview.addEventListener('error', () => preview.replaceWith(empty('No preview in content/world/maps/' + id + '/preview.png.')));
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
