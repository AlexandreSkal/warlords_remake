import { button, el, empty, link, main } from '../dom.js';
import { heading, missing } from '../components/page.js';
import { api } from '../api.js';
import { levelTabs } from '../components/level-tabs.js';
import { raceStyleLink } from '../components/race-style.js';
import { standardWarning } from '../components/unit-standard.js';
import {
  approve, artUrl, catalogUnit, confirmTrash, deleteArt, firstRun, frameButtons, hasInGame, inGameFile, isScreen, loadArt, loadSteps, markStep, mediaUrl, modelFiles, modelUrls, primaryFile, requestForm, requestVersion, stages, treeUrl,
  upload, versionMedia,
} from '../art-data.js';
import { stylePicker, stylesOf } from '../components/style-picker.js';
import { heroBodyPanel } from '../components/hero-bodies.js';
import { flowPanel, showBeside } from '../components/flow-panel.js';
import { screenOptions } from '../components/screen-options.js';
import { loadFlow, loadRuns, runButton, startRun } from '../components/runs.js';
import { sectionToggle, stepChecklist } from '../components/art-steps.js';
import { motionClips, motionUrl } from '../motion.js';
import { artName, comparisonUrl, grownLevels, kindOf, slotName, versionName } from '../art-compare.js';
import { assembledOf, conceptOf, levelOf } from '../building-levels.js';
import { levelPictures } from '../components/building-levels.js';
import { mediaPane, modelGroup, openScreen } from '../components/art-screen.js';
import { detailsButton, openRequests, versionSummary } from '../components/art-details.js';

const shown = new Map(); // card key -> id of the version picked in its dropdown
const open = new Set(); // the large sections start closed (T155)
let art;
let levels = []; // the flow of each level, for a building that has them (T372)
let level = 1; // the one on the page
let paired = false; // may this device start Claude (T176)
let steps = null; // progress in the art steps
let wbc2 = null; // { url, large, code, name, record, levels } of the matching WBC2 unit or building
const page = el('div');
const tabs = el('div');

function confirmDelete(message, task, errorBox) {
  if (confirmTrash(message)) void act(task, errorBox);
}

function status(message) {
  return el('p', { class: 'field-error', role: 'alert' }, message);
}

const readLevels = async () => { levels = (await loadFlow(art))?.levels ?? []; };

async function act(task, errorBox) {
  try {
    art = await task();
    steps = await loadSteps(art);
    await readLevels();
    draw();
    main.querySelector('.flow-panel')?.refresh();
  } catch (error) {
    errorBox.replaceChildren(status(error.message));
  }
}

const isBuilding = () => art.kind === 'building';
// A building has no skeleton (T173); a rig someone uploaded still shows.
// A screen has its options and design, and how it is in the game (T538).
const shownStages = () => (isScreen(art) ? [['concept', 'Design'], ['model', 'In the game']]
  : stages.filter(([stage]) => (stage === 'upgrade' ? isBuilding() : stage !== 'rig' || !isBuilding()) || stageItems(stage).length));

const emptySlot = { approved: null, status: 'missing', requests: [], versions: [] };
// Slots that are another tier (axe-t2) or a Tripo take (attack-tripo) of an
// item belong to that item's card (T147). Other names, like attack-leap, are
// items of their own.
const variantPattern = /^(.+)-(t\d+|tripo)$/;
const failed = version => version.verdict?.result === 'hard_fail';

// Every proposal for the whole unit is the concept: one card (T150).
let conceptKey;
let modelKey;
function setLevel(number) {
  level = number;
  conceptKey = conceptOf(level);
  modelKey = assembledOf(level);
}
// Without levels every slot is on the page, whatever its name.
const onLevel = key => !levels.length || levelOf(key) === level;
const optionPattern = /^concept\/(option-[a-z0-9]+)$/;
const wholeUnit = key => key === conceptKey || (level === 1 && optionPattern.test(key));

