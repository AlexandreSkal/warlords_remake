import { manualLabel, referenceGroup, rowName } from './reference.js';

const main = document.querySelector('#main');
const dialog = document.querySelector('#feedback');
const form = document.querySelector('#comment-form');
const notice = document.querySelector('#notice');
const datasets = {
  units: ['Game unit records', 'units-merged.json'],
  manual: ['Unmatched manual rows', 'units.json'],
  buildings: ['Buildings', 'buildings.json'],
  spells: ['Spells', 'spells.json'],
  'hero-classes': ['Hero classes', 'hero-classes.json'],
  'hero-races': ['Hero races', 'hero-races.json'],
  'hero-abilities': ['Hero abilities', 'hero-abilities.json'],
  'hero-skills': ['Hero skills', 'hero-skills.json'],
  items: ['Items', 'items.json'],
};
let activeTarget;
let comments = [];
let noticeTimeout;

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (typeof value === 'function') node.addEventListener(key, value);
    else node.setAttribute(key, value);
  }
  node.append(...children.flat().filter(child => child != null));
  return node;
}

const link = (label, href) => el('a', { href }, label);
const button = (label, click, attrs = {}) => el('button', { type: 'button', click, ...attrs }, label);
const list = items => el('ul', {}, items.map(item => el('li', {}, item)));
const target = (path, field = null) => ({ path, field });
const referencePath = key => 'reverse-engineering/extracted/' + datasets[key][1];

