// Client helpers for the unit art pipeline (T129).
import { button, el, link } from './dom.js';
import { api } from './api.js';
import { artName, artSlug, versionName } from './art-compare.js';
import { openModels } from './components/art-screen.js';

export { catalogUnit } from './art-compare.js';

export const stages = [
  ['concept', 'Concept'], ['views', 'Views'], ['model', 'Model'], ['rig', 'Rig'], ['animation', 'Animation'],
  ['picture', 'Picture'], ['upgrade', 'Upgrades'], ['vfx', 'VFX'], ['voice', 'Voice'],
];

export const artUrl = (race, unit, level = 1) => '/production/art/' + race + '/' + unit + (level > 1 ? '?level=' + level : '');

// The genealogy canvas; `ref` ('concept/axe@v001') opens it on that version.
export const treeUrl = (art, ref) => artUrl(art.race, art.unit) + '/tree' + (ref ? '?at=' + ref : '');

export function mediaUrl(art, key, version, file) {
  return '/art-media/' + [art.race, art.unit, ...key.split('/'), version, file].map(encodeURIComponent).join('/');
}

// Light copies (T174). `srcset` lets the browser take a small WebP while `src`
// stays the original; the hash in the address lets it keep the copy for good.
const copyUrl = (url, sha, variant) => url + '?w=' + variant + (sha ? '&v=' + sha.slice(0, 8) : '');
export const lightPicture = (url, sha, sizes = '(max-width: 800px) 90vw, 30rem', widths = [480, 960]) =>
  ({ srcset: widths.map(width => copyUrl(url, sha, width) + ' ' + width + 'w').join(', '), sizes });

const hashOf = (art, key, version, name) => art.slots[key]?.versions.find(entry => entry.id === version)
  ?.files.find(file => file.name === name)?.sha256;

// Attributes of a picture of a version, light first and only when it comes near the screen.
export function pictureAttrs(art, key, version, name, sizes) {
  const url = mediaUrl(art, key, version, name);
  return { src: url, ...lightPicture(url, hashOf(art, key, version, name), sizes), loading: 'lazy', decoding: 'async' };
}
// A film shows its first frame and loads when it is played.
export function videoAttrs(art, key, version, name) {
  const url = mediaUrl(art, key, version, name);
  return { src: url, poster: copyUrl(url, hashOf(art, key, version, name), 960), preload: 'none' };
}
// { light, full } addresses of a GLB.
export function modelUrls(art, key, version, name) {
  const url = mediaUrl(art, key, version, name);
  const sha = hashOf(art, key, version, name);
  return { light: copyUrl(url, sha, 'light'), full: url + (sha ? '?v=' + sha.slice(0, 8) : '') };
}

// Finds art by unit id, linked unitId or the same name in the race (T131).
// With a `style`, only the art of that building in that style (T369).
export async function loadArt(race, unit, name, style) {
  const query = '?' + new URLSearchParams({ ...(name ? { name } : {}), ...(style ? { style } : {}) });
  const response = await fetch('/api/art/' + race + '/' + unit + (query.length > 1 ? query : ''));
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

// Makes the art folder of a catalog entry, unless it has one, and answers the
// first run of its flow. `kind` is units or buildings; `style` is for buildings.
export async function firstRun(race, kind, entry, style) {
  const name = artName(entry);
  const found = await createArt({ race, unit: artSlug(name), name, unitId: entry.id, ...(kind === 'buildings' ? { kind: 'building' } : {}), ...(style ? { style } : {}) })
    .catch(failure => { if (failure.existing) return failure.existing; throw failure; });
  return { race: found.race, unit: found.unit, stage: 'options' };
}

// Deletes the unit art, a slot or a version; the server keeps the files in its trash.
export async function deleteArt(art, key, version) {
  const path = '/api/art/' + art.race + '/' + art.unit + (key ? '/' + key + (version ? '/' + version : '') : '');
  const response = await fetch(path, { method: 'DELETE' });
  const data = await response.json();
  if (!response.ok) throw new Error(data?.error || 'Delete failed.');
  return data;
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
export const inGameFile = version => version.files.filter(file => /^in-game\b/.test(file.name) && ['image', 'video'].includes(file.kind))
  .sort((a, b) => b.kind.localeCompare(a.kind))[0] ?? null;

// Slots that show the whole unit, so they need that picture.
export const hasInGame = key => /^(vfx\/concept|concept\/(character|option-[a-z0-9]+|level-\d+)|model\/(level-\d+-)?assembled(-t\d+)?)$/.test(key);

// Each line of a voice, with the WBC2 one it comes from: ready.wav, ready-original.wav (T267).
const originalOf = (version, file) => version.files.find(other => other.name === file.name.replace(/(\.[^.]+)$/, '-original$1'));
const voiceFiles = version => version.files.filter(file => file.kind === 'audio' && !/-original\.[^.]+$/.test(file.name));

// The file a card shows first: an image, except in animation slots, where the
// video leads and contact sheets become links (T136).
export function primaryFile(version, stage) {
  if (stage === 'voice') return voiceFiles(version)[0] ?? version.files[0] ?? null;
  const order = ['animation', 'vfx'].includes(stage) ? ['video', 'image', 'model', 'file'] : ['image', 'video', 'model', 'file'];
  const own = version.files.filter(file => !/^in-game\b/.test(file.name));
  return (own.length ? own : [...version.files]).sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind))[0] ?? null;
}