// The slots a card holds besides its own: { key, prefix, group, title }.
function memberSlots(key) {
  const slots = Object.keys(art.slots);
  const variants = slots.filter(other => variantPattern.exec(other)?.[1] === key)
    .sort((a, b) => a.endsWith('-tripo') - b.endsWith('-tripo') || a.localeCompare(b, 'en', { numeric: true }))
    .map(other => {
      const suffix = variantPattern.exec(other)[2];
      const group = suffix === 'tripo' ? 'Tripo take' : 'Tier ' + suffix.slice(1);
      return { key: other, prefix: suffix + '-', group, title: group + ' · ' };
    });
  if (key === conceptKey && level === 1) {
    return [...variants, ...slots.filter(other => optionPattern.test(other)).map(other => {
      const name = other.split('/')[1];
      const title = art.slots[other].title ? slotName(other, art.slots[other]) : 'Option ' + name.slice(7).toUpperCase();
      return { key: other, prefix: name + '-', group: '', title: title + ' · ' };
    })];
  }
  // The T-pose is what the views are made from, not a concept (T150).
  if (key === 'views/body' && art.slots['concept/body']) {
    const alone = !art.slots[key]?.versions.length;
    variants.push({ key: 'concept/body', prefix: alone ? '' : 'pose-', group: alone ? '' : 'T-pose', title: alone ? '' : 'T-pose · ' });
  }
  return variants;
}

// { key, slot, entries } per item of a stage. Entries are its versions, tier 1
// first and newest first inside a tier, each with the slot it lives in. The
// concept has no tiers: the character, made from the chosen option, comes before
// the options; newest first in both.
function cardFor(key) {
  const members = memberSlots(key);
  const own = members.some(member => /^Tier/.test(member.group)) ? 'Tier 1' : members.some(member => member.group) ? 'Main' : '';
  const entries = [{ key, prefix: '', group: own, title: '' }, ...members].flatMap(member => {
    const slot = art.slots[member.key] ?? emptySlot;
    return [...slot.versions].reverse().map(version => ({
      key: member.key, slot, version, group: member.group, id: member.prefix + version.id, title: member.title + versionName(version),
      latest: version === slot.versions.at(-1),
    }));
  });
  if (key === conceptKey) {
    entries.sort((a, b) => (b.key === key) - (a.key === key) || b.version.created.localeCompare(a.version.created));
    entries.forEach((entry, index) => { entry.review = entry.latest && index > 0; });
  }
  return { key, slot: art.slots[key] ?? emptySlot, entries };
}

// The version a card opens on: the newest one that did not fail its own check.
// Among concepts the approved one leads, because the others are alternatives.
function leadEntry(card) {
  return (card.key === conceptKey ? card.entries.find(isApproved) : null)
    ?? card.entries.find(entry => !failed(entry.version)) ?? card.entries[0] ?? null;
}

const currentEntry = card => card.entries.find(entry => entry.id === shown.get(card.key)) ?? leadEntry(card);

const isApproved = entry => entry.version.id === entry.slot.approved;

function entryLabel(entry) {
  const tags = [];
  if (isApproved(entry)) tags.push('Approved');
  else if (failed(entry.version)) tags.push('Failed its own check');
  else if (entry.latest) tags.push(entry.review ? 'In review' : 'Latest');
  else tags.push('Older');
  return entry.title + ' · ' + tags.join(' · ');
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
      el('label', { for: prefix + '-append' }, ' Add to ' + versionName(latest) + ' instead of a new version')) : null,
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

