import { api } from '../api.js';
import { button, display, el, empty, link, list, main } from '../dom.js';
import { asyncPanel } from '../components/panel.js';
import { commentButton } from '../components/comments.js';
import { entityColumns, entitySection, recordFields } from '../components/entity.js';
import { emptyPage } from '../components/empty-page.js';
import { heading, missing } from '../components/page.js';

function referencePanel(building) {
  return asyncPanel('WBC2 reference', null, async () => {
    const { rows, keys, missing, warning } = await api('/api/reference/buildings');
    if (warning) return empty(warning);
    if (missing) return empty('WBC2 building data is unavailable. Check HUB_REFERENCE_DIR.');
    const matches = rows.map((row, index) => ({ row, key: keys[index] }))
      .filter(({ row, key }) => key && (row.name?.toLowerCase() === building.name.toLowerCase() ||
        (row.upgrade_chain && rows.some(base => base.name?.toLowerCase() === building.name.toLowerCase() &&
          base.code === row.code?.slice(0, -1) + '0'))))
      .sort((a, b) => (a.row.level ?? 0) - (b.row.level ?? 0));
    const recordLink = ({ row, key }) => link(
      row.name + (row.level == null ? '' : ' · Level ' + row.level) + ' · ' + row.code,
      '/reference/buildings/' + encodeURIComponent(key));
    if (matches.length) return list(matches.map(recordLink));
    const select = el('select', { 'aria-label': 'WBC2 building code' },
      el('option', { value: '' }, 'Select a building code'),
      rows.map((row, index) => el('option', { value: keys[index] ?? '' }, row.name + ' · ' + row.code)));
    const result = el('div');
    select.addEventListener('change', () => {
      const index = keys.indexOf(select.value);
      result.replaceChildren(...(index < 0 ? [] : [recordLink({ row: rows[index], key: keys[index] })]));
    });
    return el('div', {}, select, result, link('Browse WBC2 buildings', '/reference/buildings'));
  }, 'Could not load WBC2 building data.');
}

function levelModel(building, level, field, panel) {
  if (!level.model) return entitySection(building, 'Model', field, empty('No model recorded for this level.'));
  return asyncPanel('Model', commentButton(building.path, field, building.name + ' ' + field), async () => {
    const { loadModel, modelDetails, mountModel } = await import('../viewer.js');
    const loaded = await loadModel(building.path.replace(/building\.json$/, '') + level.model);
    const { clips } = modelDetails(loaded);
    const result = el('div');
    const controls = el('div', { class: 'actions' });
    const view = el('div', { class: 'viewer' });
    result.append(controls, view, el('p', { id: 'model-orbit-help' }, 'Focus the model and use the arrow keys to orbit.'),
      clips.length ? list(clips.map(clip => 'Found clip: ' + clip)) : empty('No animation clips found in the model.'));
    if (!panel.isConnected) return result;
    const viewer = mountModel(view, loaded);
    if (!viewer) return empty('WebGL unavailable.');
    controls.append(...['Front', 'Side', '3/4', 'Top'].map(name => button(name, () => viewer.preset(name))));
    return result;
  }, 'Could not load the model.', { startLabel: 'View model' });
}

function levelRequirements(building, level, field, race) {
  if (!Array.isArray(level.requires) || !level.requires.length) {
    return entitySection(building, 'Requirements', field, null);
  }
  const url = '/races/' + race + '/tech-tree';
  const panel = asyncPanel('Requirements', commentButton(building.path, field, building.name + ' ' + field), async () => {
    const { nodes } = await api('/api/tech-tree?race=' + encodeURIComponent(race));
    const byId = new Map(nodes.map(node => [node.id, node]));
    return list(level.requires.map(requirement => {
      const node = byId.get(requirement);
      return node ? link(node.label, node.href ?? url + '#tech-node-' + node.id)
        : el('span', { class: 'task-error' }, 'Unresolved requirement: ' + requirement);
    }));
  }, 'Could not load requirements.');
  panel.id = field;
  return panel;
}

