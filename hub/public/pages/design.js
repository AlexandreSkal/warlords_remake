import { api } from '../api.js';
import { main, el, link, button, empty, cards, display, list } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { heading, missing } from '../components/page.js';
import { section } from '../components/panel.js';
import { referenceGroup, rowName } from '../reference.js';
import { datasets, referenceUrl, referenceIndex, fieldLabel, visibleReferenceField, referenceValue } from '../reference-data.js';

const unitUrl = unit => '/design/races/' + unit.race + '/' + unit.id;
const modelUrl = unit => '/models/' + unit.race + '/' + unit.id;
const raceUrl = race => '/design/races/' + race.id;

function renderRace(data, race) {
  main.append(link('All races', '/design/races'));
  heading(race.name, race.path, race.draft);
  const worlds = data.worlds.filter(world => world.regions?.some(region => region.homeRace === race.id) ||
    race.worlds?.includes(world.id));
  const units = data.units.filter(unit => unit.race === race.id);
  main.append(
    section('Description', race.path, 'description', el('p', {}, race.description)),
    el('section', { class: 'panel', 'aria-label': 'Worlds' }, el('h2', {}, 'Worlds'),
      worlds.length ? list(worlds.map(world => link(world.name, '/levels/' + world.id))) : empty('No home region yet.')),
    section('Units', race.path, 'units', units.length ? cards(units, unitUrl) : empty('No units yet.')));
}

function stats(unit) {
  const entries = Object.entries(unit.stats ?? {});
  return entries.length ? el('dl', {}, entries.map(([key, value]) =>
    el('div', { class: 'stat' }, el('dt', {}, key), el('dd', {}, display(value)),
      commentButton(unit.path, 'stats.' + key, key)))) : empty('No stats recorded yet.');
}

function renderUnit(unit, race) {
  main.append(link(race.name, raceUrl(race)));
  heading(unit.name, unit.path, unit.draft);
  main.append(
    section('Description', unit.path, 'description', el('p', {}, unit.description)),
    section('Role', unit.path, 'role', el('p', {}, unit.role)),
    section('Stats', unit.path, 'stats', stats(unit)),
    ...(unit.notes ? [section('Notes', unit.path, 'notes', el('p', {}, unit.notes))] : []),
    section('3D model', unit.path, 'model', link('Open model page', modelUrl(unit))));
  const comparison = el('section', { class: 'panel' }, el('h2', {}, 'Compare with WBC2'));
  const output = el('div');
  comparison.append(button('Choose a reference unit', async event => {
    const control = event.currentTarget;
    control.disabled = true;
    try {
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
      const comparisonNotice = warning && el('p', { role: 'status' }, warning);
      if (!options.length) {
        output.replaceChildren(comparisonNotice || empty('No WBC2 unit data available.'));
        return;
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
      output.replaceChildren(...[comparisonNotice, select, selected].filter(Boolean));
      control.remove();
    } catch (error) {
      output.replaceChildren(empty(error.message));
    } finally {
      control.disabled = false;
    }
  }), output);
  main.append(comparison);
}

export async function renderDesign(page, raceId, unitId) {
  const data = await api('/api/content');
  if (!raceId) {
    heading(page ? 'Races' : 'Game Design', 'content/races/');
    if (!page) main.append(link('Races', '/design/races'));
    main.append(cards(data.races, raceUrl));
    return;
  }
  const race = data.races.find(item => item.id === raceId);
  if (!race) return missing();
  if (!unitId) return renderRace(data, race);
  const unit = data.units.find(item => item.race === raceId && item.id === unitId);
  if (unit) return renderUnit(unit, race);
  return missing();
}

export { unitUrl, modelUrl };