async function api(path, data) {
  const response = await fetch(path, data === undefined ? undefined : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}

function announce(message) {
  clearTimeout(noticeTimeout);
  notice.textContent = message;
  notice.hidden = false;
  noticeTimeout = setTimeout(() => { notice.hidden = true; }, 6000);
}

async function refreshFeedback() {
  comments = await api('/api/feedback');
  document.querySelector('#pending').textContent = comments.filter(item => item.status === 'pending').length + ' pending';
}

function commentButton(path, field, label, legacyPath) {
  return button('Comment', () => {
    activeTarget = target(path, field);
    form.reset();
    document.querySelector('#comment-error').textContent = '';
    document.querySelector('#comment-target').textContent = label;
    const history = comments.filter(item =>
      (item.target.path === path && item.target.field === field) || item.target.path === legacyPath);
    document.querySelector('#comment-history').replaceChildren(...history.map(item =>
      el('article', {}, el('small', {}, item.status + ' · ' + new Date(item.createdAt).toLocaleString()),
        el('p', {}, item.text), item.suggestion && el('p', {}, 'Suggested change: ' + item.suggestion))));
    dialog.showModal();
  }, { class: 'quiet', 'aria-label': 'Comment on ' + label });
}

document.querySelector('#cancel').addEventListener('click', () => dialog.close());
form.addEventListener('submit', async event => {
  event.preventDefault();
  const submit = form.querySelector('[type="submit"]');
  submit.disabled = true;
  try {
    await api('/api/feedback', { target: activeTarget, text: form.elements.text.value, suggestion: form.elements.suggestion.value });
    dialog.close();
    announce('Comment saved.');
    await refreshFeedback();
  } catch (error) {
    if (dialog.open) document.querySelector('#comment-error').textContent = error.message;
    else announce(error.message);
  } finally {
    submit.disabled = false;
  }
});

document.querySelector('#update').addEventListener('click', async event => {
  const control = event.currentTarget;
  control.disabled = true;
  try {
    const request = await api('/api/update', {});
    const count = request.pendingIds.length;
    announce('Update request saved with ' + count + (count === 1 ? ' pending comment.' : ' pending comments.'));
    await refreshFeedback();
  } catch (error) {
    announce(error.message);
  } finally {
    control.disabled = false;
  }
});

function heading(title, path, draft = false, field = null, legacyPath) {
  document.title = title + ' · Warlords Hub';
  main.append(el('div', { class: 'page-heading' }, el('h1', {}, title), commentButton(path, field, title, legacyPath)));
  if (draft) main.append(el('p', { class: 'draft' }, 'Draft'));
}

function section(label, path, field, content) {
  return el('section', { class: 'panel' },
    el('div', { class: 'section-heading' }, el('h2', {}, label), commentButton(path, field, label)), content);
}

function valueText(value) {
  if (value === null || value === undefined || value === '') return '—';
  return typeof value === 'object' ? JSON.stringify(value) : String(value);
}

function display(value) {
  return typeof value === 'object' && value !== null
    ? el('pre', {}, JSON.stringify(value, null, 2)) : el('span', {}, valueText(value));
}

const unitUrl = unit => '/design/races/' + unit.race + '/' + unit.id;
const modelUrl = unit => '/models/' + unit.race + '/' + unit.id;
const raceUrl = race => '/design/races/' + race.id;
const referenceUrl = (key, index) => '/reference/' + key + (index === undefined ? '' : '/' + index);
const empty = text => el('p', { class: 'empty' }, text);

function cards(records, href) {
  return el('div', { class: 'cards' }, records.map(item =>
    el('a', { class: 'card', href: href(item) }, el('strong', {}, item.name),
      item.role && el('span', {}, item.role))));
}

function renderRace(data, race) {
  main.append(link('All races', '/design/races'));
  heading(race.name, race.path, race.draft);
  const worlds = (race.worlds ?? []).map(id => data.worlds.find(world => world.id === id)).filter(Boolean);
  const units = data.units.filter(unit => unit.race === race.id);
  main.append(
    section('Description', race.path, 'description', el('p', {}, race.description)),
    section('Worlds', race.path, 'worlds', worlds.length ? list(worlds.map(world => link(world.name, '/levels/' + world.id))) : empty('No worlds assigned yet.')),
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
    section('Damage calculation', unit.path, 'damageCalculation', el('p', {}, unit.damageCalculation)),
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
          const design = { name: unit.name, role: unit.role, ...unit.stats, damageCalculation: unit.damageCalculation };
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

function cellText(value) {
  if (value !== null && typeof value === 'object') return Array.isArray(value) ? value.length + ' items' : '{' + Object.keys(value).length + ' fields}';
  const text = valueText(value);
  return text.length > 90 ? text.slice(0, 87) + '…' : text;
}

const iconImage = (row, className) => row && typeof row.icon === 'string'
  ? el('img', { class: className, src: '/reference-assets/' + row.icon, alt: '', loading: 'lazy' }) : null;

const referenceIndex = (key, row, position) => key === 'manual' ? row.manual_index : position;
function fieldLabel(key, field) {
  if (key === 'manual' && field === 'race') return 'Manual group';
  return field.replaceAll('_', ' ').replace(/^./, letter => letter.toUpperCase());
}

const visibleReferenceField = (row, field) =>
  !['icon', 'manual_index', 'upgrade_chain', 'show_level'].includes(field)
    && (field !== 'file' || !Array.isArray(row.files));
const referenceValue = (field, value) => field === 'files' && Array.isArray(value) ? value.join(', ') : value;
const hasManual = row => Object.keys(row.manual_by_race ?? {}).length > 0 || Boolean(row.manual);
const manualMatch = row => hasManual(row) ? 'Matched' : 'Unmatched';

function referenceTable(key, rows) {
  const indexed = rows.map((source, position) => {
    const row = key === 'units'
      ? { ...source, races: referenceGroup(key, source), 'Manual match': manualMatch(source) }
      : source;
    const fields = Object.entries(row).filter(([field]) => visibleReferenceField(row, field));
    return { row: Object.fromEntries(fields), source, index: referenceIndex(key, source, position) };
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
      el('tbody', {}, result.map(({ row, source, index }) => el('tr', {},
        el('th', { scope: 'row', class: 'record-cell' }, iconImage(source, 'ref-icon'), link(rowName(source, index, key), referenceUrl(key, index))),
        columns.map(column => el('td', {}, column === 'files' ? valueText(referenceValue(column, row[column])) : cellText(row[column]))))))));
  }

  draw();
  main.append(filter);
  if (key === 'units') main.append(el('label', {}, unmatched, ' Only units without a manual row'));
  main.append(count, table);
}

function asyncPanel(label, controls, load, errorMessage) {
  const block = el('section', { class: 'panel', 'aria-label': label },
    el('div', { class: 'section-heading' }, el('h2', {}, label), controls));
  const body = el('div');
  block.append(body);
  async function refresh() {
    const status = message => el('p', { role: 'status' }, message);
    body.replaceChildren(status('Loading…'));
    try {
      body.replaceChildren(await load());
    } catch {
      body.replaceChildren(status(errorMessage), button('Retry', refresh));
    }
  }
  void refresh();
  return block;
}

function referenceSounds(key, code, path) {
  const building = key === 'buildings';
  const params = new URLSearchParams(code ? { [building ? 'building' : 'unit']: code } : {});
  return asyncPanel('Sounds', commentButton(path, 'sounds', 'Sounds'), async () =>
    soundControls(building, await api('/api/reference/sounds?' + params)), 'Could not load sounds.');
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
    groups.push(el('div', { role: 'group', 'aria-label': kind }, el('h3', {}, kind),
      el('div', { class: 'sound-buttons' }, buttons)));
  }
  return groups.length ? el('div', {}, groups, audio) : el('p', {}, 'No sound found');
}

async function renderReference(key, index) {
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
    main.append(cards(items, item => referenceUrl(item.id)));
    return;
  }
  if (!Object.hasOwn(datasets, key)) return missing();
  const [datasetLabel, file] = datasets[key];
  if (index !== undefined && !/^[0-9]+$/.test(index)) return missing();
  const manualDetail = key === 'manual' && index !== undefined;
  const result = await api('/api/reference/' + key + (manualDetail ? '/' + index : ''));
  const { rows, missing: absent } = result;
  const label = key === 'manual' ? manualLabel(result) : datasetLabel;
  if (index !== undefined) {
    const position = Number(index);
    const row = manualDetail ? rows[0] : rows[position];
    if (!row) {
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
      match ? referencePath('manual') + '#' + position : undefined);
    if (result.warning) main.append(el('p', { role: 'status' }, result.warning));
    if (result.match) {
      const { name, code, position } = result.match;
      main.append(el('p', {}, 'Matched to ', link(name + ' (' + code + ')', referenceUrl('units', position))));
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
          main.append(section(group, path, field + '.' + group, content));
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
  if (rows.length) referenceTable(key, rows);
  else if (!result.readError) {
    if (absent) main.append(empty(file + ' is not available yet.'));
    else if (key === 'manual' && result.total > 0) main.append(empty('All manual rows matched.'));
    else main.append(empty('This file has no records yet.'));
  }
}

function missing(section = 'Warlords Hub', href = '/') {
  heading('Page not found', 'content/');
  main.append(link('Back to ' + section, href));
}

async function renderKnowledge(id) {
  if (!id) {
    const pages = await api('/api/knowledge');
    document.title = 'Game structure · Warlords Hub';
    main.append(el('h1', { class: 'page-heading' }, 'Game structure'));
    const groups = new Map();
    for (const page of pages) {
      if (!groups.has(page.area)) groups.set(page.area, []);
      groups.get(page.area).push(page);
    }
    for (const [area, group] of groups) {
      main.append(el('section', { class: 'panel' }, el('h2', {}, area),
        list(group.map(page => [
          link(page.title, '/knowledge/' + page.id),
          page.status === 'draft' ? el('span', { class: 'draft knowledge-draft' }, 'Draft') : null,
        ]))));
    }
    if (!pages.length) main.append(empty('No knowledge pages yet.'));
    return;
  }

  const response = await fetch('/api/knowledge/' + encodeURIComponent(id));
  if (response.status === 404) return missing('Game structure', '/knowledge');
  const page = await response.json();
  if (!response.ok) throw new Error(page.error);
  const path = 'knowledge/' + page.id + '.md';
  main.append(link('Game structure', '/knowledge'));
  heading(page.title, path);
  if (page.status === 'draft') main.append(el('p', { class: 'draft knowledge-draft' }, 'Draft'));
  const article = el('article', { class: 'markdown' });
  // The server generates this HTML from an allow-list.
  article.innerHTML = page.html;
  const titles = [...article.querySelectorAll('h1[id], h2[id], h3[id], h4[id], h5[id], h6[id]')];
  const toc = [];
  for (const title of titles) {
    const label = title.textContent;
    toc.push(link(label, '#' + title.id));
    const controls = el('div', { class: 'section-heading knowledge-heading' });
    title.before(controls);
    controls.append(title, commentButton(path, title.id, page.title + ' > ' + label));
  }
  if (toc.length) main.append(el('nav', { class: 'panel knowledge-toc', 'aria-label': 'On this page' },
    el('h2', {}, 'On this page'), list(toc)));
  main.append(article);
  if (location.hash) {
    titles.find(title => '#' + title.id === location.hash)?.scrollIntoView();
  }
}

async function render() {
  const [area, page, raceId, unitId, ...extra] = location.pathname.split('/').filter(Boolean);
  if (area === 'knowledge') {
    const knowledgePath = /^\/knowledge(?:\/([a-z0-9-]+))?\/?$/.exec(location.pathname);
    return knowledgePath ? renderKnowledge(knowledgePath[1]) : missing('Game structure', '/knowledge');
  }
  if (extra.length) return missing();
  if (area === 'reference' && !unitId) return renderReference(page, raceId);
  const data = await api('/api/content');
  if (!area) {
    heading('Warlords Hub', 'content/');
    main.append(cards([
      { name: 'Game Design', url: '/design' }, { name: 'Level Design', url: '/levels' },
      { name: '3D Models', url: '/models' }, { name: 'Reference: WBC2', url: '/reference' },
      { name: 'Game structure', url: '/knowledge' }, { name: 'Tasks', url: '/tasks' },
    ], item => item.url));
  } else if (area === 'design' && (!page || page === 'races')) {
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
  } else if (area === 'levels' && !raceId) {
    if (!page) {
      heading('Level Design', 'content/worlds/');
      main.append(cards(data.worlds, world => '/levels/' + world.id));
      return;
    }
    const world = data.worlds.find(item => item.id === page);
    if (!world) return missing();
    main.append(link('All worlds', '/levels'));
    heading(world.name, world.path, world.draft);
    main.append(section('Description', world.path, 'description', el('p', {}, world.description)),
      section('Maps', world.path, 'maps', world.maps?.length ? list(world.maps.map(display)) : empty('No maps yet.')));
  } else if (area === 'models' && !unitId) {
    if (!page) {
      heading('3D Models', 'content/models/');
      main.append(cards(data.races, race => '/models/' + race.id));
      return;
    }
    const race = data.races.find(item => item.id === page);
    if (!race) return missing();
    const units = data.units.filter(unit => unit.race === page);
    if (!raceId) {
      main.append(link('All model races', '/models'));
      heading(race.name + ' models', race.path, race.draft);
      main.append(units.length ? cards(units, modelUrl) : empty('No units yet.'));
      return;
    }
    const unit = units.find(item => item.id === raceId);
    if (!unit) return missing();
    main.append(el('div', { class: 'actions' }, link(race.name + ' models', '/models/' + race.id), link('Unit design', unitUrl(unit))));
    heading(unit.name + ' model', unit.path, unit.draft, 'model');
    if (!unit.model) {
      main.append(el('div', { class: 'model-empty' }, empty('No model yet.')));
      return;
    }
    const container = el('div', { class: 'viewer' });
    main.append(container);
    try {
      const { showModel } = await import('/viewer.js');
      await showModel(container, unit.model);
    } catch (error) {
      container.replaceChildren(empty('Unable to show model. ' + error.message));
    }
  } else {
    missing();
  }
}

const currentSection = location.pathname.split('/')[1];
const activeMenu = [...document.querySelectorAll('.main-nav a')]
  .filter(anchor => location.pathname === anchor.pathname || location.pathname.startsWith(anchor.pathname + '/'))
  .sort((a, b) => b.pathname.length - a.pathname.length)[0];
activeMenu?.setAttribute('aria-current', 'page');
main.tabIndex = -1;
document.querySelector('.skip-link').addEventListener('click', () => main.focus());

function focusPage() {
  const anchor = location.hash && document.getElementById(location.hash.slice(1));
  const destination = anchor && main.contains(anchor) ? anchor : main.querySelector('h1');
  if (!destination || document.activeElement !== document.body) return;
  destination.tabIndex = -1;
  destination.focus({ preventScroll: !anchor });
}

refreshFeedback().catch(error => announce(error.message));
if (currentSection === 'tasks') {
  const closed = document.querySelector('#closed-tasks');
  if (closed) {
    const storageKey = 'warlords.tasks.closed.open';
    try {
      closed.open = localStorage.getItem(storageKey) === 'true';
    } catch {
      // The group still works when storage is unavailable.
    }
    // Persist before navigation can discard the queued details toggle event.
    new MutationObserver(() => {
      try {
        localStorage.setItem(storageKey, String(closed.open));
      } catch {
        // The current page keeps the user's selection.
      }
    }).observe(closed, { attributeFilter: ['open'] });
  }
  focusPage();
} else {
  render()
    .catch(error => main.replaceChildren(el('h1', {}, 'Unable to open page'), empty(error.message)))
    .then(focusPage);
}
