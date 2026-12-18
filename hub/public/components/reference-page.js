import { api } from '../api.js';
import { main, el, link, button, empty, cards, display, valueText } from '../dom.js';
import { announce, commentButton } from './comments.js';
import { heading, missing } from './page.js';
import { asyncPanel, section } from './panel.js';
import { manualLabel, referenceGroup, rowName } from '../reference.js';
import { datasets, referencePath, referenceUrl, referenceIndex, fieldLabel, visibleReferenceField, referenceValue } from '../reference-data.js';
import { referenceCombat, referenceTechTree } from '../pages/reference-nested.js';

function cellText(value) {
  if (value !== null && typeof value === 'object') return Array.isArray(value) ? value.length + ' items' : '{' + Object.keys(value).length + ' fields}';
  const text = valueText(value);
  return text.length > 90 ? text.slice(0, 87) + '…' : text;
}

const iconImage = (row, className) => row && typeof row.icon === 'string'
  ? el('img', { class: className, src: '/reference-assets/' + row.icon, alt: '', loading: 'lazy' }) : null;
const hasManual = row => Object.keys(row.manual_by_race ?? {}).length > 0 || Boolean(row.manual);
const manualMatch = row => hasManual(row) ? 'Matched' : 'Unmatched';

function referenceTable(key, rows, keys) {
  const indexed = rows.map((source, position) => {
    const row = key === 'units'
      ? { ...source, races: referenceGroup(key, source), 'Manual match': manualMatch(source) }
      : source;
    const fields = Object.entries(row).filter(([field]) => visibleReferenceField(row, field));
    return { row: Object.fromEntries(fields), source, index: referenceIndex(key, source, position), recordKey: keys[position] };
  });
  const columns = [...new Set(indexed.flatMap(({ row }) => Object.keys(row)))]
    .filter(column => !['raw', 'raw_by_file', 'manual_by_race', 'manual'].includes(column));
  const table = el('div', { class: 'table-wrap' });
  const filter = el('input', { type: 'search', placeholder: 'Filter records', 'aria-label': 'Filter records', input: draw });
  const unmatched = el('input', { type: 'checkbox', change: draw });
  const count = el('p', { role: 'status' });
  const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });
  let sort = null;
  let descending = false;

  function draw() {
    const term = filter.value.trim().toLowerCase();
    const result = indexed.filter(({ row, source, index }) =>
      (!unmatched.checked || !hasManual(source))
      && (rowName(source, index, key).toLowerCase().includes(term)
        || columns.some(column => valueText(row[column]).toLowerCase().includes(term))));
    result.sort((a, b) => {
      const [first, second] = [a, b].map(({ row, source, index }) => sort === null ? rowName(source, index, key) : row[sort]);
      const order = typeof first === 'number' && typeof second === 'number'
        ? first - second : collator.compare(valueText(first), valueText(second));
      return descending ? -order : order;
    });
    function sortHeader(label, column) {
      return el('th', { scope: 'col', 'aria-sort': sort === column ? (descending ? 'descending' : 'ascending') : 'none' },
        button(label, () => {
          descending = sort === column && !descending;
          sort = column;
          draw();
          table.querySelectorAll('th button')[[null, ...columns].indexOf(column)]?.focus();
        }, { class: 'sort' }));
    }
    count.textContent = result.length + ' of ' + rows.length + ' records';
    table.replaceChildren(el('table', {},
      el('thead', {}, el('tr', {}, sortHeader('Record', null), columns.map(column => sortHeader(fieldLabel(key, column), column)))),
      el('tbody', {}, result.map(({ row, source, index, recordKey }) => {
        const name = rowName(source, index, key);
        const address = key === 'manual' ? index : recordKey;
        return el('tr', {},
          el('th', { scope: 'row', class: 'record-cell' }, iconImage(source, 'ref-icon'),
            address == null ? name : link(name, referenceUrl(key, address))),
          columns.map(column => el('td', {}, column === 'files' ? valueText(referenceValue(column, row[column])) : cellText(row[column]))));
      }))));
  }

  draw();
  main.append(filter);
  if (key === 'units') main.append(el('label', {}, unmatched, ' Only units without a manual row'));
  main.append(count, table);
}


