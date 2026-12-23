import { getRace, recordCard } from './races.js';
import { api } from '../api.js';
import { main, el, link, list, display, empty } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { emptyPage } from '../components/empty-page.js';
import { commentButton } from '../components/comments.js';
import { entitySection, entityColumns, recordFields, appearsIn, changesPanel } from '../components/entity.js';
import { modelPanel } from '../components/model-panel.js';
import { artPanel } from '../components/art-panel.js';
import { referencePanel } from '../components/reference-panel.js';
import { buildingUrl, raceUrl } from '../urls.js';
import { balanceSheetPanel } from '../components/balance-sheet.js';
import { findSheet, loadBalance } from '../balance-data.js';

function statRows(unit, stats, prefix = 'stats') {
  return Object.entries(stats).flatMap(([key, value]) => {
    const field = prefix + '.' + key;
    if (value && typeof value === 'object' && !Array.isArray(value)) return statRows(unit, value, field);
    return el('div', { class: 'stat', id: field }, el('dt', {}, field.slice(6)),
      el('dd', {}, display(value), ' ', commentButton(unit.path, field, unit.name + ' ' + field)));
  });
}

function production(unit, buildings) {
  function requirement(gate) {
    const buildingGate = /^(?!hero@)([a-z0-9-]+)@(\d+)$/.exec(gate);
    if (!buildingGate) return gate;
    const [, id] = buildingGate;
    const building = buildings.find(record => record.id === id && record.race === unit.race);
    if (!building && buildings.some(record => record.id === id && !record.race)) return gate + ' (shared)';
    return building ? link(gate, buildingUrl(building))
      : el('span', { class: 'task-error' }, gate + ' · Unknown building');
  }
  return el('div', {},
    el('p', {}, 'Tier ' + unit.derivedTier),
    el('p', {}, 'Produced by: ', unit.producedBy ? requirement(unit.producedBy) : 'No production building recorded.'),
    unit.requires?.length ? el('div', {}, el('p', {}, 'Requirements'), list(unit.requires.map(requirement))) : null,
    unit.buildTime == null ? null : el('p', {}, 'Build time: ' + unit.buildTime),
    unit.popCost == null ? null : el('p', {}, 'Population cost: ' + unit.popCost));
}

export default async function render({ race, unit: id }) {
  const data = await api('/api/content');
  const catalog = await getRace(race);
  const entry = catalog?.units.find(item => item.id === id);
  const unit = data.units.find(record => record.race === race && record.id === id);
  const owner = data.races.find(record => record.id === race);
  if (entry && !unit) {
    heading(entry.name);
    main.append(recordCard(catalog, 'units', entry), artPanel(race, id, entry.name), balanceSheetPanel(race, id));
    return;
  }
  if (!unit) {
    // Units known only from their balance sheet (no design file or catalog entry).
    const balance = await loadBalance().catch(() => null);
    const sheet = balance && findSheet(balance.units, race, id);
    if (sheet) {
      if (owner || catalog) main.append(link('Back to ' + (owner ?? catalog).name, raceUrl(owner ?? catalog)));
      heading(sheet.document.name, sheet.path);
      const card = catalog?.units.find(item => item.code === sheet.document.reference);
      main.append(card ? recordCard(catalog, 'units', card) : '', artPanel(race, id, sheet.document.name), balanceSheetPanel(race, id));
      return;
    }
  }
  if (!unit && owner) return missing(owner.name, raceUrl(owner));
  if (!unit) return emptyPage({ title: 'Unit', subject: 'unit data',
    path: 'content/races/' + race + '/units/' + id + '/unit.json', task: 'T018', reference: 'units' });
  heading(unit.name, unit.path, unit.draft);
  if (entry) main.append(recordCard(catalog, 'units', entry));
  main.append(modelPanel(unit), artPanel(race, id, unit.name));
  if (owner) main.prepend(link('Back to ' + owner.name, raceUrl(owner)));
  const buildings = data.buildings.filter(record => record.race === race || owner?.sharedBuildings?.includes(record.id));
  const stats = statRows(unit, unit.stats ?? {});
  main.append(entityColumns([
    ...recordFields(unit, { description: 'Description', role: 'Role' }),
    entitySection(unit, 'Stats', 'stats', stats.length ? el('dl', {}, stats) : null),
    balanceSheetPanel(race, id),
    ...recordFields(unit, { tags: 'Tags', bonuses: 'Bonuses', cost: 'Cost' }),
    entitySection(unit, 'Production', 'producedBy', production(unit, buildings)),
    ...recordFields(unit, { abilities: 'Abilities', upgrades: 'Upgrades', veterancy: 'Veterancy', notes: 'Notes' }),
    entitySection(unit, 'Effective against', null, empty('Combat matchups are planned in T023.')),
    appearsIn(unit, data.worlds, data.maps),
  ], [
    el('section', { class: 'panel', 'aria-label': 'Comments' }, el('h2', {}, 'Comments'),
      commentButton(unit.path, null, unit.name + ' comments')),
    referencePanel(unit, 'units'),
    entitySection(unit, 'Design notes', null, list([link('Units and combat', '/guide/units-combat')])),
    changesPanel(unit),
  ]));
}