export function frameButtons(video, fps) {
  const step = direction => {
    video.pause();
    // The film is not loaded until someone wants it (T174).
    if (!video.readyState) {
      video.addEventListener('loadeddata', () => step(direction), { once: true });
      video.preload = 'auto';
      video.load();
      return;
    }
    const frame = Math.max(0, Math.round(video.currentTime * fps) + direction);
    video.currentTime = frame / fps;
  };
  return [button('Previous frame', () => step(-1), { class: 'quiet' }), button('Next frame', () => step(1), { class: 'quiet' })];
}

export const modelFiles = version => version.files.filter(file => file.kind === 'model');

// The 3D opens large, over the page, and loads only when the owner asks for it (T167).
function modelButton(art, key, version, label) {
  const files = modelFiles(version).map(file => [file.name, modelUrls(art, key, version.id, file.name)]);
  return files.length ? button('Open 3D view', () => openModels(label, files)) : [];
}

// Tapping a picture opens the original, where the phone can zoom in.
const zoomable = (url, picture) => el('a', { href: url, target: '_blank', class: 'art-zoom', 'aria-label': 'Open the original: ' + picture.alt }, picture);

// A screen of the game (T538): each version has one picture for each state.
export const isScreen = art => art.kind === 'screen';
export const isPortraits = art => isScreen(art) && art.unit === 'hero-portraits'; // a set: all are approved (T700)

// The sheet or model picture, and under it the unit in game where one belongs.
export function versionMedia(art, key, version, label) {
  const main = mainMedia(art, key, version, label);
  if (!hasInGame(key) || isScreen(art)) return main;
  const file = inGameFile(version);
  const url = file && mediaUrl(art, key, version.id, file.name);
  const name = label + ' in game';
  let picture = el('p', { class: 'empty' }, 'In-game picture not made yet.');
  if (file === primaryFile(version, key.split('/')[0])) return main;
  if (file?.kind === 'video') {
    picture = el('video', { ...videoAttrs(art, key, version.id, file.name), controls: '', loop: '', muted: '', playsinline: '', 'aria-label': name });
    picture.muted = true;
  } else if (file) {
    picture = zoomable(url, el('img', { ...pictureAttrs(art, key, version.id, file.name), alt: name }));
  }
  return el('div', { class: 'art-pair' },
    el('figure', {}, main, el('figcaption', {}, /^(vfx\/)?concept/.test(key) ? 'Concept' : 'Model')),
    el('figure', { class: 'art-media' }, picture, el('figcaption', {}, 'In game')));
}

// Renders the main file of a version: image, video, or download links.
function mainMedia(art, key, version, label) {
  const file = primaryFile(version, key.split('/')[0]);
  if (!file) return el('p', { class: 'empty' }, 'No files.');
  const url = mediaUrl(art, key, version.id, file.name);
  // Views are a set (front, left, back, right): all of them show (T147).
  const gallery = key.startsWith('views/') || isScreen(art) ? version.files.filter(entry => entry.kind === 'image') : [];
  const viewer = modelButton(art, key, version, label);
  if (gallery.length > 1) {
    return el('div', { class: 'art-media' }, el('div', { class: 'art-gallery' + (isScreen(art) ? ' art-gallery-lead' : '') }, gallery.map(entry => {
      const view = entry.name.replace(/\.[^.]+$/, '');
      return el('figure', {}, zoomable(mediaUrl(art, key, version.id, entry.name),
        el('img', { ...pictureAttrs(art, key, version.id, entry.name, isScreen(art) && entry === gallery[0] ? undefined : '(max-width: 800px) 45vw, 15rem'), alt: label + ' ' + view })),
        el('figcaption', {}, view));
    })), viewer);
  }
  if (file.kind === 'image') {
    return el('div', { class: 'art-media' }, zoomable(url, el('img', { ...pictureAttrs(art, key, version.id, file.name), alt: label })), viewer);
  }
  if (file.kind === 'video') {
    const video = el('video', { ...videoAttrs(art, key, version.id, file.name), controls: '', loop: '', muted: '', playsinline: '', 'aria-label': label });
    video.muted = true;
    return el('div', { class: 'art-media' }, video,
      el('div', { class: 'actions' }, frameButtons(video, version.tool?.fps ?? 24)), viewer);
  }
  if (file.kind === 'audio') return voiceMedia(art, key, version);
  if (file.kind === 'model') {
    return el('div', { class: 'art-media' }, viewer, el('p', {}, link('Download ' + file.name, url)));
  }
  return el('div', { class: 'art-media' }, el('p', {}, link('Download ' + file.name, url)));
}

