import { api } from '../api.js';
import { display, el, empty, link, main } from '../dom.js';
import { designNotes } from '../components/design-notes.js';
import { entityColumns } from '../components/entity.js';
import { asyncPanel } from '../components/panel.js';
import { mechanicItems, mechanics as systems } from './mechanics.js';

const fields = {
  combat: {
    damageTypes: 'Damage types', armorModel: 'Armor model', armorCurve: 'Armor curve',
    minDamage: 'Minimum damage', hitChance: 'Hit chance', tagBonuses: 'Tag bonuses',
  },
  economy: { resources: 'Resources', roles: 'Roles', mineRules: 'Mine rules', incomePerMinute: 'Income per minute' },
  progression: { levelCap: 'Level cap', xpCurve: 'XP curve', deathRule: 'Death rule' },
};

const primaryArticles = {
  combat: 'units-combat',
  economy: 'economy-resources',
  progression: 'heroes-progression',
};

function xpChart(points) {
  const max = Math.max(1, ...points.map(point => point.xp));
  return el('section', { 'aria-label': 'XP thresholds' }, el('h3', {}, 'XP thresholds'),
    points.length ? el('ul', {}, points.map(({ level, xp }) => el('li', {},
      el('span', {}, 'Level ' + level + ' · ' + xp + ' XP '),
      el('meter', { min: 0, max, value: xp, 'aria-label': 'Level ' + level + ' XP' }))))
      : empty('No XP thresholds recorded.'));
}

function systemRules(id) {
  return asyncPanel('Rules', null, async () => {
    const { record, xpPoints } = await api('/api/systems/' + id);
    if (!record) return el('div', {},
      empty('No system rules yet.'),
      el('p', {}, 'Content source ', el('code', {}, 'content/systems/' + id + '.json'), '.'),
      el('p', {}, 'Schema fields ', el('code', {}, Object.keys(fields[id]).join(', ')), '.'),
      el('p', {}, 'See ', link('T022', '/production/tasks/T022'), '.'));
    const labels = Object.entries(fields[id]);
    const extraFields = Object.keys(record)
      .filter(field => !Object.hasOwn(fields[id], field) && !['name', 'draft'].includes(field))
      .map(field => [field, field.replace(/[A-Z]/g, letter => ' ' + letter.toLowerCase())]);
    return el('div', {}, [...labels, ...extraFields].map(([field, label]) =>
      el('section', { 'aria-label': label },
        el('h3', {}, label), record[field] == null ? empty('No value recorded.') : display(record[field]))),
    id === 'progression' ? xpChart(xpPoints) : null);
  }, 'Could not load system rules.');
}

function referencePanel(id) {
  if (id === 'combat') return asyncPanel('WBC2 reference', null, async () => {
    const { record } = await api('/api/systems/combat-reference');
    return record ? display(record) : empty('WBC2 combat.json is unavailable in the reference directory.');
  }, 'Could not load WBC2 combat data.');
  const [label, dataset] = id === 'economy' ? ['WBC2 buildings', 'buildings'] : ['WBC2 hero classes', 'hero-classes'];
  return el('section', { class: 'panel', 'aria-label': 'WBC2 reference' },
    el('h2', {}, 'WBC2 reference'), link(label, '/reference/' + dataset));
}

// The rule types of this category from the mechanics catalog.
function catalogPanel(id) {
  return asyncPanel('Catalog', null, async () => {
    const { mechanics } = await api('/api/balance');
    const items = mechanics.map(entry => entry.document).filter(mechanic => mechanic.category === id)
      .sort((a, b) => a.name.localeCompare(b.name));
    return items.length ? mechanicItems(items) : empty('No rule types in this category yet.');
  }, 'Could not load the mechanics catalog.');
}

export default function render({ system: id }) {
  const { name } = systems.find(system => system.id === id);
  document.title = name + ' · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, name),
    entityColumns([systemRules(id), catalogPanel(id)], [referencePanel(id), designNotes('/mechanics/' + id, primaryArticles[id])]));
}
