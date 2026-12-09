import { api } from '../api.js';
import { button, display, el, empty, link } from '../dom.js';
import { datasets, fieldLabel, referenceUrl, visibleReferenceField } from '../reference-data.js';
import { rowName } from '../reference.js';
import { asyncPanel } from './panel.js';

const metadata = new Set(['id', 'path', 'draft', 'raw', 'raw_by_file', 'manual', 'manual_by_race']);
const numberFormat = new Intl.NumberFormat('en', { maximumSignificantDigits: 12, useGrouping: false });
const referenceField = field => field === 'build_time' ? 'buildTime' : field.replace(/^(armor|cost)_/, '$1.');
const comparisonLabel = (dataset, field) => fieldLabel(dataset, field.replaceAll('.', ' ')
  .replace(/[A-Z]/g, letter => ' ' + letter.toLowerCase()));

function fields(record, prefix = '') {
  return Object.entries(record).flatMap(([field, value]) => {
    if (metadata.has(field) || !visibleReferenceField(record, field)) return [];
    const key = prefix + field;
    return value && typeof value === 'object' && !Array.isArray(value)
      ? fields(value, key + '.') : [[key, value]];
  });
}

function delta(first, second) {
  if (typeof first !== 'number' || typeof second !== 'number') return '—';
  const difference = first - second;
  return (difference < 0 ? '−' : difference > 0 ? '+' : '') + numberFormat.format(Math.abs(difference));
}

function comparison(entity, dataset, { row, name }) {
  const { stats, ...record } = entity;
  const design = new Map(fields({ ...record, ...stats }));
  const reference = new Map(fields(row).map(([field, value]) => [referenceField(field), value]));
  const keys = new Set([...design.keys(), ...reference.keys()]);
  return el('div', { class: 'table-wrap', tabindex: '0', role: 'region', 'aria-label': 'Comparison with ' + name },
    el('table', {},
      el('thead', {}, el('tr', {},
        ['Field', 'Warlords', 'WBC2'].map(label => el('th', { scope: 'col' }, label)),
        el('th', { scope: 'col', 'aria-label': 'Δ (Warlords − WBC2)' }, 'Δ'))),
      el('tbody', {}, [...keys].map(field => {
        const first = design.get(field);
        const second = reference.get(field);
        return el('tr', {}, el('th', { scope: 'row' }, comparisonLabel(dataset, field)),
          el('td', {}, display(first)), el('td', {}, display(second)),
          el('td', {}, field === 'level' ? '—' : delta(first, second)));
      }))));
}

export function referencePanel(entity, dataset, { compare = () => entity, changes } = {}) {
  let redraw;
  changes?.addEventListener('change', () => redraw?.());
  return asyncPanel('WBC2 reference', null, async () => {
    const endpoint = '/api/comparisons';
    const [result, pairs] = await Promise.all([
      api('/api/reference/' + dataset), api(endpoint + '?' + new URLSearchParams({ path: entity.path })),
    ]);
    const records = new Map();
    const ambiguous = new Set();
    result.rows.forEach((row, index) => {
      const key = result.keys?.[index];
      if (!key) return;
      const id = dataset + ':' + key;
      if (records.has(id)) ambiguous.add(id);
      const name = rowName(row, index, dataset);
      const group = row.races?.slice().sort().join(', ') || row.race || row.faction ||
        Object.keys(row.manual_by_race ?? {}).sort().join(', ') || 'Unassigned';
      records.set(id, { row, key, group, name: dataset === 'buildings' ? name + ' · ' + key : name });
    });
    for (const id of ambiguous) records.delete(id);
    const sorted = [...records].sort(([, a], [, b]) =>
      a.group.localeCompare(b.group) || a.name.localeCompare(b.name));
    const status = el('p', { role: 'status' });
    const results = el('div');
    const filter = el('input', { type: 'search', style: 'max-width: 100%' });
    const select = el('select', { 'aria-label': 'Reference record', style: 'max-width: 100%' });
    const save = button('Save pairing', () => change({ add: select.value }, save));
    let current = pairs;
    filter.addEventListener('input', drawPicker);
    select.addEventListener('change', () => { save.disabled = !select.value; });
    const controls = el('div', {},
      el('p', {}, el('label', {}, 'Filter reference records', el('br'), filter)), select, ' ', save);
    const content = el('div', {},
      el('p', {}, 'WBC2 balance is not a target'),
      result.warning ? empty(result.warning) : null,
      result.missing ? empty('WBC2 reference data is unavailable. Check HUB_REFERENCE_DIR.') : null,
      link('Browse ' + datasets[dataset][0], referenceUrl(dataset)), results, controls, status);

    async function change(action, origin) {
      const active = [...content.querySelectorAll('button, select, input')].filter(element => !element.disabled);
      for (const control of active) control.disabled = true;
      let updated;
      try {
        updated = await api(endpoint, { path: entity.path, ...action });
      } catch (error) {
        status.textContent = 'Could not save pairing. ' + error.message;
      } finally {
        for (const control of active) control.disabled = false;
      }
      if (updated) {
        draw(updated);
        status.textContent = action.add ? 'Pairing saved.' : 'Pairing removed.';
        if (action.add) results.children[current.indexOf(action.add)]?.querySelector('a')?.focus();
        else select.focus();
      } else origin.focus();
    }

    function draw(updated) {
      current = updated;
      drawPicker();
      drawComparisons();
    }

    function drawPicker() {
      const selected = select.value;
      const query = filter.value.trim().toLowerCase();
      const groups = new Map();
      for (const [id, { name, key, group }] of sorted) {
        if (current.includes(id) || ![name, key, group].some(value => value.toLowerCase().includes(query))) continue;
        if (!groups.has(group)) groups.set(group, []);
        groups.get(group).push(el('option', { value: id }, name));
      }
      select.replaceChildren(el('option', { value: '' }, 'Select a reference record'),
        ...[...groups].map(([label, options]) => el('optgroup', { label }, options)));
      if (Array.from(select.options).some(option => option.value === selected)) select.value = selected;
      save.disabled = !select.value;
    }

    function drawComparisons() {
      const design = compare();
      results.replaceChildren(...current.map(id => {
        const record = records.get(id);
        const remove = button('Remove pairing', event => change({ remove: id }, event.currentTarget), {
          'aria-label': 'Remove pairing with ' + (record?.name ?? id),
        });
        return el('div', {},
          record ? el('h3', {}, link(record.name, referenceUrl(dataset, record.key))) : null,
          !record && !result.missing && !result.readError ? empty('Paired record not found after re-extraction') : null,
          !record ? el('p', {}, id) : null, remove,
          record ? comparison(design, dataset, record) : null);
      }));
    }
    redraw = drawComparisons;
    draw(pairs);
    return content;
  }, 'Could not load WBC2 reference.');
}
