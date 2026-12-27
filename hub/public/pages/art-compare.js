import { api } from '../api.js';
import { button, el, main } from '../dom.js';
import { loadArt, mediaUrl, modelUrls } from '../art-data.js';
import { choicesFor, comparisonUrl, entriesOf, isUnitArt, kinds, maxItems, nextPick, picksFrom, racesOf, shows } from '../art-compare.js';
import { mediaPane, modelGroup, openScreen } from '../components/art-screen.js';
import { heading } from '../components/page.js';

let catalog;
let arts;
let picks;
const manifests = new Map(); // race/unit -> promise of its art

function manifest(entry) {
  if (!entry?.art) return null;
  const key = entry.art.race + '/' + entry.art.unit;
  if (!manifests.has(key)) {
    const loading = loadArt(entry.art.race, entry.art.unit);
    loading.catch(() => manifests.delete(key)); // The next change tries again.
    manifests.set(key, loading);
  }
  return manifests.get(key);
}

const showName = id => shows.find(([value]) => value === id)[1];

function select(id, label, options, value, change) {
  const node = el('select', { id }, options);
  node.value = value;
  node.addEventListener('change', () => change(node.value));
  return el('div', { class: 'edit-field' }, el('label', { for: id }, label), node);
}

const option = (value, label, disabled = false) => el('option', { value, ...(disabled ? { disabled: '' } : {}) }, label);

function versionOptions(choices) {
  const groups = [...new Set(choices.map(choice => choice.group))];
  return groups.flatMap(group => {
    const options = choices.filter(choice => choice.group === group).map(choice => option(choice.ref, choice.label));
    return group ? el('optgroup', { label: group }, options) : options;
  });
}

let nextId = 0;

// One item of the comparison. Changing it redraws only its own column, so the
// models beside it stay as they are.
function column(pick, group, { changed, remove }) {
  const id = 'compare-item-' + (nextId += 1);
  const title = el('h3');
  const fields = el('div', { class: 'art-screen-fields' });
  const details = el('details', {}, el('summary', {}, 'Change'), fields);
  const stage = el('div', { class: 'art-screen-slot' });
  const node = el('div', { class: 'art-screen-item', role: 'group' },
    el('div', { class: 'art-screen-title' }, title, button('Remove', remove, { class: 'quiet' })), details, stage);
  let drawing = 0;

  async function draw(focus) {
    const turn = drawing += 1;
    const entries = entriesOf(catalog, arts, pick.race, pick.kind);
    const entry = entries.find(item => item.id === pick.id);
    let art = null;
    let problem = entry ? '' : 'This unit is not in the Hub.';
    try {
      art = await manifest(entry);
    } catch (error) {
      problem = error.message;
    }
    if (turn !== drawing) return; // A newer change is on its way.
    const { choices, lead } = choicesFor(entry ?? {}, art, pick.show);
    const choice = choices.find(item => item.ref === pick.ref) ?? lead;
    const name = entry?.name ?? pick.id;
    const update = field => value => {
      Object.assign(pick, { ref: null, [field]: value });
      if (field === 'race' || field === 'kind') pick.id = entriesOf(catalog, arts, pick.race, pick.kind)[0]?.id ?? '';
      if (!entriesOf(catalog, arts, pick.race, pick.kind).find(item => item.id === pick.id)?.art) pick.show = 'wbc2';
      changed();
      void draw(id + '-' + field);
    };
    const shown = [showName(pick.show), choice?.key ? choice.group + ' ' + choice.label : choice?.label].filter(Boolean).join(' · ');
    title.replaceChildren(name, el('small', { title: shown }, shown));
    fields.replaceChildren(
      select(id + '-race', 'Race', racesOf(catalog, arts).map(race => option(race.id, race.name)), pick.race, update('race')),
      select(id + '-kind', 'Type', kinds.map(([value, label]) => option(value, label)), pick.kind, update('kind')),
      select(id + '-id', 'Name', entries.map(item => option(item.id, item.name)), pick.id, update('id')),
      select(id + '-show', 'Show', shows.map(([value, label]) => {
        const none = !choicesFor(entry ?? {}, art, value).lead;
        return option(value, label + (none ? ' (none yet)' : ''), none);
      }), pick.show, update('show')),
      choices.length > 1 ? select(id + '-ref', 'Version', versionOptions(choices), choice.ref, update('ref')) : '');
    if (focus) document.getElementById(focus)?.focus();
    const media = !choice ? { text: problem || 'No ' + showName(pick.show) + ' of ' + name + ' yet.' }
      : { type: choice.type, url: choice.url ?? (choice.type === 'model' ? modelUrls : mediaUrl)(art, choice.key, choice.version.id, choice.file.name) };
    stage.replaceChildren(mediaPane(media, name + ' ' + showName(pick.show), group));
    group.refresh();
  }
  return { node, details, draw };
}

function openComparison() {
  const group = modelGroup();
  const body = el('div', { class: 'art-screen-body' });
  const columns = [];
  const add = button('Add item', () => append(nextPick(picks), true));

  function changed() {
    history.replaceState(null, '', comparisonUrl(picks));
    columns.forEach(({ node }, index) => node.setAttribute('aria-label', 'Item ' + (index + 1)));
    add.disabled = picks.length >= maxItems;
    // The last one stays: a new item starts from it.
    columns.forEach(({ node }) => { node.querySelector('.art-screen-title button').hidden = columns.length < 2; });
  }
  function append(pick, choosing) {
    if (!picks.includes(pick)) picks.push(pick);
    const item = column(pick, group, { changed, remove() {
      picks.splice(picks.indexOf(pick), 1);
      columns.splice(columns.indexOf(item), 1);
      item.node.remove();
      group.refresh();
      changed();
      add.focus();
    } });
    columns.push(item);
    body.append(item.node);
    item.details.open = choosing;
    changed();
    void item.draw();
  }
  openScreen('Art compare', { tools: [add], body, group });
  picks.forEach(pick => append(pick, false));
}

// Without items in the address: a unit with a model beside its WBC2 reference.
function example() {
  const first = arts.find(entry => entry.stages?.model?.slots) ?? arts[0];
  const race = first?.race ?? racesOf(catalog, arts)[0]?.id;
  const pick = { race, kind: 'units', id: first?.unit ?? entriesOf(catalog, arts, race, 'units')[0]?.id, show: 'wbc2', ref: null };
  return pick.id ? [pick, nextPick([pick])] : [];
}

export default async function render() {
  heading('Art compare');
  [catalog, arts] = await Promise.all([api('/api/catalog').catch(() => null), api('/api/art').then(all => all.filter(isUnitArt))]);
  picks = picksFrom(location.search);
  if (!picks.length) picks = example();
  if (!picks.length) {
    main.append(el('p', { class: 'empty' }, 'There are no units to compare yet.'));
    return;
  }
  main.append(el('p', { class: 'muted' }, 'Put up to ' + maxItems + ' units or buildings side by side: the WBC2 reference, our 3D models, concepts, views, pictures of the game and animations. ',
    'The address keeps the comparison, so it can be saved or shared.'),
  el('p', { class: 'actions' }, button('Open the comparison', openComparison)));
  openComparison();
}