function approveButton(entry, errorBox, options) {
  return isApproved(entry) || failed(entry.version) ? null
    : button('Approve ' + entry.title, () => act(() => approve(art, entry.key, entry.version.id), errorBox), options);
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

// What the card says about the versions it is not showing.
function otherVersion(card, entry) {
  if (card.key === conceptKey && isApproved(entry)) {
    const newer = card.entries.slice(0, card.entries.indexOf(entry)).find(other => !failed(other.version));
    return newer ? 'Newer: ' + newer.title : '';
  }
  const approved = isApproved(entry) ? null : card.entries.find(other => isApproved(other) && (other.key === entry.key || card.key === conceptKey));
  return approved ? 'Approved: ' + approved.title : '';
}

function itemCard(cardKey) {
  const card = cardFor(cardKey);
  const name = isScreen(art) ? (cardKey === conceptKey ? 'Design and options' : 'In the game') : cardKey === conceptKey ? 'Concept' : slotName(cardKey, art.slots[cardKey] ?? art.slots['concept/' + cardKey.split('/')[1]]);
  const entry = currentEntry(card);
  // Status, requests and uploads are about the slot of the version on screen.
  const { key, slot } = entry ?? card;
  const version = entry?.version;
  const errorBox = el('div');
  let node;
  // Redraws this card only, so videos and 3D views in other cards keep running.
  const show = id => {
    shown.set(cardKey, id);
    const next = itemCard(cardKey);
    node.replaceWith(next);
    next.querySelector('.art-picker select')?.focus();
  };
  // On a paired device the request goes to Claude at once; anywhere else it waits.
  const request = requestForm(key, note => act(async () => {
    if (!paired) return requestVersion(art, key, note, version?.id);
    await startRun({ race: art.race, unit: art.unit, slot: key, version: version?.id, note });
    return loadArt(art.race, art.unit);
  }, errorBox), paired ? 'Send to Claude' : undefined);
  node = el('article', { class: 'art-slot' + (hasInGame(cardKey) ? ' art-slot-wide' : ''), 'aria-label': cardKey, tabindex: '-1' },
    el('div', { class: 'section-heading' }, el('h3', {}, name),
      el('span', { class: 'status-badge art-status-' + slot.status }, 'Status: ' + slot.status)),
    !entry ? empty('Not made yet.') : [
      card.entries.length > 1 ? versionPicker(card, entry, show) : el('h4', { class: 'art-version' }, entryLabel(entry)),
      versionMedia(art, key, version, name + ' ' + entry.title), versionSummary(version),
      otherVersion(card, entry) ? el('p', { class: 'art-approved' }, otherVersion(card, entry)) : null],
    openRequests(key, slot),
    entry ? el('div', { class: 'actions' },
      approveButton(entry, errorBox),
      detailsButton(art, key, slot, version),
      el('a', { class: 'art-link-button', href: treeUrl(art, key + '@' + version.id) }, 'Genealogy (' + card.entries.length + ')'),
      button('Compare', () => compare(card, entry), { class: 'quiet', ...(card.entries.length < 2 && !wbc2 ? { disabled: '' } : {}) }),
      button('Request new version', () => {
        request.hidden = !request.hidden;
        if (!request.hidden) request.querySelector('textarea').focus();
      }, { class: 'quiet' })) : null,
    entry ? request : null,
    el('details', { class: 'art-upload-box' }, el('summary', {}, entry ? 'Upload or delete' : 'Upload the first version'),
      uploadForm(key, slot, version, errorBox),
      entry ? button('Delete slot', () => confirmDelete('Delete the slot ' + key + ' and its ' + slot.versions.length + ' version(s)?',
        () => deleteArt(art, key), errorBox), { class: 'quiet danger' }) : null),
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
        placeholder: level > 1 ? 'level-' + level + (stage === 'animation' ? '-upgrade' : '') : stage === 'animation' ? 'walk' : stage === 'concept' ? 'helmet' : 'body' })),
    fileField(prefix + '-file'), noteField(prefix + '-note'), el('button', { type: 'submit' }, 'Upload'), errorBox);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const [file] = form.querySelector('input[type=file]').files;
    const typed = form.querySelector('#' + prefix + '-slot').value;
    // What is added here belongs to the level on the page.
    const slot = onLevel(stage + '/' + typed) ? typed : 'level-' + level + '-' + typed;
    if (!file) return;
    void act(() => upload(art, stage + '/' + slot, file, { note: form.querySelector('#' + prefix + '-note').value }), errorBox);
  });
  return form;
}

// What the owner can compare on a card. Each choice shows one thing on both sides (T167).
const pictureNames = { concept: 'Concept', views: 'Views', animation: 'Video' };
function pictureFile(entry) {
  const file = primaryFile(entry.version, entry.key.split('/')[0]);
  return ['image', 'video'].includes(file?.kind) && file !== inGameFile(entry.version) ? file : null;
}
const comparable = {
  model: { name: () => '3D model', file: entry => modelFiles(entry.version)[0] },
  picture: { name: stage => pictureNames[stage] ?? 'Picture', file: pictureFile },
  game: { name: () => 'In game', file: entry => inGameFile(entry.version) },
};

function comparedMedia(entry, what) {
  const url = file => mediaUrl(art, entry.key, entry.version.id, file.name);
  const file = comparable[what].file(entry);
  const stage = entry.key.split('/')[0];
  if (!file) return { text: 'No ' + comparable[what].name(stage) + ' in ' + entry.title + '.' };
  const views = (what === 'picture' && stage === 'views') || isScreen(art) ? entry.version.files.filter(other => other.kind === 'image') : [];
  return views.length > 1 ? { type: 'gallery', urls: views.map(view => [view.name.replace(/\.[^.]+$/, ''), url(view)]) }
    : { type: file.kind, url: file.kind === 'model' ? modelUrls(art, entry.key, entry.version.id, file.name) : url(file) };
}

