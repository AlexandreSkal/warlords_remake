import { el, empty, link, main } from '../dom.js';
import { heading } from '../components/page.js';
import { standardUrl, standardWarning } from '../components/unit-standard.js';
import { allStyles, stylePicker } from '../components/style-picker.js';
import { chosenStyle, inStyle, missingIn } from '../building-styles.js';
import { isUnitArt } from '../art-compare.js';
import { artUrl, createArt, lightPicture, stages } from '../art-data.js';

function field(label, name, value = '', attrs = {}) {
  const id = 'new-art-' + name;
  return el('div', { class: 'edit-field' }, el('label', { for: id }, label),
    el('input', { id, name, value, required: '', autocomplete: 'off', ...attrs }));
}

function createForm() {
  const params = new URLSearchParams(location.search);
  const error = el('p', { class: 'field-error', role: 'alert' });
  const form = el('form', { 'aria-label': 'New art', class: 'panel edit-form' },
    el('h2', {}, 'New art'),
    el('p', { class: 'muted' }, 'Use the race and the id from the design (for example dwarves and dwarf-infantry).'),
    field('Race', 'race', params.get('race') ?? '', { pattern: '[a-z0-9]+(-[a-z0-9]+)*' }),
    el('div', { class: 'edit-field' }, el('label', { for: 'new-art-kind' }, 'Type'),
      el('select', { id: 'new-art-kind', name: 'kind' }, el('option', { value: 'unit' }, 'Unit'), el('option', { value: 'building' }, 'Building'))),
    field('Id', 'unit', params.get('unit') ?? '', { pattern: '[a-z0-9]+(-[a-z0-9]+)*' }),
    field('Name', 'name', params.get('name') ?? ''),
    params.get('unitId') ? el('input', { type: 'hidden', name: 'unitId', value: params.get('unitId') }) : null,
    el('button', { type: 'submit' }, 'Create'), error);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form));
    if (data.kind === 'unit') delete data.kind; // art without a kind is of a unit
    try {
      await createArt(data);
      location.assign(artUrl(data.race, data.unit));
    } catch (failure) {
      error.replaceChildren(failure.message, ' ',
        failure.existing ? link('Open it', artUrl(failure.existing.race, failure.existing.unit)) : '');
    }
  });
  return form;
}

export default async function render() {
  heading('Art pipeline');
  main.append(el('p', { class: 'muted' },
    'Concept, views, 3D model, rig and animation for every unit and building, with the approved version and the full history. ',
    'Every unit follows the ten steps of the ', link('Art flow', standardUrl), '; buildings have their own.'));
  const warning = await standardWarning();
  if (warning) main.append(warning);
  const response = await fetch('/api/art');
  const units = await response.json();
  if (response.ok) units.splice(0, units.length, ...units.filter(isUnitArt));
  if (!response.ok) {
    main.append(el('p', { role: 'alert' }, units?.error ?? 'Could not load art.'), createForm());
    return;
  }
  if (!units.length) main.append(empty('No unit art yet.'));
  else {
    const header = el('tr', {}, el('th', { scope: 'col' }, 'Unit'), el('th', { scope: 'col' }, 'Cover'), el('th', { scope: 'col' }, 'Steps'),
      stages.map(([, label]) => el('th', { scope: 'col' }, label)), el('th', { scope: 'col' }, 'Requests'));
    const styles = await allStyles().catch(() => ({}));
    const row = entry => el('tr', {},
      el('th', { scope: 'row' }, link(entry.name, artUrl(entry.race, entry.unit)), el('br'), el('small', {}, entry.race + (entry.styleName ? ' · ' + entry.styleName : ''))),
      el('td', {}, entry.cover ? el('img', { class: 'art-cover', src: entry.cover, ...lightPicture(entry.cover, entry.coverHash, '4.5rem', [160, 480]), alt: entry.name + ' cover', loading: 'lazy' }) : '—'),
      el('td', {}, entry.steps ? [el('strong', {}, entry.steps.done + ' of ' + entry.steps.total), ' ', el('br'),
        el('small', {}, entry.steps.next ? 'Next: ' + entry.steps.next : 'All done')] : '—'),
      entry.error ? el('td', { colspan: String(stages.length), class: 'field-error' }, entry.error)
        : stages.map(([id]) => el('td', {}, id + ' ' + entry.stages[id].approved + '/' + entry.stages[id].slots)),
      el('td', entry.openRequests ? {} : { class: 'nothing' }, entry.openRequests ? entry.openRequests + ' open' : '—'));
    const body = el('tbody');
    // The same row, with nothing in it but the way to start (T369).
    const missingRow = (entry, style) => el('tr', { class: 'nothing' },
      el('th', { scope: 'row' }, link(entry.name, artUrl(entry.race, entry.unit) + '?style=' + style), el('br'), el('small', {}, entry.race)),
      el('td', { colspan: String(stages.length + 3) }, 'Not made in this style yet. It exists in ' + entry.styleName + '.'));
    const draw = style => body.replaceChildren(...inStyle(units, styles, style).map(row),
      ...missingIn(units, styles, style).map(entry => missingRow(entry, style)));
    const known = [...new Map(Object.values(styles).flat().map(style => [style.id, style])).values()];
    const asked = chosenStyle();
    const first = known.some(style => style.id === asked) ? asked : '';
    draw(first);
    if (known.length) main.append(stylePicker(known, first, draw, { all: true }));
    main.append(el('div', { class: 'table-wrap' }, el('table', { 'aria-label': 'Unit art', class: 'art-table' },
      el('thead', {}, header), body)));
  }
  main.append(createForm());
}