function referenceSounds(key, code, path) {
  const building = key === 'buildings';
  const params = new URLSearchParams(code ? { [building ? 'building' : 'unit']: code } : {});
  return asyncPanel('Sounds', commentButton(path, 'sounds', 'Sounds'), async () =>
    soundControls(building, await api('/api/reference/sounds?' + params)), 'Could not load sounds.', { headingId: 'reference-sounds' });
}

function soundControls(building, sounds) {
  if (sounds.missing) {
    return el('p', { role: 'status' }, 'Sound catalog not built (run build_sounds.py)');
  }
  const audio = el('audio', { controls: '', preload: 'none', hidden: '' });
  const category = building ? 'sfx' : 'speech';
  const play = (file, label) => button(label, () => {
    audio.src = '/reference-sounds/' + category + '/' + encodeURIComponent(file);
    audio.hidden = false;
    audio.play().catch(error => {
      if (error.name !== 'AbortError') announce('Unable to play ' + label + '.');
    });
  }, { 'aria-label': 'Play ' + label });
  const groups = [];
  if (building && sounds.building) {
    groups.push(el('div', { class: 'sound-buttons' }, play(sounds.building, 'Selection sound')));
  }
  for (const kind of ['Select', 'Order', 'Ready', 'Deathblow', 'Other']) {
    const files = sounds.unit?.[kind.toLowerCase()];
    if (!files?.length) continue;
    const buttons = files.map(file => {
      const [, kind, number] = /^.{4}([a-z]+)(\d*)\.wav$/i.exec(file) ?? [];
      const label = kind ? kind.replace(/([a-z])([A-Z])/g, '$1 $2') : file;
      return play(file, label[0].toUpperCase() + label.slice(1) + (number ? ' ' + number : ''));
    });
    const id = 'reference-sounds-' + kind.toLowerCase();
    groups.push(el('div', { role: 'group', 'aria-labelledby': id }, el('h3', { id }, kind),
      el('div', { class: 'sound-buttons' }, buttons)));
  }
  return groups.length ? el('div', {}, groups, audio) : el('p', {}, 'No sound found.');
}