function levelSelector(building, data, race) {
  const levels = (Array.isArray(building.levels) ? building.levels : [])
    .map((level, index) => ({ level, index }))
    .filter(({ level }) => Number.isSafeInteger(level?.level) && level.level > 0)
    .sort((a, b) => a.level.level - b.level.level);
  if (!levels.length) return empty('No levels recorded in ' + building.path + '.');
  const tablist = el('div', { class: 'actions', role: 'tablist', 'aria-label': 'Building levels' });
  const container = el('div', {}, tablist);
  let currentPanel;
  const tabs = levels.map(({ level }, position) => button('Level ' + level.level, () => select(position), {
    role: 'tab', id: 'building-tab-' + position, 'aria-controls': 'building-level-' + position,
  }));
  tablist.append(...tabs);
  function select(position) {
    if (tabs[position].getAttribute('aria-selected') === 'true') return;
    tabs.forEach((tab, index) => {
      tab.setAttribute('aria-selected', String(index === position));
      tab.tabIndex = index === position ? 0 : -1;
    });
    const { level, index } = levels[position];
    const prefix = 'levels.' + index + '.';
    const panel = el('div', { role: 'tabpanel', id: 'building-level-' + position,
      'aria-labelledby': tabs[position].id, tabindex: '0' });
    const costs = Object.entries(level.cost ?? {});
    const gate = building.id + '@' + level.level;
    const unlocked = data.units.filter(unit => unit.race === race &&
      (unit.producedBy === gate || (Array.isArray(unit.requires) && unit.requires.includes(gate))));
    const clips = Array.isArray(level.animations) ? level.animations.map(clip => typeof clip === 'string' ? clip : clip?.name).filter(Boolean) : [];
    panel.append(levelModel(building, level, prefix + 'model', panel),
      entitySection(building, 'Animations', prefix + 'animations', clips.length ? list(clips) : null),
      entitySection(building, 'Cost', prefix + 'cost', costs.length ? el('dl', {}, costs.map(([resource, amount]) => {
        const field = prefix + 'cost.' + resource;
        return el('div', { class: 'stat', id: field }, el('dt', {}, resource), el('dd', {}, display(amount)),
          commentButton(building.path, field, building.name + ' ' + field));
      })) : null),
      levelRequirements(building, level, prefix + 'requires', race),
      ...Object.entries({ buildTime: 'Build time', hits: 'Hits', armor: 'Armor', research: 'Research' })
        .map(([field, title]) => entitySection(building, title, prefix + field,
          level[field] == null ? null : display(level[field]))),
      entitySection(building, 'Units unlocked', null, unlocked.length ? list(unlocked.map(unit =>
        link(unit.name, '/races/' + race + '/units/' + unit.id))) : null));
    if (currentPanel) currentPanel.replaceWith(panel);
    else container.append(panel);
    currentPanel = panel;
  }
  tabs.forEach((tab, index) => tab.addEventListener('keydown', event => {
    const positions = { ArrowLeft: (index + tabs.length - 1) % tabs.length,
      ArrowRight: (index + 1) % tabs.length, Home: 0, End: tabs.length - 1 };
    if (!Object.hasOwn(positions, event.key)) return;
    event.preventDefault();
    select(positions[event.key]);
    tabs[positions[event.key]].focus();
  }));
  const fieldLevel = /^#levels\.(\d+)\./.exec(location.hash);
  const requested = new URLSearchParams(location.search).get('level');
  const selected = levels.findIndex(({ index, level }) =>
    fieldLevel ? String(index) === fieldLevel[1] : String(level.level) === requested);
  select(Math.max(0, selected));
  return container;
}

export default async function render({ race, building: id }) {
  const data = await api('/api/content');
  const owner = data.races.find(record => record.id === race);
  const building = data.buildings.find(record => record.race === race && record.id === id) ??
    (owner?.sharedBuildings?.includes(id) && data.buildings.find(record => !record.race && record.id === id));
  if (!owner && data.races.length) return missing('Races', '/races');
  if (!building) return emptyPage({ title: 'Building', subject: 'building data',
    path: 'content/races/' + race + '/buildings/' + id + '/building.json', task: 'T019', reference: 'buildings' });
  heading(building.name, building.path, building.draft);
  if (!building.race) main.append(el('p', {}, 'Shared'));
  main.append(link('Race tech tree', '/races/' + race + '/tech-tree'));
  main.append(entityColumns([
    levelSelector(building, data, race),
    ...recordFields(building, { description: 'Description', kind: 'Kind', footprint: 'Footprint' }),
  ], [
    el('section', { class: 'panel', 'aria-label': 'Comments' }, el('h2', {}, 'Comments'),
      commentButton(building.path, null, building.name + ' comments')),
    referencePanel(building),
    entitySection(building, 'Design notes', null, link('Buildings and tech tree', '/guide/buildings-tech-tree')),
  ]));
}
