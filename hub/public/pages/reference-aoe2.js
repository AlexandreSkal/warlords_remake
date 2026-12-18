import { api } from '../api.js';
import { cards, el, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';

const sections = { units: 'Units', buildings: 'Buildings', techs: 'Technologies', civs: 'Civilisations' };
const ages = ['Dark Age', 'Feudal Age', 'Castle Age', 'Imperial Age'];
const notExtracted = 'AoE2 data is not extracted. Run reverse-engineering/scripts/extract_aoe2.py '
  + '(see reverse-engineering/README.md, section Second reference).';
const base = '/reference/aoe2';

const dash = value => value === null || value === undefined || value === '' ? '—' : String(value);
const cost = value => {
  const parts = Object.entries(value ?? {}).map(([resource, amount]) => amount + ' ' + resource);
  return parts.length ? parts.join(', ') : '—';
};
const armour = row => row.melee_armor == null && row.pierce_armor == null ? '—' : dash(row.melee_armor) + ' / ' + dash(row.pierce_armor);
const rowKey = (section, row) => section === 'civs' ? row.key : String(row.id);
const icon = (row, className) => row.icon ? el('img', { class: className, src: row.icon, alt: '', loading: 'lazy' }) : null;

// Table columns per section: [header, value]
const columns = {
  units: [['Class', r => r.class], ['Age', r => r.age], ['Building', r => r.building], ['HP', r => r.hp],
    ['Attack', r => r.attack], ['Armour (melee / pierce)', armour], ['Range', r => r.range], ['Speed', r => r.speed],
    ['Line of sight', r => r.line_of_sight], ['Cost', r => cost(r.cost)], ['Train time', r => r.train_time]],
  buildings: [['Age', r => r.age], ['HP', r => r.hp], ['Armour (melee / pierce)', armour], ['Size', r => r.size],
    ['Garrison', r => r.garrison], ['Cost', r => cost(r.cost)], ['Build time', r => r.build_time], ['Built by', r => r.built_by]],
  techs: [['Age', r => r.age], ['Building', r => r.building], ['Cost', r => cost(r.cost)], ['Research time', r => r.research_time],
    ['Unique to', r => r.unique_to], ['Civilisations', r => r.civs?.length || '—']],
  civs: [['Summary', r => r.summary], ['Unique units', r => (r.unique_units ?? []).join(', ')],
    ['Unique techs', r => (r.unique_techs ?? []).join(', ')], ['HUD style', r => r.hud_style]],
};

function select(label, options, draw) {
  const id = 'aoe2-filter-' + label.toLowerCase();
  const control = el('select', { id, change: draw },
    options.map(([value, text]) => el('option', { value }, text)));
  return [el('label', { for: id }, label), control];
}

const distinct = values => [...new Set(values.filter(Boolean))].sort((a, b) => a.localeCompare(b));

function sectionList(section, data) {
  const label = sections[section];
  const noun = label.toLowerCase();
  const rows = data.rows;
  const search = el('input', { type: 'search', placeholder: 'Filter ' + noun, 'aria-label': 'Filter ' + noun, input: draw });
  const filters = [];
  const add = (name, options, test) => {
    const [labelNode, control] = select(name, [['', 'All'], ...options], draw);
    filters.push({ control, test });
    return el('span', { class: 'aoe2-filter' }, labelNode, ' ', control);
  };
  const controls = [];
  if (section === 'units') controls.push(add('Class', distinct(rows.map(r => r.class)).map(v => [v, v]), (r, v) => r.class === v));
  if (section !== 'civs') {
    controls.push(add('Age', [...ages.map(age => [age, age]), ['none', 'Outside the tech tree']],
      (r, v) => v === 'none' ? !r.age : r.age === v));
  }
  if (section === 'techs') controls.push(add('Building', distinct(rows.map(r => r.building)).map(v => [v, v]), (r, v) => r.building === v));
  if (section !== 'civs') {
    controls.push(add('Civilisation', distinct(rows.flatMap(r => r.civs ?? [])).map(v => [v, v]), (r, v) => (r.civs ?? []).includes(v)));
  }
  const count = el('p', { role: 'status' });
  const body = el('tbody');
  const header = el('tr', {}, el('th', { scope: 'col' }, 'Name'), columns[section].map(([name]) => el('th', { scope: 'col' }, name)));
  const table = el('div', { class: 'table-wrap' },
    el('table', {}, el('caption', {}, 'AoE2 ' + noun), el('thead', {}, header), body));

  function draw() {
    const term = search.value.trim().toLowerCase();
    const shown = rows.filter(row => (!term || row.name.toLowerCase().includes(term))
      && filters.every(({ control, test }) => !control.value || test(row, control.value)));
    count.textContent = shown.length + ' of ' + rows.length + ' ' + noun;
    body.replaceChildren(...shown.map(row => el('tr', {},
      el('th', { scope: 'row', class: 'record-cell' }, icon(row, 'ref-icon'), link(row.name, base + '/' + section + '/' + rowKey(section, row))),
      columns[section].map(([, value]) => el('td', {}, dash(value(row)))))));
  }
  main.append(el('div', { class: 'aoe2-filters' }, search, controls), count, table);
  draw();
}

function classTable(caption, values) {
  const entries = Object.entries(values ?? {});
  if (!entries.length) return null;
  return el('table', {}, el('caption', {}, caption),
    el('thead', {}, el('tr', {}, el('th', { scope: 'col' }, 'Class'), el('th', { scope: 'col' }, 'Amount'))),
    el('tbody', {}, entries.map(([name, amount]) => el('tr', {}, el('th', { scope: 'row' }, name), el('td', {}, String(amount))))));
}

function detail(section, row) {
  main.append(link('AoE2 ' + sections[section].toLowerCase(), base + '/' + section));
  heading(row.name);
  const picture = icon(row, 'ref-portrait');
  if (picture) main.append(picture);
  if (section === 'civs') {
    main.append(el('p', { class: 'aoe2-description' }, row.description ?? ''));
    main.append(el('dl', {}, [['Unique units', (row.unique_units ?? []).join(', ')],
      ['Unique techs', (row.unique_techs ?? []).join(', ')], ['HUD style', row.hud_style], ['Expansion', row.era]]
      .map(([name, value]) => el('div', {}, el('dt', {}, name), el('dd', {}, dash(value))))));
    return;
  }
  if (row.description) main.append(el('p', {}, row.description));
  const facts = [['ID', row.id], ['Internal name', row.internal_name], ...columns[section].map(([name, value]) => [name, value(row)])];
  if (section === 'units') facts.push(['Minimum range', row.min_range], ['Reload time', row.reload_time], ['Accuracy (%)', row.accuracy], ['Garrison', row.garrison]);
  if (section === 'buildings') facts.push(['Attack', row.attack], ['Range', row.range], ['Line of sight', row.line_of_sight]);
  if (section === 'techs') facts.push(['Requires', (row.requires ?? []).join(', ')]);
  main.append(el('dl', {}, facts.filter(([name]) => name !== 'Civilisations')
    .map(([name, value]) => el('div', {}, el('dt', {}, name), el('dd', {}, dash(value))))));
  const tables = [classTable('Attacks', row.attacks), classTable('Armours', row.armors)].filter(Boolean);
  if (tables.length) main.append(el('div', { class: 'ui-table-wrap' }, tables));
  const civs = row.civs ?? [];
  main.append(el('p', {}, civs.length
    ? 'Available to ' + civs.length + ' civilisations: ' + civs.join(', ') + '.'
    : 'Not in any civilisation tech tree (campaign, scenario or special unit).'));
}

async function overview() {
  heading('Reference: AoE2');
  const data = await api('/api/reference/aoe2');
  if (data.missing) main.append(el('p', { class: 'empty', role: 'status' }, notExtracted));
  else {
    const { game, build, data_version: version, stats_from: stats } = data.manifest;
    main.append(el('p', {}, `${game}, Steam build ${dash(build)}, data file ${dash(version)}. Stats: ${dash(stats)}.`));
  }
  const counts = data.manifest?.counts ?? {};
  main.append(cards([...Object.entries(sections).map(([id, name]) => ({ id, name, role: counts[id] == null ? '' : counts[id] + ' records' })),
    { id: 'ui', name: 'User interface', role: 'HUD regions, WBC2 comparison' }], item => base + '/' + item.id));
  main.append(el('p', {}, 'Read-only study of the installed game; see reverse-engineering/notes/aoe2.md. ',
    link('Reference: WBC2', '/reference')));
}

export default async function referenceAoe2({ section, id }) {
  if (!section) return overview();
  const data = await api('/api/reference/aoe2/' + section);
  if (id !== undefined) {
    const row = data.rows.find(item => rowKey(section, item) === id);
    if (!row) return missing('Reference: AoE2', base);
    return detail(section, row);
  }
  main.append(link('Reference: AoE2', base));
  heading('AoE2 ' + sections[section].toLowerCase());
  if (data.missing) {
    main.append(el('p', { class: 'empty', role: 'status' }, notExtracted));
    return;
  }
  sectionList(section, data);
}