// Compare two versions of a card (any tier), or a version with the WBC2 original portrait.
function compare(card, current, withOriginal = false) {
  // A building that grows offers the picture of each level (T243).
  const originals = !wbc2 ? [] : wbc2.levels.length ? wbc2.levels.map(level => ({ id: 'WBC2-' + level.level, title: 'WBC2 Level ' + level.level,
    label: 'WBC2 original · Level ' + level.level, name: artName(wbc2.record) + ' ' + level.level, code: level.code, url: '/reference-assets/' + level.icon, original: true }))
    : [{ id: 'WBC2', title: 'WBC2', label: 'WBC2 original', name: wbc2.name, code: wbc2.code, url: wbc2.large, original: true }];
  const original = originals[level - 1] ?? originals[0];
  const choices = [...originals, ...card.entries];
  // Against the approved version of the same tier, else the one before it, else anything there is.
  const others = card.entries.filter(entry => entry !== current);
  const siblings = others.filter(entry => entry.key === current.key);
  const picked = [(withOriginal ? original : siblings.find(isApproved) ?? siblings[0] ?? original ?? others[0]).id, current.id];
  const stage = card.key.split('/')[0];
  const kinds = Object.keys(comparable).filter(kind => card.entries.some(entry => comparable[kind].file(entry)));
  // A model card compares the 3D, the others their picture.
  let what = stage === 'model' && comparable.model.file(current) ? 'model' : kinds.includes('picture') ? 'picture' : kinds[0] ?? 'picture';
  let wiping = false;
  const group = modelGroup();
  const body = el('div', { class: 'art-screen-body' });
  const videoTools = el('span', { class: 'actions', hidden: '' });
  const wipe = button('Wipe', () => { wiping = true; draw(); }, { class: 'quiet' });
  const side = index => choices.find(choice => choice.id === picked[index]);
  const sideName = index => ['Left ', 'Right '][index] + side(index).title;
  const media = index => (side(index).original ? { type: 'image', url: side(index).url } : comparedMedia(side(index), what));

  function pane(index) {
    const entry = side(index);
    return el('figure', { class: 'art-screen-item' }, mediaPane(media(index), sideName(index), group),
      el('figcaption', {}, entry.original ? 'WBC2 original · ' + entry.name + ' (' + entry.code + ')'
        : [entryLabel(entry), versionSummary(entry.version)]));
  }
  function wipePane() {
    const [left, right] = [0, 1].map(index => el('img', { src: media(index).url, alt: sideName(index) }));
    right.className = 'wipe-top';
    const slider = el('input', { type: 'range', min: '0', max: '100', value: '50', 'aria-label': 'Wipe position' });
    const apply = () => { right.style.clipPath = 'inset(0 0 0 ' + slider.value + '%)'; };
    slider.addEventListener('input', apply);
    apply();
    return el('div', { class: 'art-screen-item' }, el('div', { class: 'wipe' }, left, right), slider);
  }
  function drawVideoTools() {
    const videos = [...body.querySelectorAll('video')];
    videoTools.hidden = videos.length < 2;
    const fps = [0, 1].map(side).find(entry => !entry.original)?.version.tool?.fps ?? 24;
    const steps = videos.map(video => frameButtons(video, fps));
    videoTools.replaceChildren(
      button('Play both', () => videos.forEach(video => { video.currentTime = 0; void video.play(); })),
      button('Pause both', () => videos.forEach(video => video.pause()), { class: 'quiet' }),
      button('Previous frame', () => steps.forEach(([previous]) => previous.click()), { class: 'quiet' }),
      button('Next frame', () => steps.forEach(([, next]) => next.click()), { class: 'quiet' }));
  }
  // `changed` is the side that changed; without it both are drawn. The other
  // side stays, so its model does not load again.
  function draw(changed) {
    const images = [0, 1].every(index => media(index).type === 'image');
    const wasWiping = Boolean(body.querySelector('.wipe'));
    wipe.disabled = !images;
    if (wiping && images) body.replaceChildren(wipePane());
    else if (changed === undefined || wasWiping) body.replaceChildren(pane(0), pane(1));
    else body.children[changed].replaceWith(pane(changed));
    group.refresh();
    drawVideoTools();
  }
  const picker = (label, id, options, value, change) => {
    const select = el('select', { id }, options.map(([key, text]) => el('option', { value: key }, text)));
    select.value = value;
    select.addEventListener('change', () => change(select.value));
    return el('span', { class: 'art-picker' }, el('label', { for: id }, label), select);
  };
  const sidePicker = (label, index) => picker(label, 'compare-' + label.toLowerCase(),
    choices.map(choice => [choice.id, choice.original ? choice.label : choice.title]), picked[index],
    value => { picked[index] = value; draw(index); });
  openScreen('Compare ' + card.key, { body, group, tools: [
    kinds.length > 1 ? picker('What to compare', 'compare-what', kinds.map(kind => [kind, comparable[kind].name(stage)]), what,
      value => { what = value; draw(); }) : null,
    sidePicker('Left', 0), sidePicker('Right', 1),
    button('Side by side', () => { wiping = false; draw(); }, { class: 'quiet' }), wipe, videoTools].filter(Boolean) });
  draw();
}

