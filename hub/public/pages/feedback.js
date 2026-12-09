import { api } from '../api.js';
import { el, empty, link, main } from '../dom.js';
import { heading } from '../components/page.js';
import { asyncPanel } from '../components/panel.js';

function destination(path) {
  const unit = /^races\/([a-z0-9-]+)\/units\/([a-z0-9-]+)\/unit\.json$/.exec(path);
  if (unit) return '/races/' + unit[1] + '/units/' + unit[2];
  const race = /^races\/([a-z0-9-]+)\/race\.json$/.exec(path);
  if (race) return '/races/' + race[1];
  const building = /^races\/([a-z0-9-]+)\/buildings\/([a-z0-9-]+)\/building\.json$/.exec(path);
  if (building) return '/races/' + building[1] + '/buildings/' + building[2];
  const hero = /^races\/([a-z0-9-]+)\/hero\.json$/.exec(path);
  if (hero) return '/races/' + hero[1] + '/hero';
  const guide = /^knowledge\/([a-z0-9-]+)\.md$/.exec(path);
  if (guide) return '/guide/' + guide[1];
  const map = /^world\/maps\/([a-z0-9-]+)\/map\.json$/.exec(path);
  if (map) return '/world/maps/' + map[1];
  if (path === 'world/world.json') return '/world';
  if (path === 'content/') return '/';
  if (path === 'content/races/') return '/races';
  if (path === 'content/world/') return '/world';
  if (path === 'reverse-engineering/extracted/') return '/reference';
  const reference = /^reverse-engineering\/extracted\/([a-z-]+)\.json(?:#([A-Za-z0-9-]+(?:\/[a-z0-9-]+)?))?$/.exec(path);
  if (reference) {
    const [, file, key] = reference;
    const dataset = { 'units-merged': 'units', 'manual-units': 'manual' }[file] ?? file;
    return '/reference/' + dataset + (key ? '/' + key : '');
  }
  return null;
}

function commentRow(comment, names) {
  const path = comment.target?.path ?? '';
  const field = comment.target?.field;
  const url = destination(path);
  const name = names.get(path) ?? (path || 'Unknown entity');
  const date = new Date(comment.createdAt);
  return el('tr', {},
    el('th', { scope: 'row' }, !comment.orphaned && url
      ? link(name, url + (field ? '#' + encodeURIComponent(field) : '')) : name),
    el('td', {}, field ?? 'Whole entity'),
    el('td', {}, comment.status,
      comment.orphaned ? el('p', {}, 'Orphaned') : null,
      comment.nextUpdate ? el('p', {}, 'Next Update') : null),
    el('td', {}, el('time', { datetime: comment.createdAt }, Number.isNaN(+date) ? 'Unknown date' : date.toLocaleDateString())),
    el('td', {}, el('div', {}, comment.text),
      comment.suggestion ? el('p', {}, 'Suggested change: ' + comment.suggestion) : null));
}

export default function render() {
  heading('Feedback inbox', 'content/');
  main.append(asyncPanel('Comments', null, async () => {
    const [comments, data] = await Promise.all([api('/api/feedback?inbox=1'), api('/api/content')]);
    const names = new Map(Object.values(data).flat().map(record => [record.path, record.name]));
    const filter = el('select', { 'aria-label': 'Comment status' },
      ...[['', 'All comments'], ['pending', 'Pending'], ['done', 'Done'], ['orphaned', 'Orphaned']]
        .map(([value, label]) => el('option', { value }, label)));
    filter.value = new URLSearchParams(location.search).get('status') ?? '';
    const search = el('input', { type: 'search', 'aria-label': 'Filter comments' });
    const results = el('div', { 'aria-live': 'polite' });
    function show() {
      const query = search.value.trim().toLowerCase();
      const rows = comments.filter(comment => {
        const { path, field } = comment.target ?? {};
        return (!filter.value || (filter.value === 'orphaned' ? comment.orphaned : filter.value === comment.status)) &&
          [names.get(path), path, field, comment.text].some(value => value?.toLowerCase().includes(query));
      });
      results.replaceChildren(rows.length ? el('div', { class: 'table-wrap inbox-table' },
        el('table', { 'aria-label': 'Feedback comments' },
          el('thead', {}, el('tr', {}, ['Entity', 'Field', 'Status', 'Date', 'Comment']
            .map(label => el('th', { scope: 'col' }, label)))),
          el('tbody', {}, rows.map(comment => commentRow(comment, names))))) : empty('No matching comments.'));
    }
    filter.addEventListener('change', show);
    search.addEventListener('input', show);
    show();
    return el('div', {}, el('div', { class: 'actions' }, el('label', {}, 'Comment status ', filter), search), results);
  }, 'Could not load feedback.'));
}
