// Client helpers for the unit art pipeline (T129).
import { button, el, link } from './dom.js';

export const stages = [
  ['concept', 'Concept'], ['views', 'Views'], ['model', 'Model'], ['rig', 'Rig'], ['animation', 'Animation'],
];

export const artUrl = (race, unit) => '/production/art/' + race + '/' + unit;

// The genealogy canvas; `ref` ('concept/axe@v001') opens it on that version.
export const treeUrl = (art, ref) => artUrl(art.race, art.unit) + '/tree' + (ref ? '?at=' + ref : '');

export function mediaUrl(art, key, version, file) {
  return '/art-media/' + [art.race, art.unit, ...key.split('/'), version, file].map(encodeURIComponent).join('/');
}

// Finds art by unit id, linked unitId or the same name in the race (T131).
export async function loadArt(race, unit, name) {
  const query = name ? '?' + new URLSearchParams({ name }) : '';
  const response = await fetch('/api/art/' + race + '/' + unit + query);
  if (response.status === 404) return null;
  const data = await response.json();
  if (!response.ok) throw new Error(data?.error || 'Could not load art.');
  return data;
}

async function post(path, input) {
  const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(input) });
  const data = await response.json();
  if (!response.ok) throw new Error(data?.error || 'Request failed.');
  return data;
}

export async function createArt(input) {
  const response = await fetch('/api/art', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(input) });
  const data = await response.json();
  if (!response.ok) throw Object.assign(new Error(data?.error || 'Request failed.'), { existing: data?.existing });
  return data;
}

// Deletes the unit art, a slot or a version; the server keeps the files in its trash.
export async function deleteArt(art, key, version) {
  const path = '/api/art/' + art.race + '/' + art.unit + (key ? '/' + key + (version ? '/' + version : '') : '');
  const response = await fetch(path, { method: 'DELETE' });
  const data = await response.json();
  if (!response.ok) throw new Error(data?.error || 'Delete failed.');
  return data;
}

const clean = value => String(value ?? '').trim().replace(/\s+/g, ' ').toLowerCase();
// The catalog unit (WBC2 reference) that matches this art, or null.
export function catalogUnit(catalog, art) {
  const race = catalog?.races?.find(entry => entry.id === art.race);
  return race?.units.find(entry => entry.id === art.unitId) ?? race?.units.find(entry => entry.id === art.unit)
    ?? race?.units.find(entry => clean(entry.name) === clean(art.name)) ?? null;
}
// How far the unit is in the ten art steps, or null when there is no standard (T155).
const stepsPath = art => '/api/art-steps/' + art.race + '/' + art.unit;
export async function loadSteps(art) {
  const response = await fetch(stepsPath(art));
  return response.ok ? response.json() : null;
}
export const markStep = (art, step, done) => post(stepsPath(art), { step, done });

const slotPath = (art, key) => '/api/art/' + art.race + '/' + art.unit + '/' + key;
export const approve = (art, key, version) => post(slotPath(art, key) + '/approve', { version });
export const requestVersion = (art, key, note, from) => post(slotPath(art, key) + '/request', { note, from });

export async function upload(art, key, file, { note = '', basedOn = '', version = '' } = {}) {
  const query = new URLSearchParams({ name: file.name, note, author: 'owner' });
  if (basedOn) query.set('basedOn', basedOn);
  if (version) query.set('version', version);
  const response = await fetch(slotPath(art, key) + '/files?' + query, {
    method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: file,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data?.error || 'Upload failed.');
  return data;
}

// The unit seen in the game is its own picture (`in-game.png` or `.mp4`), next
// to the concept sheet or the assembled model (T150). A video wins over a still.
const inGameFile = version => version.files.filter(file => /^in-game\b/.test(file.name) && ['image', 'video'].includes(file.kind))
  .sort((a, b) => b.kind.localeCompare(a.kind))[0] ?? null;

// Slots that show the whole unit, so they need that picture.
export const hasInGame = key => /^(concept\/(character|option-[a-z0-9]+)|model\/assembled(-t\d+)?)$/.test(key);

// The file a card shows first: an image, except in animation slots, where the
// video leads and contact sheets become links (T136).
export function primaryFile(version, stage) {
  const order = stage === 'animation' ? ['video', 'image', 'model', 'file'] : ['image', 'video', 'model', 'file'];
  const own = version.files.filter(file => !/^in-game\b/.test(file.name));
  return (own.length ? own : [...version.files]).sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind))[0] ?? null;
}