// One column of the summary: the lead version of a card, its pictures and the way to the card.
function summaryColumn(key, name) {
  const card = cardFor(key);
  const entry = leadEntry(card);
  return el('div', { class: 'art-slot', role: 'group', 'aria-label': name }, el('h3', {}, name),
    entry ? [
      versionMedia(art, entry.key, entry.version, name + ' ' + entry.title),
      el('p', { class: 'art-approved' }, entryLabel(entry)),
      button('Go to the card', () => {
        toggleSection(key.split('/')[0], true);
        const target = page.querySelector('article[aria-label="' + key + '"]');
        target.focus({ preventScroll: true });
        target.scrollIntoView({ block: 'start' });
      }, { class: 'quiet' })] : empty('Not made yet.'));
}

// The unit at a glance: what it was, what we imagine and what we have in 3D.
function fullUnit() {
  const target = [modelKey, conceptKey, level > 1 ? 'views/level-' + level : 'views/body'].find(key => cardFor(key).entries.length);
  return el('section', { class: 'panel art-full', 'aria-label': 'Full unit' },
    el('h2', {}, (isScreen(art) ? 'Screen' : isBuilding() ? 'Full building' : 'Full unit') + (level > 1 ? ' · Level ' + level : '')),
    steps && level === 1 ? el('div', { class: 'actions' },
      el('span', {}, el('strong', {}, steps.done + ' of ' + steps.total + ' art steps'),
        steps.next ? ' · Next: ' + steps.steps.find(step => step.id === steps.next).name : ' · All done'),
      button('See the steps', () => showChecklist(true), { class: 'quiet' })) : null,
    el('div', { class: 'art-slots art-summary-row' },
      wbc2 ? el('figure', { class: 'art-slot art-full-item' }, el('h3', {}, 'WBC2 original'),
        levelPictures(wbc2.record, undefined, level > 1 ? [level - 1, level] : null) ?? [el('img', { src: wbc2.url, alt: 'WBC2 original', class: 'art-original' }),
          el('figcaption', {}, wbc2.name + ' (' + wbc2.code + ')')]) : null,
      ...(isScreen(art) ? [summaryColumn(conceptKey, 'Design'), summaryColumn(modelKey, 'In the game')] : [summaryColumn(conceptKey, 'Concept'), summaryColumn(modelKey, '3D')])),
    wbc2 && target ? el('div', { class: 'actions' }, button('Compare with WBC2', () => {
      const card = cardFor(target);
      compare(card, currentEntry(card), true);
    })) : null);
}

const rank = key => (key === conceptKey || key === modelKey ? 0 : key.endsWith('/body') || key.endsWith('/level-' + level) ? 1 : 2);
const byItem = (a, b) => rank(a) - rank(b) || a.localeCompare(b);

// The items of a stage: the whole unit first, then the body. Views and Model
// also list the concept items that have nothing there yet, so a missing one is visible.
function stageItems(stage) {
  const slots = Object.keys(art.slots).filter(onLevel);
  const items = slots.filter(key => key.startsWith(stage + '/') && key !== 'concept/body').map(key => (wholeUnit(key) ? conceptKey : key));
  if (stage === 'views' || stage === 'model') {
    items.push(...slots.filter(key => key.startsWith('concept/') && !wholeUnit(key)).map(key => stage + '/' + key.split('/')[1]));
  }
  // A tier whose tier-1 item does not exist keeps its own card.
  const known = new Set(items);
  const owner = key => { const base = variantPattern.exec(key)?.[1]; return known.has(base) ? base : key; };
  return [...new Set(items.map(owner))].sort(byItem);
}

