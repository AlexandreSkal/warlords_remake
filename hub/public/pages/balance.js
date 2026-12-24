// Balance: one sortable table of every unit sheet, filtered by race, with
// in-cell editing. Each change saves that unit's file with the sha256 it read.
import { emptyPage } from '../components/empty-page.js';
import { heading } from '../components/page.js';
import { button, el, link, main } from '../dom.js';
import { damageTypes } from '../editable.js';
import { loadBalance, reloadEntry, saveEntry } from '../balance-data.js';
import { unitUrl } from '../urls.js';

const label = id => id.split('-').map(word => word[0].toUpperCase() + word.slice(1)).join(' ');
const number = (path, name) => ({ path, name, type: 'number' });
const columns = [
  { name: 'Unit', type: 'text', value: document => document.name },
  { name: 'Race', type: 'text', value: document => document.race },
  number(['stats', 'hits'], 'Hits'),
  number(['stats', 'combat'], 'Combat'),
  number(['stats', 'damage'], 'Damage'),
  { path: ['damageType'], name: 'Damage type', type: 'enum', values: damageTypes },
  number(['stats', 'speed'], 'Speed'),
  number(['stats', 'range'], 'Range'),
  ...damageTypes.map(type => number(['armor', type], label(type) + ' armor')),
  ...['gold', 'metal', 'crystal', 'stone'].map(kind => number(['cost', kind], label(kind))),
  number(['stats', 'setupPoints'], 'Setup'),
  { name: 'Rules', type: 'number', value: document => document.rules?.length ?? 0 },
];

const read = (document, column) => column.value ? column.value(document)
  : column.path.reduce((node, key) => node?.[key], document);

function write(document, path, value) {
  const copy = structuredClone(document);
  let node = copy;
  for (const key of path.slice(0, -1)) node = node[key] ??= {};
  if (value === undefined) delete node[path.at(-1)];
  else node[path.at(-1)] = value;
  return copy;
}

export default async function render() {
  const data = await loadBalance();
  if (!data.units.length) {
    return emptyPage({ title: 'Balance', subject: 'unit balance sheets', path: 'content/balance/units/',
      task: 'T100', reference: 'units' });
  }
  heading('Balance', 'content/balance/units/');
  const status = el('p', { role: 'status', class: 'edit-status' });
  const races = [...new Set(data.units.flatMap(({ document }) => [document.race, ...(document.races ?? [])]))].sort();
  const query = new URLSearchParams(location.search);
  const filter = el('select', { id: 'balance-race', change: () => {
    const url = new URL(location.href);
    if (filter.value) url.searchParams.set('race', filter.value);
    else url.searchParams.delete('race');
    history.replaceState(history.state, '', url);
    apply();
  } }, el('option', { value: '' }, 'All races'), races.map(race => el('option', { value: race }, label(race))));
  filter.value = races.includes(query.get('race')) ? query.get('race') : '';

  let sort = { column: 0, descending: false };
  const rows = data.units.map(entry => ({ entry, row: null }));

  function cell(item, column) {
    const { document } = item.entry;
    const value = read(document, column);
    if (!column.path) {
      if (column.name === 'Unit') {
        return el('th', { scope: 'row' }, link(document.name, unitUrl(document)), ' ',
          el('a', { href: '/edit/balance/units/' + document.id, class: 'quiet-link', 'aria-label': 'Edit ' + document.name }, 'edit'));
      }
      return el('td', {}, column.name === 'Race' ? label(String(value)) : String(value));
    }
    const name = document.name + ' ' + column.name.toLowerCase();
    const attrs = { 'aria-label': name, 'data-field': column.path.join('.'), change: event => save(item, column, event.target) };
    const input = column.type === 'enum'
      ? el('select', attrs, column.values.map(option => el('option', { value: option }, option)))
      : el('input', { ...attrs, type: 'number', min: '0', step: 'any', inputmode: 'decimal' });
    input.value = value ?? '';
    return el('td', {}, input);
  }

  function renderRow(item) {
    const row = el('tr', { 'data-id': item.entry.document.id }, columns.map(column => cell(item, column)));
    item.row?.replaceWith(row);
    item.row = row;
    return row;
  }

  async function save(item, column, input) {
    const raw = input.value.trim();
    const value = column.type === 'enum' ? raw : raw === '' ? undefined : Number(raw);
    const document = write(item.entry.document, column.path, value);
    const name = item.entry.document.name;
    input.removeAttribute('aria-invalid');
    status.textContent = 'Saving ' + name + '…';
    try {
      await saveEntry(item.entry, document, data.catalog);
      status.textContent = 'Saved ' + name + ' ' + column.name.toLowerCase() + '. The change waits for review in Pending changes.';
    } catch (error) {
      input.setAttribute('aria-invalid', 'true');
      if (error.status === 409) {
        status.replaceChildren('Not saved: ' + name + ' changed on disk. Your value is kept in the cell. ',
          button('Reload ' + name, async () => {
            await reloadEntry(item.entry);
            renderRow(item);
            status.textContent = 'Reloaded ' + name + '.';
          }));
      } else {
        status.textContent = 'Not saved: ' + name + ' ' + column.name.toLowerCase() + ': ' + error.message + '.';
      }
    }
  }

  const headers = columns.map((column, index) => el('th', { scope: 'col' },
    el('button', { type: 'button', class: 'sort', click: () => {
      sort = { column: index, descending: sort.column === index ? !sort.descending : false };
      apply();
    } }, column.name)));
  const body = el('tbody');
  const table = el('table', { 'aria-label': 'Unit balance', class: 'balance-table' },
    el('thead', {}, el('tr', {}, headers)), body);

  function apply() {
    headers.forEach((header, index) => header.setAttribute('aria-sort',
      index === sort.column ? (sort.descending ? 'descending' : 'ascending') : 'none'));
    const column = columns[sort.column];
    const key = item => read(item.entry.document, column);
    const ordered = [...rows].sort((a, b) => {
      const [x, y] = [key(a), key(b)];
      const order = typeof x === 'number' && typeof y === 'number' ? x - y
        : String(x ?? '').localeCompare(String(y ?? ''));
      return (sort.descending ? -order : order) || a.entry.document.name.localeCompare(b.entry.document.name);
    });
    const race = filter.value;
    let shown = 0;
    for (const item of ordered) {
      const row = item.row ?? renderRow(item);
      const { document } = item.entry;
      row.hidden = Boolean(race) && document.race !== race && !document.races?.includes(race);
      if (!row.hidden) shown++;
      body.append(row);
    }
    count.textContent = shown + (shown === 1 ? ' unit' : ' units');
  }

  const count = el('span', { class: 'muted' });
  main.append(el('section', { class: 'panel', 'aria-label': 'Unit balance sheets' },
    el('p', {}, 'Change a value and press Enter or leave the cell to save it. Saved edits stay uncommitted until an agent reviews them in ',
      link('Pending changes', '/production/changes'), '. Rules and the full sheet are on each unit page; see ',
      link('Mechanics map', '/game/mechanics'), ' and its ', link('Attributes', '/game/mechanics?in=attributes'), '.'),
    el('div', { class: 'filters' }, el('label', { for: 'balance-race' }, 'Race'), ' ', filter, ' ', count),
    status,
    el('div', { class: 'table-wrap' }, table)));
  apply();
}