// A mark beside a line that shows what it says: on hover, on focus or with a tap (T286).
function saysMark(id, name, text) {
  const tip = el('span', { role: 'tooltip', id, class: 'voice-text' }, text);
  const show = on => box.classList.toggle('open', on);
  const mark = button('“ ”', () => show(true), { class: 'quiet', 'aria-label': 'What ' + name + ' says', 'aria-describedby': id,
    focus: () => show(true), blur: () => show(false), keydown: event => { if (event.key === 'Escape') show(false); } });
  const box = el('span', { class: 'voice-says' }, mark, tip);
  return box;
}

// Every line of a voice, ours and the original, and one button that plays ours in a row.
function voiceMedia(art, key, version) {
  const player = (file, label) => el('audio', { src: mediaUrl(art, key, version.id, file.name), controls: '', preload: 'none', 'aria-label': label });
  const captions = [];
  const lines = voiceFiles(version).map(file => {
    const name = file.name.replace(/\.[^.]+$/, '').replaceAll('-', ' ').replace(/^./, letter => letter.toUpperCase());
    const original = originalOf(version, file);
    const caption = el('figcaption', {}, 'WBC2 original');
    if (original) captions.push([file.name.replace(/\.[^.]+$/, ''), name, caption]);
    const ours = player(file, name + ', Warlords');
    return { ours, node: el('div', { class: 'art-voice-line' }, el('h4', {}, name),
      el('figure', {}, el('figcaption', {}, 'Warlords'), ours),
      original ? el('figure', {}, caption, player(original, name + ', WBC2 original')) : null) };
  });
  const box = el('div', { class: 'art-media art-voice' }, lines.map(line => line.node));
  // The lines are here without waiting for the texts, and work without them.
  void api('/api/voice/' + art.race + '/' + art.unit).then(texts => {
    for (const [line, name, caption] of captions) {
      if (texts[line]) caption.append(saysMark('says-' + [art.unit, version.id, line].join('-'), name, texts[line]));
    }
  }).catch(() => {});
  // One sound at a time.
  box.addEventListener('play', event => box.querySelectorAll('audio').forEach(audio => { if (audio !== event.target) audio.pause(); }), true);
  let row = -1; // the line `Play all` is at
  const next = () => {
    row += 1;
    if (row < lines.length) void lines[row].ours.play().catch(() => { row = -1; });
    else row = -1;
  };
  lines.forEach((line, index) => line.ours.addEventListener('ended', () => { if (row === index) next(); }));
  if (lines.length > 1) box.prepend(button('Play all', () => { row = -1; next(); }, { class: 'quiet' }));
  return box;
}

// The server moves deleted files to its trash.
export const confirmTrash = message => window.confirm(message + ' The files go to the trash folder.');

// A hidden form for what should change; `send` gets the note.
export function requestForm(key, send, label = 'Send request') {
  const id = 'request-' + key.replace('/', '-');
  const form = el('form', { 'aria-label': 'Request a new version of ' + key, class: 'art-request', hidden: '' },
    el('label', { for: id }, 'What should change?'), el('textarea', { id, required: '', rows: '3' }),
    el('button', { type: 'submit' }, label));
  form.addEventListener('submit', event => {
    event.preventDefault();
    void send(form.querySelector('textarea').value);
  });
  return form;
}

// A ref such as concept/axe@v002, or a version id of `key`, as people read it.
export function refName(art, ref) {
  const [key, id] = ref.split('@');
  const version = art.slots[key]?.versions.find(entry => entry.id === id);
  return key + ' ' + (version ? versionName(version) : id);
}
export const idName = (art, key, id) => refName(art, key + '@' + id).slice(key.length + 1);