function stageSection([stage, label]) {
  const keys = stageItems(stage);
  const expanded = open.has(stage);
  const id = 'stage-' + stage;
  const made = keys.filter(key => cardFor(key).entries.length).length;
  return el('section', { class: 'panel art-stage', 'aria-label': label, 'data-stage': stage },
    sectionToggle(label, keys.length ? made + (made === 1 ? ' item' : ' items') + (made < keys.length ? ', ' + (keys.length - made) + ' missing' : '') : 'empty',
      { expanded, toggle: () => toggleFromTitle(stage), controls: id }),
    // Closed sections are not built, so their pictures and videos do not load.
    el('div', { id, ...(expanded ? {} : { hidden: '' }) }, expanded ? [
      stage === 'vfx' ? el('p', { class: 'actions' }, button('Create or choose an effect', () => showBeside(main, 'vfx'), { class: 'quiet' })) : null,
      keys.length ? el('div', { class: 'art-slots' }, keys.map(itemCard))
        : empty('No ' + label.toLowerCase() + ' slots yet.'),
      el('details', { class: 'art-add-wrap', ...(keys.length ? {} : { open: '' }) },
        el('summary', {}, 'Add a slot'), addSlotForm(stage, label))] : null));
}

const stepSection = () => level > 1 ? '' : stepChecklist(steps, { expanded: open.has('steps'), toggle: () => toggleFromTitle('steps'), setStep });

// The section is redrawn, so the focus goes back to its title.
function toggleFromTitle(stage) {
  toggleSection(stage);
  page.querySelector('[data-stage="' + stage + '"] h2 button').focus();
}

function toggleSection(stage, expand = !open.has(stage)) {
  if (expand === open.has(stage)) return;
  if (expand) open.add(stage);
  else open.delete(stage);
  page.querySelector('[data-stage="' + stage + '"]')?.replaceWith(
    stage === 'steps' ? stepSection() : stageSection(shownStages().find(([id]) => id === stage)));
}

function showChecklist(scroll) {
  toggleSection('steps', true);
  const target = page.querySelector('#art-steps');
  target.focus({ preventScroll: true });
  if (scroll) target.scrollIntoView({ block: 'start' });
}

// Marks or undoes a step, then redraws only what shows the progress.
async function setStep(step, done, errorBox) {
  try {
    steps = await markStep(art, step, done);
    page.querySelector('.art-full').replaceWith(fullUnit());
    page.querySelector('#art-steps').replaceWith(stepSection());
    showChecklist(false);
  } catch (error) {
    errorBox.replaceChildren(status(error.message));
  }
}

function draw() {
  const focused = document.activeElement?.closest?.('article')?.getAttribute('aria-label');
  const all = expand => () => [...shownStages().map(([stage]) => stage), ...(level > 1 ? [] : ['steps'])].forEach(stage => toggleSection(stage, expand));
  page.replaceChildren(fullUnit(), isScreen(art) ? screenOptions(art, reloadPage) : '',
    el('div', { class: 'actions art-stage-tools' }, button('Open all', all(true), { class: 'quiet' }), button('Close all', all(false), { class: 'quiet' })),
    ...shownStages().map(stageSection),
    steps ? stepSection() : '');
  tabs.replaceChildren(...(levels.length ? [levelTabs(levels, level, openLevel)] : []));
  if (focused) page.querySelector('article[aria-label="' + focused + '"] button')?.focus();
}

// Opens the voice and brings it to the screen (T267).
function listen() {
  toggleSection('voice', true);
  page.querySelector('[data-stage="voice"]').scrollIntoView({ block: 'start' });
}

const panel = () => flowPanel(art, reloadPage, listen, level);

// The switch keeps its focus; the address keeps the level for a reload or a link.
function openLevel(number) {
  setLevel(number);
  history.replaceState(history.state, '', location.pathname + (number > 1 ? '?level=' + number : ''));
  main.querySelector('.flow-panel').replaceWith(panel());
  draw();
  tabs.querySelector('[aria-current]').focus();
}