export async function renderReference({ dataset: key, index, key: stableKey }) {
  if (!key) {
    heading('Reference: WBC2', 'reverse-engineering/extracted/');
    let manual;
    try {
      manual = await api('/api/reference/manual');
      if (manual.warning) main.append(el('p', { role: 'status' }, manual.warning));
    } catch (error) {
      main.append(empty('Could not load manual rows. ' + error.message));
    }
    const items = Object.entries(datasets)
      .filter(([id]) => id !== 'manual' || !manual || manual.missing || manual.rows.length > 0)
      .map(([id, [name]]) => ({ id, name: id === 'manual' && manual ? manualLabel(manual) : name }));
    main.append(cards([...items, { id: 'ui', name: 'User interface' }], item => referenceUrl(item.id)));
    return;
  }
  if (!Object.hasOwn(datasets, key)) return missing();
  const [datasetLabel, file] = datasets[key];
  if (index !== undefined && !/^[0-9]+$/.test(index)) return missing();
  const manualDetail = key === 'manual' && index !== undefined;
  const result = await api('/api/reference/' + key + (manualDetail ? '/' + index : ''));
  const { rows, missing: absent } = result;
  const label = key === 'manual' ? manualLabel(result) : datasetLabel;
  const counts = new Map();
  for (const value of result.keys ?? []) counts.set(value, (counts.get(value) ?? 0) + 1);
  const keys = result.keys?.map(value => counts.get(value) === 1 ? value : null) ?? [];
  function moved() {
    heading('This record moved', referencePath(key));
    main.append(link('Search ' + label, referenceUrl(key)));
  }
  if (stableKey !== undefined || index !== undefined) {
    if (!manualDetail && index !== undefined) {
      const destination = keys[Number(index)];
      if (destination) return location.replace(referenceUrl(key, destination) + location.search + location.hash);
      return moved();
    }
    const position = manualDetail ? Number(index) : keys.indexOf(stableKey);
    const row = manualDetail ? rows[0] : rows[position];
    if (!row) {
      if (!result.warning && !manualDetail) {
        return moved();
      }
      if (!result.warning) return missing();
      heading(label, referencePath(key));
      main.append(el('p', { role: 'status' }, result.warning));
      return;
    }
    const match = manualDetail ? result.match : undefined;
    const path = match ? referencePath('units') + '#' + match.position : referencePath(key) + '#' + position;
    const manualField = match ? 'manual_by_race.' + row.race : null;
    main.append(link(manualDetail ? 'Manual rows' : label, referenceUrl(key)));
    heading(rowName(row, position, key), path, false, manualField,
      match ? { path: referencePath('manual') + '#' + position, field: null } : undefined);
    if (result.warning) main.append(el('p', { role: 'status' }, result.warning));
    if (result.match) {
      const { name, code, position } = result.match;
      const nameWithCode = code ? name + ' (' + code + ')' : name;
      main.append(el('p', {}, 'Matched to ', link(nameWithCode, referenceUrl('units', code ?? position))));
    }
    if (key === 'units') main.append(el('p', {}, 'Manual match: ' + manualMatch(row)));
    const portrait = iconImage(row, 'ref-portrait');
    if (portrait) main.append(portrait);
    if (key === 'units' || key === 'buildings' || manualDetail) {
      const code = manualDetail ? match?.code : row.code;
      const soundCode = typeof code === 'string' && key !== 'buildings' ? code.toUpperCase() : code;
      main.append(referenceSounds(key, soundCode, path));
    }
    for (const [field, value] of Object.entries(row)) {
      if (!visibleReferenceField(row, field)) continue;
      if (key === 'units' && field === 'manual_by_race') {
        for (const [group, entry] of Object.entries(value ?? {})) {
          if (!entry || typeof entry !== 'object') continue;
          const { manual_index, ...stats } = entry;
          const content = el('div', {},
            Number.isInteger(manual_index) ? link('Open manual row', referenceUrl('manual', manual_index)) : null,
            el('dl', {}, Object.entries(stats).map(([name, stat]) =>
              el('div', {}, el('dt', {}, fieldLabel('manual', name)), el('dd', {}, display(stat))))));
          main.append(section('Manual: ' + group, path, field + '.' + group, content));
        }
        continue;
      }
      if (field === 'raw' || field === 'raw_by_file') {
        const title = field === 'raw' ? 'Raw data' : 'Raw data by file';
        main.append(el('details', { class: 'panel' }, el('summary', {}, title),
          match ? null : commentButton(path, field, title), display(value)));
      } else {
        const content = key === 'units' && field === 'races' ? referenceGroup(key, row) : referenceValue(field, value);
        const title = fieldLabel(key, field);
        main.append(match ? el('section', { class: 'panel' }, el('h2', {}, title), display(content))
          : section(title, path, field, display(content)));
      }
    }
    return;
  }
  main.append(link('Reference: WBC2', '/reference'));
  heading(label, referencePath(key));
  if (result.warning) main.append(el('p', { role: 'status' }, result.warning));
  const nested = key === 'tech-tree' ? referenceTechTree(rows) : key === 'combat' ? referenceCombat(result.document) : null;
  if (nested?.length) main.append(...nested);
  else if (!nested && rows.length) referenceTable(key, rows, keys);
  else if (!result.readError) {
    if (absent) main.append(empty(file + ' is not available yet.'));
    else if (key === 'manual' && result.total > 0) main.append(empty('All manual rows matched.'));
    else main.append(empty('This file has no records yet.'));
  }
}
