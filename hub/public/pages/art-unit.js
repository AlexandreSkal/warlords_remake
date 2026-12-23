import { button, el, empty, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { api } from '../api.js';
import {
  approve, catalogUnit, deleteArt, frameButtons, loadArt, mediaUrl, primaryFile, requestVersion, stages, upload, versionMedia,
} from '../art-data.js';

const shown = new Map(); // card key -> id of the version picked in its dropdown
const openHistory = new Set();
let art;
let wbc2 = null; // { url, code, name } of the matching WBC2 unit portrait
const page = el('div');

// Ask before deleting; the server moves the files to its trash.
function confirmDelete(message, task, errorBox) {
  if (!window.confirm(message + ' The files go to the trash folder.')) return;
  void act(task, errorBox);
}

function status(message) {
  return el('p', { class: 'field-error', role: 'alert' }, message);
}

async function act(task, errorBox) {
  try {
    art = await task();
    draw();
  } catch (error) {
    errorBox.replaceChildren(status(error.message));
  }
}

const emptySlot = { approved: null, status: 'missing', requests: [], versions: [] };
// Slots that are another tier (axe-t2) or a Tripo take (attack-tripo) of an
// item belong to that item's card (T147). Other names, like attack-leap, are
// items of their own.
const variantPattern = /^(.+)-(t\d+|tripo)$/;
const failed = version => version.verdict?.result === 'hard_fail';

// { key, slot, entries } per item of a stage. Entries are its versions, tier 1
// first and newest first inside a tier, each with the slot it lives in.
function cardFor(key) {
  const keys = [key, ...Object.keys(art.slots)
    .filter(other => variantPattern.exec(other)?.[1] === key)
    .sort((a, b) => a.endsWith('-tripo') - b.endsWith('-tripo') || a.localeCompare(b, 'en', { numeric: true }))];
  const tiers = keys.some(other => /-t\d+$/.test(other) && other !== key);
  const entries = keys.flatMap(slotKey => {
    const slot = art.slots[slotKey] ?? emptySlot;
    const suffix = slotKey === key ? '' : variantPattern.exec(slotKey)[2];
    const group = suffix === 'tripo' ? 'Tripo take' : suffix ? 'Tier ' + suffix.slice(1)
      : tiers ? 'Tier 1' : keys.length > 1 ? 'Main' : '';
    return [...slot.versions].reverse().map(version => ({
      key: slotKey, slot, version, group,
      id: (suffix ? suffix + '-' : '') + version.id,
      title: (suffix ? group + ' · ' : '') + version.id,
    }));
  });
  return { key, slot: art.slots[key] ?? emptySlot, entries };
}

// The picked version, or the newest one that did not fail its own check.
function currentEntry(card) {
  return card.entries.find(entry => entry.id === shown.get(card.key))
    ?? card.entries.find(entry => !failed(entry.version)) ?? card.entries[0] ?? null;
}

const isApproved = entry => entry.version.id === entry.slot.approved;

function entryLabel(entry) {
  const tags = [];
  if (isApproved(entry)) tags.push('Approved');
  else if (entry.version === entry.slot.versions.at(-1)) tags.push('Latest');
  else tags.push('Older');
  return entry.title + ' · ' + tags.join(' · ');
}

function details(version) {
  const parts = [new Date(version.created).toLocaleString(), version.author];
  if (version.basedOn) parts.push('from ' + version.basedOn);
  return el('div', { class: 'art-details' },
    el('small', {}, parts.filter(Boolean).join(' · ')),
    version.note ? el('p', {}, version.note) : null,
    version.verdict ? el('p', { class: 'verdict-' + version.verdict.result },
      version.verdict.result + (version.verdict.reason ? ': ' + version.verdict.reason : '')) : null,
    version.tool ? el('small', { class: 'art-tool' }, Object.entries(version.tool)
      .map(([key, value]) => key + ': ' + (typeof value === 'object' ? JSON.stringify(value) : value)).join(' · ')) : null);
}

function fileField(id) {
  return el('div', { class: 'edit-field' }, el('label', { for: id }, 'File'),
    el('input', { id, type: 'file', required: '', accept: '.png,.jpg,.jpeg,.webp,.mp4,.webm,.glb,.fbx,.blend,.obj,.zip,.pdf,.json,.txt,.md' }));
}

function noteField(id, label = 'Note') {
  return el('div', { class: 'edit-field' }, el('label', { for: id }, label), el('input', { id, autocomplete: 'off' }));
}

function uploadForm(key, slot, version, errorBox) {
  const prefix = 'upload-' + key.replace('/', '-');
  const latest = slot.versions.at(-1);
  const appendable = latest && latest.id !== slot.approved;
  const append = appendable ? el('input', { id: prefix + '-append', type: 'checkbox' }) : null;
  const form = el('form', { 'aria-label': 'Upload a new version of ' + key, class: 'art-upload' },
    fileField(prefix + '-file'), noteField(prefix + '-note'),
    append ? el('div', { class: 'art-check' }, append,
      el('label', { for: prefix + '-append' }, ' Add to ' + latest.id + ' instead of a new version')) : null,
    el('button', { type: 'submit' }, 'Upload'));
  form.addEventListener('submit', event => {
    event.preventDefault();
    const [file] = form.querySelector('input[type=file]').files;
    if (!file) return;
    const note = form.querySelector('#' + prefix + '-note').value;
    void act(() => upload(art, key, file, append?.checked ? { version: latest.id } : { note, basedOn: version?.id }), errorBox);
  });
  return form;
}

function requestForm(key, version, errorBox) {
  const id = 'request-' + key.replace('/', '-');
  const form = el('form', { 'aria-label': 'Request a new version of ' + key, class: 'art-request', hidden: '' },
    el('label', { for: id }, 'What should change?'), el('textarea', { id, required: '', rows: '3' }),
    el('button', { type: 'submit' }, 'Send request'));
  form.addEventListener('submit', event => {
    event.preventDefault();
    void act(() => requestVersion(art, key, form.querySelector('textarea').value, version?.id), errorBox);
  });
  return form;
}

function approveButton(entry, errorBox, options) {
  return isApproved(entry) || failed(entry.version) ? null
    : button('Approve ' + entry.title, () => act(() => approve(art, entry.key, entry.version.id), errorBox), options);
}

function historyList(card, show, errorBox) {
  const items = card.entries.map(entry => {
    const { key, version } = entry;
    const file = primaryFile(version, key.split('/')[0]);
    const thumb = file?.kind === 'image'
      ? el('img', { class: 'art-thumb', src: mediaUrl(art, key, version.id, file.name), alt: '', loading: 'lazy' }) : null;
    return el('li', {}, thumb, el('div', {},
      el('strong', {}, entryLabel(entry)), details(version),
      el('div', { class: 'actions' },
        button('Show ' + entry.title, () => show(entry.id), { class: 'quiet' }),
        approveButton(entry, errorBox, { class: 'quiet' }),
        button('Delete ' + entry.title, () => confirmDelete('Delete ' + key + ' ' + version.id + '?',
          () => deleteArt(art, key, version.id), errorBox), { class: 'quiet danger' }))));
  });
  return el('ul', { class: 'art-history', 'aria-label': 'Versions of ' + card.key }, items);
}

// Lists every version of the card; tiers become groups.
function versionPicker(card, current, show) {
  const id = 'version-' + card.key.replace('/', '-');
  const groups = [...new Set(card.entries.map(entry => entry.group))];
  const options = group => card.entries.filter(entry => entry.group === group)
    .map(entry => el('option', { value: entry.id }, entryLabel(entry)));
  const select = el('select', { id }, groups.length > 1
    ? groups.map(group => el('optgroup', { label: group }, options(group))) : options(groups[0]));
  select.value = current.id;
  select.addEventListener('change', () => show(select.value));
  return el('div', { class: 'art-picker' }, el('label', { for: id }, 'Version'), select);
}

// One line on where the shown version stands, when it is not the approved one.
function reviewLine(entry) {
  if (isApproved(entry)) return null;
  const { slot, version } = entry;
  const state = failed(version) ? 'failed its own check.'
    : version === slot.versions.at(-1) ? 'is waiting for review.' : 'is an older version.';
  return el('p', { class: 'art-waiting' }, entry.title + ' ' + state + (slot.approved ? ' Approved: ' + slot.approved + '.' : ''));
}

function itemCard(cardKey) {
  const card = cardFor(cardKey);
  const name = cardKey.split('/')[1];
  const entry = currentEntry(card);
  // Status, requests and uploads are about the slot of the version on screen.
  const { key, slot } = entry ?? card;
  const version = entry?.version;
  const errorBox = el('div');
  let node;
  // Redraws this card only, so videos and 3D views in other cards keep running.
  const redraw = focus => {
    const next = itemCard(cardKey);
    node.replaceWith(next);
    next.querySelector(focus)?.focus();
  };
  const show = id => { shown.set(cardKey, id); redraw('.art-picker select'); };
  const request = requestForm(key, version, errorBox);
  const isOpen = openHistory.has(cardKey);
  const requests = slot.requests.length ? el('ul', { class: 'art-requests', 'aria-label': 'Requests for ' + key },
    slot.requests.map(item => el('li', {}, item.note + ' · ' + (item.closedBy ? 'done in ' + item.closedBy : 'open')))) : null;
  node = el('article', { class: 'art-slot', 'aria-label': cardKey },
    el('div', { class: 'section-heading' }, el('h3', {}, name),
      el('span', { class: 'status-badge art-status-' + slot.status }, 'Status: ' + slot.status)),
    !entry ? empty('Not made yet.') : [
      card.entries.length > 1 ? versionPicker(card, entry, show) : el('h4', { class: 'art-version' }, entryLabel(entry)),
      versionMedia(art, key, version, name + ' ' + entry.title), details(version), reviewLine(entry)],
    requests,
    entry ? el('div', { class: 'actions' },
      approveButton(entry, errorBox),
      button('History (' + card.entries.length + ')', () => {
        if (isOpen) openHistory.delete(cardKey); else openHistory.add(cardKey);
        redraw('.art-history-toggle');
      }, { class: 'quiet art-history-toggle', 'aria-expanded': String(isOpen) }),
      button('Compare', () => compare(card, entry), { class: 'quiet', ...(card.entries.length < 2 && !wbc2 ? { disabled: '' } : {}) }),
      button('Request new version', () => {
        request.hidden = !request.hidden;
        if (!request.hidden) request.querySelector('textarea').focus();
      }, { class: 'quiet' }),
      button('Delete slot', () => confirmDelete('Delete the slot ' + key + ' and its ' + slot.versions.length + ' version(s)?',
        () => deleteArt(art, key), errorBox), { class: 'quiet danger' })) : null,
    entry ? request : null, isOpen && entry ? historyList(card, show, errorBox) : null,
    el('details', { class: 'art-upload-box' }, el('summary', {}, entry ? 'Upload a new version' : 'Upload the first version'),
      uploadForm(key, slot, version, errorBox)),
    errorBox);
  return node;
}

function addSlotForm(stage, label) {
  const prefix = 'add-' + stage;
  const errorBox = el('div');
  const form = el('form', { 'aria-label': 'Add a ' + stage + ' slot', class: 'art-add' },
    el('h3', {}, 'Add a ' + label.toLowerCase() + ' slot'),
    el('div', { class: 'edit-field' }, el('label', { for: prefix + '-slot' }, 'Slot name'),
      el('input', { id: prefix + '-slot', required: '', pattern: '[a-z0-9]+(-[a-z0-9]+)*', autocomplete: 'off',
        placeholder: stage === 'animation' ? 'walk' : stage === 'concept' ? 'helmet' : 'body' })),
    fileField(prefix + '-file'), noteField(prefix + '-note'), el('button', { type: 'submit' }, 'Upload'), errorBox);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const [file] = form.querySelector('input[type=file]').files;
    const slot = form.querySelector('#' + prefix + '-slot').value;
    if (!file) return;
    void act(() => upload(art, stage + '/' + slot, file, { note: form.querySelector('#' + prefix + '-note').value }), errorBox);
  });
  return form;
}

