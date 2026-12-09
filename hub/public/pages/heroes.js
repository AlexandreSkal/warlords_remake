import { api } from '../api.js';
import { display, el, link, list, main } from '../dom.js';
import { emptyPage } from '../components/empty-page.js';
import { entityColumns } from '../components/entity.js';
import { asyncPanel } from '../components/panel.js';

export const heroCatalog = () => api('/api/hero-magic/heroes');

export function panel(title, content, id) {
  return el('section', { class: 'panel', 'aria-label': title, ...(id && { id }) },
    el('h2', {}, title), content);
}

export function pageTitle(title, draft) {
  document.title = title + ' · Warlords Hub';
  main.append(el('h1', { class: 'page-heading' }, title));
  if (draft) main.append(el('p', { class: 'draft' }, 'Draft'));
}

export function missingContent(path, reference) {
  return el('div', {}, el('p', {}, 'Add ', el('code', {}, 'content/' + path), '.'),
    el('p', {}, 'Planned in ', link('T020', '/production/tasks/T020'), '.'),
    link('WBC2 reference', '/reference/' + reference));
}

export function fields(record, labels) {
  return Object.entries(labels).flatMap(([key, title]) =>
    record[key] == null ? [] : [panel(title, typeof record[key] === 'boolean'
      ? (record[key] ? 'Yes' : 'No') : display(record[key]))]);
}

export function catalogList(title, id, records, url, path, reference) {
  return panel(title, records.length ? list(records.map(record => link(record.name, url + record.id)))
    : missingContent(path, reference), id);
}

export const heroGroups = [
  ['Professions', 'professions', 'heroes/professions/<profession>.json', 'hero-classes'],
  ['Classes', 'classes', 'heroes/classes/<class>/class.json', 'hero-classes'],
  ['Abilities', 'abilities', 'heroes/abilities/<ability>.json', 'hero-abilities'],
  ['Skills', 'skills', 'heroes/skills/<skill>.json', 'hero-skills'],
  ['Items', 'items', 'heroes/items/<item>/item.json', 'items'],
];

export function recordLinks(ids, records, url) {
  return list(ids.map(entry => {
    const id = typeof entry === 'string' ? entry : entry.id;
    const record = records.find(item => item.id === id);
    return [entry.level == null ? null : 'Level ' + entry.level + ' · ',
      record ? link(record.name, url + record.id)
        : el('span', { class: 'task-error' }, id + ' · Unresolved link')];
  }));
}

export function referencePanel(dataset) {
  return asyncPanel('Reference', null, async () => {
    const { missing } = await api('/api/reference/' + dataset);
    return el('div', {}, missing ? el('p', {}, 'WBC2 dataset unavailable.') : null,
      link('WBC2 reference', '/reference/' + dataset));
  }, 'Could not load WBC2 reference.');
}

export async function heroDetail(group, id, title, sections) {
  const data = await heroCatalog();
  const [, , pattern, reference] = heroGroups.find(([, key]) => key === group);
  const record = data[group].find(item => item.id === id);
  if (!record) return emptyPage({ title, subject: title.toLowerCase() + ' data',
    path: 'content/' + pattern.replace(/<[^>]+>/, id), task: 'T020', reference });
  pageTitle(record.name, record.draft);
  main.append(entityColumns(sections(record, data), [
    referencePanel(reference),
    panel('Design notes', link('Heroes and progression', '/guide/heroes-progression')),
  ]));
}

export const effectFields = {
  description: 'Description', effect: 'Effect', effectPerLevel: 'Effect per level',
  cost: 'Cost', owner: 'Owner', source: 'Source',
};

export default async function render() {
  const { rules, ...groups } = await heroCatalog();
  pageTitle('Heroes');
  main.append(...(rules ? fields(rules, { levelCap: 'Level cap', stats: 'Stats meaning', deathRule: 'Death rule' })
    : [panel('Progression rules', missingContent('systems/progression.json', 'hero-classes'))]));
  for (const [title, id, path, reference] of heroGroups) {
    main.append(catalogList(title, id, groups[id], '/heroes/' + id + '/', path, reference));
  }
}