// A run ended: its versions are in the manifest now.
async function reloadPage() {
  art = await loadArt(art.race, art.unit);
  steps = await loadSteps(art).catch(() => null);
  await readLevels();
  main.querySelector('.flow-panel').replaceWith(panel());
  draw();
}

// The dropdown of a building goes to its art in the other style (T369).
const pickerFor = (styles, value) => (styles.length ? stylePicker(styles, value, style => {
  const target = styles.find(entry => entry.id === style);
  location.assign(target.art ? artUrl(art.race, target.art) : artUrl(art.race, art.unit) + '?style=' + style);
}) : '');

// This building in a style that nobody made yet: what the style is and the button to start.
function notMadeYet(styles, style) {
  heading(art.name + ' · Art');
  main.append(pickerFor(styles, style.id), el('section', { class: 'panel', 'aria-label': 'New style' }, el('h2', {}, 'Not made in this style yet'),
    el('p', {}, art.name + ' has no art in ' + style.name + '. It gets its own concepts, models and steps; the art in the other styles stays as it is.'),
    wbc2 ? levelPictures(wbc2.record) ?? el('img', { src: wbc2.url, alt: 'WBC2 original', class: 'art-original' }) : null,
    runButton('Create three concepts', () => firstRun(art.race, 'buildings', { name: art.name, id: art.unitId }, style.id),
      run => location.assign(artUrl(run.race, run.unit)))),
  el('p', { class: 'actions' }, link('All unit art', '/production/art'), ' ', raceStyleLink(art.race)));
}

export default async function render({ race, unit }) {
  art = await loadArt(race, unit);
  if (!art) {
    missing('Art pipeline', '/production/art');
    main.append(el('p', {}, link('Start art for this unit', '/production/art?race=' + race + '&unit=' + unit)));
    return;
  }
  const { style: current, styles } = isBuilding() ? await stylesOf(race, unit).catch(() => ({ styles: [] })) : { styles: [] };
  const asked = styles.find(style => style.id === new URLSearchParams(location.search).get('style'));
  if (asked?.art && asked.art !== unit) return location.replace(artUrl(race, asked.art) + location.hash);
  const catalog = await api('/api/catalog').catch(() => null);
  const entry = catalogUnit(catalog, art);
  wbc2 = entry?.icon ? { url: '/reference-assets/' + entry.icon,
    large: '/reference-assets/' + (entry.portrait ?? entry.icon), code: entry.code ?? entry.id.toUpperCase(), name: entry.name,
    record: entry, levels: grownLevels(entry).filter(level => level.icon) } : null;
  if (asked && !asked.art) return notMadeYet(styles, asked);
  heading(art.name + ' · Art');
  main.append(pickerFor(styles, current), await heroBodyPanel(race, unit).catch(() => null) ?? '');
  steps = await loadSteps(art).catch(() => null);
  const errorBox = el('div');
  paired = await loadRuns().then(runs => runs.paired, () => false);
  await readLevels();
  const wanted = Number(new URLSearchParams(location.search).get('level'));
  setLevel(levels.some(entry => entry.level === wanted) ? wanted : 1);
  main.append(tabs, panel());
  const warning = await standardWarning(art.race + '/' + art.unit);
  if (warning) main.append(warning);
  main.append(el('p', { class: 'actions' }, isScreen(art) ? link('All screens', '/game/ui') : link('All unit art', '/production/art'), ' ',
    link('Genealogy of this ' + (isScreen(art) ? 'screen' : 'unit'), treeUrl(art)), ' ',
    motionClips(art).length ? link('Movements, before and after', motionUrl(art)) : null, ' ', isScreen(art) ? null : [
    link('Compare with other units', comparisonUrl([...(wbc2 ? ['wbc2'] : []), 'model'].map(show =>
      ({ race: art.race, kind: kindOf(art), id: art.unit, show })))), ' ', raceStyleLink(art.race)], ' ',
    entry ? link(isBuilding() ? 'Building page' : 'Unit page', '/races/' + art.race + '/' + kindOf(art) + '/' + entry.id) : null, ' ',
    button(isScreen(art) ? 'Delete this screen' : 'Delete this unit art', () => {
      if (!window.confirm('Delete all art of ' + art.name + '? The files go to the trash folder.')) return;
      deleteArt(art).then(() => location.assign('/production/art'), error => errorBox.replaceChildren(status(error.message)));
    }, { class: 'quiet danger' })), errorBox, page);
  draw();
  if (location.hash === '#voice') listen();
}