// Compare two versions of a card (any tier), or a version with the WBC2 original portrait.
function compare(card, current, withOriginal = false) {
  const original = wbc2 && { id: 'WBC2', title: 'WBC2', original: true, version: { files: [{ name: 'wbc2', kind: 'image' }] } };
  const choices = [...(original ? [original] : []), ...card.entries];
  // Against the approved version of the same tier, else the one before it, else anything there is.
  const others = card.entries.filter(entry => entry !== current);
  const siblings = others.filter(entry => entry.key === current.key);
  let left = (withOriginal ? original : siblings.find(isApproved) ?? siblings[0] ?? original ?? others[0]).id;
  let right = current.id;
  let mode = 'side';
  const dialog = el('dialog', { class: 'art-compare', 'aria-label': 'Compare ' + card.key });
  const picker = (label, value, change) => {
    const id = 'compare-' + label.toLowerCase();
    const select = el('select', { id }, choices.map(choice => el('option', { value: choice.id }, choice.original ? 'WBC2 original' : choice.title)));
    select.value = value;
    select.addEventListener('change', () => change(select.value));
    return el('span', { class: 'edit-field' }, el('label', { for: id }, label), select);
  };
  const body = el('div', { class: 'compare-body' });
  const draw = () => {
    const sides = [left, right].map(id => choices.find(choice => choice.id === id));
    const stage = card.key.split('/')[0];
    const files = sides.map(side => primaryFile(side.version, stage));
    const urls = sides.map((side, index) => files[index]
      && (side.original ? wbc2.url : mediaUrl(art, side.key, side.version.id, files[index].name)));
    const names = ['Left ' + sides[0].title, 'Right ' + sides[1].title];
    const kind = files[0]?.kind === files[1]?.kind ? files[0]?.kind : 'mixed';
    if (kind === 'image' && mode === 'wipe') {
      const top = el('img', { src: urls[1], alt: names[1], class: 'wipe-top' });
      const slider = el('input', { type: 'range', min: '0', max: '100', value: '50', 'aria-label': 'Wipe position' });
      const apply = () => { top.style.clipPath = 'inset(0 0 0 ' + slider.value + '%)'; };
      slider.addEventListener('input', apply);
      apply();
      body.replaceChildren(el('div', { class: 'wipe' }, el('img', { src: urls[0], alt: names[0] }), top), slider);
    } else if (kind === 'video') {
      const videos = urls.map((url, index) => el('video', { src: url, muted: '', loop: '', playsinline: '', preload: 'auto', 'aria-label': names[index] }));
      videos.forEach(video => { video.muted = true; });
      const fps = sides.find(side => !side.original)?.version.tool?.fps ?? 24;
      const steps = videos.map(video => frameButtons(video, fps));
      body.replaceChildren(el('div', { class: 'compare-pair' }, videos.map((video, index) =>
        el('figure', {}, video, el('figcaption', {}, names[index])))),
      el('div', { class: 'actions' },
        button('Play both', () => videos.forEach(video => { video.currentTime = 0; void video.play(); })),
        button('Pause both', () => videos.forEach(video => video.pause()), { class: 'quiet' }),
        button('Previous frame', () => steps.forEach(([previous]) => previous.click()), { class: 'quiet' }),
        button('Next frame', () => steps.forEach(([, next]) => next.click()), { class: 'quiet' })));
    } else {
      body.replaceChildren(el('div', { class: 'compare-pair' }, sides.map((side, index) => side.original
        ? el('figure', {}, el('img', { src: wbc2.url, alt: names[index], class: 'art-original' }),
          el('figcaption', {}, 'WBC2 original · ' + wbc2.name + ' (' + wbc2.code + ')'))
        : el('figure', {}, versionMedia(art, side.key, side.version, names[index]), el('figcaption', {}, entryLabel(side)), details(side.version)))));
    }
  };
  dialog.append(
    el('div', { class: 'section-heading' }, el('h2', {}, 'Compare ' + card.key),
      button('Close', () => dialog.close(), { class: 'quiet' })),
    el('div', { class: 'actions' },
      picker('Left', left, value => { left = value; draw(); }),
      picker('Right', right, value => { right = value; draw(); }),
      button('Side by side', () => { mode = 'side'; draw(); }, { class: 'quiet' }),
      button('Wipe', () => { mode = 'wipe'; draw(); }, { class: 'quiet' })),
    body);
  dialog.addEventListener('close', () => dialog.remove());
  document.body.append(dialog);
  draw();
  dialog.showModal();
}

