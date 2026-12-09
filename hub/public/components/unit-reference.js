import { api } from '../api.js';
import { el, link, empty, display } from '../dom.js';
import { referenceGroup, rowName } from '../reference.js';
import { datasets, referenceUrl, referenceIndex, fieldLabel, visibleReferenceField, referenceValue } from '../reference-data.js';
import { asyncPanel } from './panel.js';

export function unitReference(unit) {
  return asyncPanel('Reference', null, async () => {
    const [units, manual] = await Promise.all([api('/api/reference/units'), api('/api/reference/manual')]);
    function option(key, row, position, source, showSource = true) {
      const index = referenceIndex(key, row, position);
      const name = rowName(row, index, key);
      const label = name + ' · ' + referenceGroup(key, row) + (showSource ? ' · ' + source : '');
      return { name, label, source, row, key, index };
    }
    const options = [
      ...units.rows.flatMap((row, position) => [
        option('units', row, position, datasets.units[0]),
        ...Object.entries(row.manual_by_race ?? {}).flatMap(([race, entry]) =>
          Number.isInteger(entry?.manual_index)
            ? [option('manual', { ...entry, race }, entry.manual_index, 'Matched manual rows', false)] : []),
      ]),
      ...manual.rows.map(row => option('manual', row, row.manual_index, datasets.manual[0])),
    ];
    const warning = units.warning || manual.warning;
    const comparisonNotice = warning ? el('p', { role: 'status' }, warning) : null;
    if (!options.length) {
      return comparisonNotice || empty(units.missing && manual.missing
        ? 'WBC2 reference data is unavailable. Check HUB_REFERENCE_DIR.' : 'No WBC2 unit data available.');
    }
    const groups = new Map();
    options.forEach((option, index) => {
      if (!groups.has(option.source)) {
        groups.set(option.source, el('optgroup', { label: option.source, 'aria-label': option.source }));
      }
      groups.get(option.source).append(el('option', { value: index }, option.label));
    });
    const selected = el('div');
    const select = el('select', { 'aria-label': 'Reference unit', change: () => {
      const option = options[select.value];
      selected.replaceChildren();
      if (option) {
        const design = { name: unit.name, role: unit.role, ...unit.stats };
        const values = [design, option.row];
        const keys = [...new Set(values.flatMap(record => Object.keys(record)))]
          .filter(key => !['raw', 'raw_by_file', 'manual_by_race'].includes(key) && visibleReferenceField(option.row, key));
        selected.append(el('div', { class: 'table-wrap' }, el('table', {},
          el('thead', {}, el('tr', {}, ...['Field', unit.name + ' (Warlords)', option.name + ' (WBC2)'].map(label => el('th', { scope: 'col' }, label)))),
          el('tbody', {}, keys.map(key => el('tr', {}, el('th', { scope: 'row' }, fieldLabel(option.key, key)),
            values.map(record => el('td', {}, display(Object.hasOwn(record, key) ? referenceValue(key, record[key]) : undefined)))))))),
          link('Open reference record', referenceUrl(option.key, option.index)));
      }
    } }, el('option', { value: '' }, 'Select a reference unit'), [...groups.values()]);
    return el('div', {}, comparisonNotice, select, selected);
  }, 'Could not load reference data.', { startLabel: 'Choose a reference unit' });
}