export function frameButtons(video, fps) {
  const step = direction => {
    video.pause();
    const frame = Math.max(0, Math.round(video.currentTime * fps) + direction);
    video.currentTime = frame / fps;
  };
  return [button('Previous frame', () => step(-1), { class: 'quiet' }), button('Next frame', () => step(1), { class: 'quiet' })];
}

// Renders the main file of a version: image, video, 3D model on demand, or download links.
// A lazy three.js view: the model loads only when the owner asks for it.
function modelViewer(url) {
  const stage = el('div', { class: 'viewer art-viewer' });
  const open = button('Open 3D view', async () => {
    open.disabled = true;
    try {
      const { loadModel, mountModel } = await import('./viewer.js');
      if (!mountModel(stage, await loadModel(url, { prefix: '/art-media/' }))) throw new Error('WebGL unavailable.');
      open.remove();
    } catch (error) {
      stage.replaceChildren(el('p', { role: 'alert' }, error.message));
    }
  });
  return [stage, open];
}

// The sheet or model picture, and under it the unit in game where one belongs.
export function versionMedia(art, key, version, label) {
  const main = mainMedia(art, key, version, label);
  if (!hasInGame(key)) return main;
  const file = inGameFile(version);
  const url = file && mediaUrl(art, key, version.id, file.name);
  const name = label + ' in game';
  let picture = el('p', { class: 'empty' }, 'In-game picture not made yet.');
  if (file === primaryFile(version, key.split('/')[0])) return main;
  if (file?.kind === 'video') {
    picture = el('video', { src: url, controls: '', loop: '', muted: '', playsinline: '', preload: 'metadata', 'aria-label': name });
    picture.muted = true;
  } else if (file) {
    picture = el('img', { src: url, alt: name, loading: 'lazy' });
  }
  return el('div', { class: 'art-pair' },
    el('figure', {}, main, el('figcaption', {}, key.startsWith('concept/') ? 'Concept' : 'Model')),
    el('figure', { class: 'art-media' }, picture, el('figcaption', {}, 'In game')));
}

function mainMedia(art, key, version, label) {
  const file = primaryFile(version, key.split('/')[0]);
  if (!file) return el('p', { class: 'empty' }, 'No files.');
  const url = mediaUrl(art, key, version.id, file.name);
  // Views are a set (front, left, back, right): all of them show (T147).
  const gallery = key.startsWith('views/') ? version.files.filter(entry => entry.kind === 'image') : [];
  const model = version.files.find(entry => entry.kind === 'model');
  const viewer = model && model !== file ? modelViewer(mediaUrl(art, key, version.id, model.name)) : [];
  if (gallery.length > 1) {
    return el('div', { class: 'art-media' }, el('div', { class: 'art-gallery' }, gallery.map(entry => {
      const view = entry.name.replace(/\.[^.]+$/, '');
      return el('figure', {}, el('img', { src: mediaUrl(art, key, version.id, entry.name), alt: label + ' ' + view, loading: 'lazy' }),
        el('figcaption', {}, view));
    })), viewer);
  }
  if (file.kind === 'image') {
    return el('div', { class: 'art-media' }, el('img', { src: url, alt: label, loading: 'lazy' }), viewer);
  }
  if (file.kind === 'video') {
    const video = el('video', { src: url, controls: '', loop: '', muted: '', playsinline: '', preload: 'auto', 'aria-label': label });
    video.muted = true;
    return el('div', { class: 'art-media' }, video,
      el('div', { class: 'actions' }, frameButtons(video, version.tool?.fps ?? 24)), viewer);
  }
  if (file.kind === 'model') {
    return el('div', { class: 'art-media' }, modelViewer(url), el('p', {}, link('Download ' + file.name, url)));
  }
  return el('div', { class: 'art-media' }, el('p', {}, link('Download ' + file.name, url)));
}

// The server moves deleted files to its trash.
export const confirmTrash = message => window.confirm(message + ' The files go to the trash folder.');

// A hidden form for what should change; `send` gets the note.
export function requestForm(key, send) {
  const id = 'request-' + key.replace('/', '-');
  const form = el('form', { 'aria-label': 'Request a new version of ' + key, class: 'art-request', hidden: '' },
    el('label', { for: id }, 'What should change?'), el('textarea', { id, required: '', rows: '3' }),
    el('button', { type: 'submit' }, 'Send request'));
  form.addEventListener('submit', event => {
    event.preventDefault();
    void send(form.querySelector('textarea').value);
  });
  return form;
}
