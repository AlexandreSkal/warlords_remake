import { api } from '../api.js';
import { cards, display, el, empty, link, main } from '../dom.js';
import { emptyPage } from '../components/empty-page.js';
import { modelPanel } from '../components/model-panel.js';
import { heading } from '../components/page.js';

const titles = { units: 'Neutral units', objects: 'Neutral objects' };
const base = '/world/neutral';

function details(title, fields) {
  const entries = Object.entries(fields ?? {});
  if (!entries.length) return null;
  return el('section', { class: 'panel', 'aria-label': title }, el('h2', {}, title),
    el('dl', {}, entries.map(([label, value]) => el('div', { class: 'stat' },
      el('dt', {}, label), el('dd', {}, display(value))))));
}

export default async function render({ kind, entity }) {
  const catalog = await api('/api/world/neutrals');
  const title = titles[kind] ?? 'Neutrals';
  const directory = kind ? 'neutral/' + kind + '/' : 'neutral/';
  const record = entity && catalog[kind].find(item => item.id === entity);
  if ((entity && !record) || (kind ? !catalog[kind].length : !catalog.units.length && !catalog.objects.length)) {
    return emptyPage({ title, subject: kind ? 'neutral ' + (entity ? 'record' : kind) : 'neutral units or objects',
      path: 'content/' + directory + (entity ? entity + '/' + entity + '.json' : ''),
      task: 'T021', reference: kind === 'objects' ? 'buildings' : 'units' });
  }
  if (record) {
    heading(record.name, null, record.draft);
    main.append(...[
      record.model && modelPanel(record, { directory: directory + entity + '/', comments: false }),
      details('Description', record.description && { Description: record.description }),
      details('Stats', record.stats),
      details('Income', record.income),
      details('Effect', record.effect == null ? null : { Effect: record.effect }),
    ].filter(Boolean));
    return;
  }
  heading(title, null);
  const kinds = kind ? [kind] : Object.keys(titles);
  main.append(...kinds.map(key => el('section', { class: 'panel', 'aria-label': titles[key] },
    el('h2', {}, kind ? 'Catalogue' : link(titles[key], base + '/' + key)),
    catalog[key].length ? cards(catalog[key], item => base + '/' + key + '/' + item.id)
      : empty('No ' + titles[key].toLowerCase() + ' yet.'))));
}
