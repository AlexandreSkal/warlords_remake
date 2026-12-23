import { button, el, empty, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { api } from '../api.js';
import {
  approve, catalogUnit, deleteArt, frameButtons, loadArt, mediaUrl, primaryFile, requestVersion, stages, upload, versionMedia,
} from '../art-data.js';

const shown = new Map();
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

// The newest version when it still waits next to an approved one, or null.
// A version its author already rejected is not put forward.
function waitingVersion(slot) {
  const latest = slot?.versions.at(-1);
  return slot?.approved && latest && latest.id !== slot.approved && latest.verdict?.result !== 'hard_fail' ? latest : null;
}

function versionLabel(slot, version) {
  const tags = [];
  if (version.id === slot.approved) tags.push('Approved');
  if (version === slot.versions.at(-1) && version.id !== slot.approved) tags.push('Latest');
  if (!tags.length) tags.push('Older');
  return version.id + ' · ' + tags.join(' · ');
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

function historyList(key, slot, errorBox) {
  const items = [...slot.versions].reverse().map(version => {
    const file = primaryFile(version, key.split('/')[0]);
    const thumb = file?.kind === 'image'
      ? el('img', { class: 'art-thumb', src: mediaUrl(art, key, version.id, file.name), alt: '', loading: 'lazy' }) : null;
    const canApprove = version.id !== slot.approved && version.verdict?.result !== 'hard_fail';
    return el('li', {}, thumb, el('div', {},
      el('strong', {}, versionLabel(slot, version)), details(version),
      el('div', { class: 'actions' },
        button('Show ' + version.id, () => { shown.set(key, version.id); draw(); }, { class: 'quiet' }),
        canApprove ? button('Approve ' + version.id, () => act(() => approve(art, key, version.id), errorBox), { class: 'quiet' }) : null,
        button('Delete ' + version.id, () => confirmDelete('Delete ' + key + ' ' + version.id + '?',
          () => deleteArt(art, key, version.id), errorBox), { class: 'quiet danger' }))));
  });
  return el('ul', { class: 'art-history', 'aria-label': 'Versions of ' + key }, items);
}

function slotCard(key, slot) {
  const name = key.split('/')[1];
  const latest = slot.versions.at(-1);
  const version = slot.versions.find(entry => entry.id === shown.get(key)) ??
    slot.versions.find(entry => entry.id === slot.approved) ?? latest;
  const errorBox = el('div');
  // Both versions show until the owner decides; History can still show one alone.
  const showsApproved = version && version.id === slot.approved;
  const waiting = showsApproved ? waitingVersion(slot) : null;
  const rejected = showsApproved && !waiting && latest.id !== slot.approved
    ? el('p', { class: 'art-waiting' }, latest.id + ' failed its own check and is only in History.') : null;
  // Requests and uploads are about the newest version on screen.
  const current = waiting ?? version;
  const figure = (entry, state) => el('figure', { 'aria-label': state + ' ' + entry.id },
    el('h4', { class: 'art-version' }, versionLabel(slot, entry)),
    versionMedia(art, key, entry, name + ' ' + entry.id), details(entry),
    entry === waiting ? el('p', { class: 'art-waiting' }, entry.id + ' is waiting for review. ',
      button('Approve ' + entry.id, () => act(() => approve(art, key, entry.id), errorBox))) : null);
  const approveShown = version && version.id !== slot.approved && version.verdict?.result !== 'hard_fail'
    ? button('Approve ' + version.id, () => act(() => approve(art, key, version.id), errorBox)) : null;
  const request = requestForm(key, current, errorBox);
  const history = openHistory.has(key) ? historyList(key, slot, errorBox) : null;
  const requests = slot.requests.length ? el('ul', { class: 'art-requests', 'aria-label': 'Requests for ' + key },
    slot.requests.map(entry => el('li', {}, entry.note + ' · ' + (entry.closedBy ? 'done in ' + entry.closedBy : 'open')))) : null;
  return el('article', { class: waiting ? 'art-slot art-slot-review' : 'art-slot', 'aria-label': key },
    el('div', { class: 'section-heading' }, el('h3', {}, name),
      el('span', { class: 'status-badge art-status-' + slot.status }, 'Status: ' + slot.status)),
    waiting ? el('div', { class: 'art-review-pair' }, figure(version, 'Approved'), figure(waiting, 'Waiting for review'))
      : version ? [el('h4', { class: 'art-version' }, versionLabel(slot, version)),
      versionMedia(art, key, version, name + ' ' + version.id), details(version)] : empty('No versions yet.'),
    rejected, requests,
    el('div', { class: 'actions' },
      approveShown,
      button('History (' + slot.versions.length + ')', () => {
        if (openHistory.has(key)) openHistory.delete(key); else openHistory.add(key);
        draw();
      }, { class: 'quiet', 'aria-expanded': String(openHistory.has(key)) }),
      button('Compare', () => compare(key, slot), { class: 'quiet', ...(slot.versions.length < 2 && !wbc2 ? { disabled: '' } : {}) }),
      button('Request new version', () => {
        request.hidden = !request.hidden;
        if (!request.hidden) request.querySelector('textarea').focus();
      }, { class: 'quiet' }),
      button('Delete slot', () => confirmDelete('Delete the slot ' + key + ' and its ' + slot.versions.length + ' version(s)?',
        () => deleteArt(art, key), errorBox), { class: 'quiet danger' })),
    request, history,
    el('details', { class: 'art-upload-box' }, el('summary', {}, 'Upload a new version'), uploadForm(key, slot, current, errorBox)),
    errorBox);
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

// Compare two versions of a slot, or a version with the WBC2 original portrait.
function compare(key, slot, start = {}) {
  const original = wbc2 && { id: 'WBC2', files: [{ name: 'wbc2', kind: 'image' }], original: true };
  const choices = [...(original ? [original] : []), ...slot.versions];
  const ids = choices.map(version => version.id);
  const latest = slot.versions.at(-1)?.id;
  let left = start.left ?? (slot.versions.length < 2 ? ids[0] : slot.approved && slot.approved !== latest ? slot.approved : slot.versions.at(-2).id);
  let right = start.right ?? latest;
  let mode = 'side';
  const dialog = el('dialog', { class: 'art-compare', 'aria-label': 'Compare ' + key });
  const picker = (label, value, change) => {
    const id = 'compare-' + label.toLowerCase();
    const select = el('select', { id }, ids.map(id => el('option', { value: id }, id === 'WBC2' ? 'WBC2 original' : id)));
    select.value = value;
    select.addEventListener('change', () => change(select.value));
    return el('span', { class: 'edit-field' }, el('label', { for: id }, label), select);
  };
  const urlFor = (version, file) => version.original ? wbc2.url : mediaUrl(art, key, version.id, file.name);
  const body = el('div', { class: 'compare-body' });
  const draw = () => {
    const versions = [left, right].map(id => choices.find(version => version.id === id));
    const files = versions.map(version => primaryFile(version, key.split('/')[0]));
    const urls = versions.map((version, index) => files[index] && urlFor(version, files[index]));
    const names = ['Left ' + left, 'Right ' + right];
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
      const fps = versions.find(version => !version.original)?.tool?.fps ?? 24;
      const steps = videos.map(video => frameButtons(video, fps));
      body.replaceChildren(el('div', { class: 'compare-pair' }, videos.map((video, index) =>
        el('figure', {}, video, el('figcaption', {}, names[index])))),
      el('div', { class: 'actions' },
        button('Play both', () => videos.forEach(video => { video.currentTime = 0; void video.play(); })),
        button('Pause both', () => videos.forEach(video => video.pause()), { class: 'quiet' }),
        button('Previous frame', () => steps.forEach(([previous]) => previous.click()), { class: 'quiet' }),
        button('Next frame', () => steps.forEach(([, next]) => next.click()), { class: 'quiet' })));
    } else {
      body.replaceChildren(el('div', { class: 'compare-pair' }, versions.map((version, index) => version.original
        ? el('figure', {}, el('img', { src: wbc2.url, alt: names[index], class: 'art-original' }),
          el('figcaption', {}, 'WBC2 original · ' + wbc2.name + ' (' + wbc2.code + ')'))
        : el('figure', {}, versionMedia(art, key, version, names[index]), el('figcaption', {}, versionLabel(slot, version)), details(version)))));
    }
  };
  dialog.append(
    el('div', { class: 'section-heading' }, el('h2', {}, 'Compare ' + key),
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

const approvedOf = slot => slot && slot.versions.find(version => version.id === slot.approved);

// The whole unit at a glance: assembled model, full character concept and the WBC2 original.
function fullUnit() {
  const figures = [];
  if (wbc2) {
    figures.push(el('figure', { class: 'art-full-item' }, el('img', { src: wbc2.url, alt: 'WBC2 original', class: 'art-original' }),
      el('figcaption', {}, 'WBC2 original (' + wbc2.code + ')')));
  }
  // Every assembled model slot (assembled, assembled-t2, ...) shows, one per gear tier.
  const assembled = Object.keys(art.slots).filter(key => /^model\/assembled(-|$)/.test(key)).sort()
    .map(key => [key, 'Assembled model' + (key === 'model/assembled' ? '' : ' · ' + key.slice('model/assembled-'.length))]);
  for (const [key, label] of [['concept/character', 'Character concept'], ...assembled]) {
    const version = approvedOf(art.slots[key]);
    if (!version) continue;
    figures.push(el('figure', { class: 'art-full-item' }, versionMedia(art, key, version, label),
      el('figcaption', {}, label + ' · ' + version.id + ' · Approved')));
    const waiting = waitingVersion(art.slots[key]);
    if (waiting) {
      figures.push(el('figure', { class: 'art-full-item art-full-waiting' },
        versionMedia(art, key, waiting, label + ' waiting for review'),
        el('figcaption', {}, label + ' · ' + waiting.id + ' · Waiting for review')));
    }
  }
  const target = ['model/assembled', 'concept/character', 'concept/body'].find(key => approvedOf(art.slots[key]));
  return el('section', { class: 'panel art-full', 'aria-label': 'Full unit' },
    el('h2', {}, 'Full unit'),
    figures.length > (wbc2 ? 1 : 0) ? null
      : el('p', { class: 'empty' }, 'No assembled model or character concept approved yet. Add a model/assembled or concept/character slot.'),
    el('div', { class: 'art-full-grid' }, figures),
    wbc2 && target ? el('div', { class: 'actions' }, button('Compare with WBC2', () =>
      compare(target, art.slots[target], { left: 'WBC2', right: art.slots[target].approved }))) : null);
}

function draw() {
  const focused = document.activeElement?.closest?.('article')?.getAttribute('aria-label');
  page.replaceChildren(fullUnit(), ...stages.map(([stage, label]) => {
    const keys = Object.keys(art.slots).filter(key => key.startsWith(stage + '/')).sort();
    return el('section', { class: 'panel art-stage', 'aria-label': label },
      el('h2', {}, label),
      keys.length ? el('div', { class: 'art-slots' }, keys.map(key => slotCard(key, art.slots[key])))
        : empty('No ' + label.toLowerCase() + ' slots yet.'),
      el('details', { class: 'art-add-wrap', ...(keys.length ? {} : { open: '' }) },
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
