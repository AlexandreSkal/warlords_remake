import { el, empty, link, list, display } from '../dom.js';
import { api } from '../api.js';
import { asyncPanel, section } from './panel.js';

export function entitySection(record, title, field, content) {
  const panel = section(title, record.path, field, content ?? empty('No ' + title.toLowerCase() + ' recorded in ' + record.path + '.'));
  panel.setAttribute('aria-label', title);
  if (field && /^[a-z0-9.]+$/i.test(field)) panel.id = field;
  return panel;
}

export function recordFields(record, fields) {
  return Object.entries(fields).map(([field, title]) => entitySection(record, title, field,
    record[field] == null ? null : display(record[field])));
}

export function appearsIn(record, worlds, maps) {
  const id = record.race ?? record.id;
  const knownMaps = new Set();
  const regions = worlds.flatMap(world => (world.regions ?? [])
    .filter(region => region.homeRace === id)
    .map(region => {
      if (!region.map) return region.name;
      knownMaps.add(region.map);
      return link(region.name, '/world/maps/' + region.map);
    }));
  for (const map of maps.filter(map => map.races?.includes(id) && !knownMaps.has(map.id))) {
    regions.push(link(map.name, '/world/maps/' + map.id));
  }
  return entitySection(record, 'Appears in', null, regions.length ? list(regions) : empty('No home regions recorded.'));
}

export function entityColumns(main, aside) {
  return el('div', { class: 'entity-columns' }, el('div', {}, main),
    el('aside', { 'aria-label': 'Entity details' }, aside));
}

export function changesPanel(record) {
  return asyncPanel('Changes', null, async () => {
    const changes = await api('/api/changes?path=' + encodeURIComponent(record.path));
    return changes.length ? list(changes.map(({ date, message }) =>
      [el('time', { datetime: date }, new Date(date).toLocaleDateString()), ' · ' + message]))
      : empty('No recorded changes.');
  }, 'Could not load changes.');
}