// Items shown at the top of the page instead of in their stage section.
const unitItems = ['concept/character', 'model/assembled'];

// The whole unit at a glance: the WBC2 original, the character concept and the assembled model.
function fullUnit() {
  const keys = unitItems.filter(key => cardFor(key).entries.length);
  const target = [...unitItems].reverse().concat('concept/body').find(key => cardFor(key).entries.length);
  return el('section', { class: 'panel art-full', 'aria-label': 'Full unit' },
    el('h2', {}, 'Full unit'),
    keys.length ? null : empty('No assembled model or character concept yet.'),
    el('div', { class: 'art-slots' },
      wbc2 ? el('figure', { class: 'art-slot art-full-item' }, el('h3', {}, 'WBC2 original'),
        el('img', { src: wbc2.url, alt: 'WBC2 original', class: 'art-original' }),
        el('figcaption', {}, wbc2.name + ' (' + wbc2.code + ')')) : null,
      keys.map(itemCard)),
    wbc2 && target ? el('div', { class: 'actions' }, button('Compare with WBC2', () => {
      const card = cardFor(target);
      compare(card, currentEntry(card), true);
    })) : null);
}

// Concepts of the whole unit (the character, or option-a to choose from) are not parts to model.
const wholeUnit = /^concept\/(character|option-[a-z0-9]+)$/;

const byItem = (a, b) => b.endsWith('/body') - a.endsWith('/body') || a.localeCompare(b);

// The items of a stage, body first. Views and Model also list the concept
// items that have nothing there yet, so a missing one is visible.
function stageItems(stage) {
  const slots = Object.keys(art.slots);
  const items = slots.filter(key => key.startsWith(stage + '/'));
  if (stage === 'views' || stage === 'model') {
    items.push(...slots.filter(key => key.startsWith('concept/') && !wholeUnit.test(key)).map(key => stage + '/' + key.split('/')[1]));
  }
  // A tier whose tier-1 item does not exist keeps its own card.
  const known = new Set(items);
  const owner = key => { const base = variantPattern.exec(key)?.[1]; return known.has(base) ? base : key; };
  return [...new Set(items.map(owner))].filter(key => !unitItems.includes(key)).sort(byItem);
}

function draw() {
  const focused = document.activeElement?.closest?.('article')?.getAttribute('aria-label');
  page.replaceChildren(fullUnit(), ...stages.map(([stage, label]) => {
    const keys = stageItems(stage);
    const above = unitItems.some(key => key.startsWith(stage + '/') && cardFor(key).entries.length);
    return el('section', { class: 'panel art-stage', 'aria-label': label },
      el('h2', {}, label),
      keys.length ? el('div', { class: 'art-slots' }, keys.map(itemCard))
        : empty(above ? 'Shown in Full unit above.' : 'No ' + label.toLowerCase() + ' slots yet.'),
      el('details', { class: 'art-add-wrap', ...(keys.length || above ? {} : { open: '' }) },
        el('summary', {}, 'Add a slot'), addSlotForm(stage, label)));
  }));
  if (focused) page.querySelector('article[aria-label="' + focused + '"] button')?.focus();
}

export default async function render({ race, unit }) {
  art = await loadArt(race, unit);
  if (!art) {
    missing('Art pipeline', '/production/art');
    main.append(el('p', {}, link('Start art for this unit', '/production/art?race=' + race + '&unit=' + unit)));
    return;
  }
  heading(art.name + ' · Art');
  const catalog = await api('/api/catalog').catch(() => null);
  const entry = catalogUnit(catalog, art);
  wbc2 = entry?.icon ? { url: '/reference-assets/' + entry.icon, code: entry.code ?? entry.id.toUpperCase(), name: entry.name } : null;
  const errorBox = el('div');
  main.append(el('p', { class: 'actions' }, link('All unit art', '/production/art'), ' ',
    entry ? link('Unit page', '/races/' + art.race + '/units/' + entry.id) : null, ' ',
    button('Delete this unit art', () => {
      if (!window.confirm('Delete all art of ' + art.name + '? The files go to the trash folder.')) return;
      deleteArt(art).then(() => location.assign('/production/art'), error => errorBox.replaceChildren(status(error.message)));
    }, { class: 'quiet danger' })), errorBox, page);
  draw();
}
