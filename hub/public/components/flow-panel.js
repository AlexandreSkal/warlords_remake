// The next decision about a unit, with everything needed to take it on a phone:
// the pictures, one button to go on and one to ask for something else (T176).
import { button, el, empty } from '../dom.js';
import { api } from '../api.js';
import { approve, idName, isPortraits, isScreen, versionMedia } from '../art-data.js';
import { autoForm, finishButton, finishVfxButton, isOpen, loadFlow, loadRuns, redoForm, pictureButton, pressOnce, runButton, runDetails, stateBadge, voiceButton, whileVisible } from './runs.js';
import { upgradesPart } from './upgrades.js';

// The stages in their order and, in a row below, what goes beside them at any
// time: the voice (T267), the picture on the cards (T534), those of its upgrades (T553) and the effects (T531).
const waiting = state => ({ review: 'now', retake: 'now' }[state] ?? state);
export function stageTrack(stages, { voice, picture, upgrades, vfx }) {
  const item = ({ name, state }) => el('li', { class: 'flow-' + state, ...(state === 'now' ? { 'aria-current': 'step' } : {}) }, name);
  const beside = [...(voice ? [{ name: 'Voice', state: waiting(voice.state) }] : []),
    ...(picture ? [{ name: 'Picture', state: waiting(picture.state) }] : []),
    ...(upgrades ? [{ name: 'Upgrades', state: waiting(upgrades.state) }] : []),
    ...(vfx?.stages.map(stage => ({ ...stage, name: 'VFX ' + stage.name })) ?? [])];
  return [el('ol', { class: 'flow-track', 'aria-label': 'Stages' }, stages.map(item)),
    beside.length ? el('div', { class: 'flow-beside' }, el('span', { class: 'muted' }, 'At any time'),
      el('ol', { class: 'flow-track', 'aria-label': 'At any time' }, beside.map(item))) : null];
}

// Which levels the run takes: this one alone or with those above it that stand at
// the same stage; all of them unless the owner says otherwise (T372). `input` is
// what the button sends about them, `node` the choice and the concepts it approves.
function levelChoice(art, { action, level }, versionOf) {
  const along = action.along ?? [];
  const input = { ...(level > 1 ? { level } : {}) };
  if (!along.length) return { input, node: null };
  const id = 'run-levels';
  const names = [level, ...along.map(entry => entry.level)];
  const label = index => (index ? 'Levels ' + level + ' to ' + names[index] : 'Only level ' + level);
  const select = el('select', { id }, names.map((number, index) => el('option', { value: number }, label(index))));
  select.value = names.at(-1);
  const pictures = el('div', { class: 'flow-options' });
  const choose = () => {
    const taken = along.filter(entry => entry.level <= Number(select.value));
    const concepts = taken.filter(entry => entry.type === 'approve');
    input.to = Number(select.value);
    input.versions = Object.fromEntries(concepts.map(entry => [entry.level, entry.version]));
    pictures.replaceChildren(...concepts.map(entry => el('article', { class: 'art-slot', 'aria-label': 'Level ' + entry.level },
      el('h3', {}, 'Level ' + entry.level), versionMedia(art, entry.key, versionOf(entry.key, entry.version), 'Level ' + entry.level))));
  };
  select.addEventListener('change', choose);
  choose();
  return { input, node: el('div', { class: 'flow-levels' }, pictures,
    el('div', { class: 'edit-field' }, el('label', { for: id }, 'Levels in this run'), select,
      el('small', { class: 'muted' }, 'More levels use more credits. A level that is left out can go later.'))) };
}

function decision(art, { action, stages, level }, done, reload) {
  const versionOf = (key, id) => art.slots[key].versions.find(version => version.id === id);
  const parts = [];
  const levels = levelChoice(art, { action, level }, versionOf);
  const base = { race: art.race, unit: art.unit, stage: action.stage };
  // Read at the press: the owner may have changed the levels.
  const order = extra => () => ({ ...base, ...levels.input, ...extra });
  // The concept of a level stays on the screen while it waits for the one below.
  const concept = () => versionMedia(art, action.key, versionOf(action.key, action.version), 'Concept ' + idName(art, action.key, action.version));
  if (action.wait) {
    parts.push(el('p', {}, el('strong', {}, action.wait), ' Start from there' + (action.type === 'finish' ? '.' : '; this level can go in the same run.')),
      ['approve', 'finish'].includes(action.type) ? concept() : null);
  } else if (action.type === 'pick') {
    parts.push(levels.node, el('p', {}, 'Choose one. Claude refines it into the final ' + (isScreen(art) ? 'design.' : 'concept.')),
      action.options.length ? el('div', { class: 'flow-options' }, action.options.map(option =>
        el('article', { class: 'art-slot', 'aria-label': option.title }, el('h3', {}, option.title),
          versionMedia(art, option.key, versionOf(option.key, option.version), option.title),
          runButton('Choose ' + option.title, order({ option: option.key }), done)))) : empty('No options yet.'));
  } else if (action.type === 'each') {
    parts.push(el('p', {}, 'The player can choose any of these faces. Approve each one, or request a new version on its card.'),
      action.options.length ? el('div', { class: 'flow-options' }, action.options.map(option =>
        el('article', { class: 'art-slot', 'aria-label': option.title }, el('h3', {}, option.title),
          versionMedia(art, option.key, versionOf(option.key, option.version), option.title),
          pressOnce('Approve ' + option.title, () => approve(art, option.key, option.version), reload)))) : empty('No portraits yet.'));
  } else if (action.type === 'asked') {
    parts.push(el('p', {}, 'A new version was requested for: ' + action.slots.map(key => art.slots[key].title ?? key).join(', ') + '.'));
  } else if (action.type === 'approve') {
    parts.push(el('p', {}, isScreen(art) ? 'Is this the final design? The game is built from it.' : 'Is this the final concept? Everything after it is made from it.'),
      concept(), levels.node, runButton(action.label, order({ version: action.version }), done));
  } else if (action.type === 'launch') {
    const last = stages.findLast(stage => stage.state === 'done');
    if (last && action.label.startsWith('Approve')) parts.push(el('p', {}, 'Look at the result (' + last.name + ') below before you go on.'));
    parts.push(levels.node, runButton(action.label, order(), done));
  } else if (action.type === 'finish') {
    parts.push(el('p', {}, 'It is in Unreal. Approve it to finish the art steps' + (isScreen(art) ? '.' : '; that also approves the animation still in review.')),
      versionMedia(art, action.key, versionOf(action.key, action.version), 'In the game ' + idName(art, action.key, action.version)),
      finishButton(art, action, reload, level));
  } else parts.push(el('p', {}, isPortraits(art) ? 'Finished: every portrait is approved.' : 'Finished: it is in the Unreal game and approved.'));
  if (action.redo) parts.push(redoForm(art, action.redo, done, level));
  return parts.filter(Boolean);
}

const voiceTexts = {
  todo: voice => voice.lines + ' lines from WBC2. It can be made at any time, also while Claude works.',
  review: () => 'The voice is ready. Listen and approve it.',
  retake: () => 'You asked for another voice.',
  done: () => 'The voice is approved.',
};
const voicePart = (art, voice, done, listen) => el('div', { class: 'flow-voice', role: 'group', 'aria-label': 'Voice' },
  el('p', {}, el('strong', {}, 'Voice. '), voiceTexts[voice.state](voice)),
  voice.state === 'todo' ? voiceButton(art, done) : button('Listen to the voice', listen, { class: 'quiet' }));

const pictureTexts = {
  todo: 'What the cards of the game show. They show the initials until there is one.',
  review: 'Is this the picture for the cards? Once approved, the next match shows it.',
  retake: 'You asked for another picture.',
  done: 'The cards of the game show this one.',
};
// On black and with the border, as the game draws it; beside it the one of WBC2 (T534).
const cardPicture = (src, label) => el('figure', {}, el('img', { src, alt: label }), el('figcaption', { class: 'muted' }, label));

// The pose and the side, until it fits. Read at the press.
function pictureView({ clips, view }) {
  const range = (id, label, value, max, step, unit) => {
    const shown = el('output', { for: id }, value + unit);
    const input = el('input', { id, type: 'range', min: '0', max: String(max), step: String(step), value: String(value) });
    input.addEventListener('input', () => { shown.textContent = input.value + unit; });
    return { input, node: el('div', { class: 'edit-field' }, el('label', { for: id }, label, ' ', shown), input) };
  };
  const turn = range('picture-turn', 'Turn', view.turn, 360, 5, '°');
  const up = range('picture-up', 'Seen from above', view.up, 90, 5, '°');
  const pose = clips.length ? el('select', { id: 'picture-clip' }, clips.map(clip => el('option', { value: clip }, clip.replaceAll('-', ' ')))) : null;
  if (pose) pose.value = view.clip;
  const at = pose && range('picture-at', 'Moment of the animation', Math.round(view.at * 100), 100, 5, '%');
  return {
    node: el('div', { class: 'picture-view' }, turn.node, up.node,
      pose ? [el('div', { class: 'edit-field' }, el('label', { for: 'picture-clip' }, 'Pose'), pose), at.node] : null),
    read: () => ({ turn: Number(turn.input.value), up: Number(up.input.value), ...(pose ? { clip: pose.value, at: Number(at.input.value) / 100 } : {}) }),
  };
}

function picturePart(art, picture, reload) {
  const { state, version, image, original, shown, wait } = picture;
  const now = state === 'done' ? shown ?? image : image ?? shown;
  const pictures = [now && cardPicture(now, state === 'review' ? 'New picture' : 'Picture on the cards'),
    state === 'review' && shown ? cardPicture(shown, 'In the game now') : null, original && cardPicture(original, 'WBC2 original')].filter(Boolean);
  const view = wait ? null : pictureView(picture);
  return el('div', { class: 'flow-voice', role: 'group', 'aria-label': 'Picture', id: 'picture', tabindex: '-1' },
    el('p', {}, el('strong', {}, 'Picture. '), pictureTexts[state]),
    pictures.length ? el('div', { class: 'card-pictures' }, pictures) : null,
    state === 'review' ? pressOnce('Approve the picture', () => approve(art, 'picture/card', version), reload) : null,
    wait ? el('p', {}, wait) : state === 'todo' ? pictureButton('Make the picture', art, null, reload)
      : el('details', { class: 'run-redo', ...(state === 'retake' ? { open: '' } : {}) }, el('summary', {}, state === 'review' ? 'Not good? Turn it' : 'Make another one'),
        view.node, pictureButton('Make it like this', art, view.read, reload)));
}

// A new effect, or one that exists, with a look at it before choosing (T531).
function vfxForms(art, vfx, effects, busy, done) {
  const base = { race: art.race, unit: art.unit };
  const note = el('textarea', { id: 'vfx-note', rows: '3', maxlength: '4000', placeholder: 'How it should look: shape, colour, strength' });
  const create = el('div', { class: 'vfx-form' }, el('h3', {}, 'Create a new effect'),
    el('label', { for: 'vfx-note' }, 'What do you want? (optional)'), note,
    runButton('Create a new effect', () => ({ ...base, vfx: 'concept', note: note.value }), done));
  if (!effects.length) return el('div', { class: 'vfx-forms' }, create);
  const select = el('select', { id: 'vfx-effect' }, effects.map(({ id, name }) => el('option', { value: id }, name)));
  const look = el('div', { class: 'effect-clips' });
  const show = () => {
    const { tells, clips } = effects.find(effect => effect.id === select.value);
    const video = clips.length ? el('video', { src: '/effects-media/' + clips[0].file + '.mp4', poster: '/effects-media/' + clips[0].file + '.jpg',
      controls: '', loop: '', muted: '', playsinline: '', preload: 'none', 'aria-label': clips[0].label }) : null;
    look.replaceChildren(el('figure', {}, video ?? '', el('figcaption', { class: 'muted' }, tells)));
  };
  select.value = vfx.used[0] && effects.some(({ id }) => id === vfx.used[0].id) ? vfx.used[0].id : effects[0].id;
  select.addEventListener('change', show);
  show();
  const wish = el('input', { id: 'vfx-wish', maxlength: '400', autocomplete: 'off' });
  const stop = !vfx.inGame ? 'It can be linked once ' + art.name + ' is in Unreal.' : busy ? 'Claude is working on the unit. The effect goes into Unreal after that.' : null;
  return el('div', { class: 'vfx-forms' }, create, el('div', { class: 'vfx-form' }, el('h3', {}, 'Use one that exists'),
    el('div', { class: 'edit-field' }, el('label', { for: 'vfx-effect' }, 'Effect'), select), look,
    stop ? el('p', {}, stop) : [el('div', { class: 'edit-field' }, el('label', { for: 'vfx-wish' }, 'What should change on this unit? (optional)'), wish),
      runButton('Use this effect', () => ({ ...base, vfx: 'unreal', effect: select.value, note: wish.value }), done),
      el('small', { class: 'muted' }, 'Claude links it to the unit and makes its pictures and film in the game again.')]));
}

function vfxPart(art, vfx, { run, paired, effects, busy, done, reload }) {
  const { action, used } = vfx;
  const open = run && isOpen(run);
  const media = (key, id, label) => versionMedia(art, key, art.slots[key].versions.find(version => version.id === id), label);
  const orders = { race: art.race, unit: art.unit, vfx: 'unreal', version: action.version };
  const parts = [el('p', {}, el('strong', {}, 'VFX. '), used.length ? 'In the game now: ' + used.map(({ name }) => name).join(', ') + '.' : 'The special effects of the attack.')];
  if (run) parts.push(el('div', { class: 'run-line' }, stateBadge(run), ' ', el('span', { class: 'muted' }, run.message)), runDetails(run, paired));
  if (!open) {
    if (action.type === 'approve') {
      parts.push(el('p', {}, 'Is this the effect you want?'), media(action.key, action.version, 'Effect concept'),
        action.wait || busy ? pressOnce('Approve the concept', () => approve(art, action.key, action.version), reload) : runButton(action.label, orders, done));
    } else if (action.type === 'launch') {
      parts.push(el('p', {}, 'The concept is approved.'), action.wait || busy ? null : runButton(action.label, orders, done));
    } else if (action.type === 'finish') {
      parts.push(el('p', {}, 'The effect is in Unreal.' + (action.assembled ? ' Approving it also approves the new film of the unit.' : '')),
        media(action.key, action.version, 'Effect in Unreal'),
        action.assembled ? media('model/assembled', action.assembled, art.name + ' with the effect') : null,
        busy ? null : finishVfxButton(art, action, reload));
    }
    if (['approve', 'launch', 'finish'].includes(action.type) && (action.wait || busy)) {
      parts.push(el('p', {}, action.wait ? action.wait + ' The effect goes in after that.' : 'Claude is working on the unit. The effect goes on after that.'));
    }
    const forms = vfxForms(art, vfx, effects, busy, done);
    parts.push(action.type === 'start' ? forms
      : el('details', { class: 'run-redo' }, el('summary', {}, action.type === 'end' ? 'Create a new effect or use another' : 'Not good? Create a new effect or use another'), forms));
  }
  return el('div', { class: 'flow-voice', role: 'group', 'aria-label': 'VFX', id: 'vfx', tabindex: '-1' }, parts.filter(Boolean));
}

// What the reviewer agent approved and the owner may not have seen (T650).
function reviewedPart(art) {
  const found = Object.entries(art.slots).flatMap(([key, slot]) => slot.versions
    .filter(({ id, approval }) => id === slot.approved && approval?.by === 'reviewer').map(version => ({ key, version })));
  if (!found.length) return null;
  return el('details', { class: 'run-redo' }, el('summary', {}, 'Approved by the reviewer, not by you (' + found.length + ')'),
    el('ul', { 'aria-label': 'Approved by the reviewer' }, found.map(({ key, version }) =>
      el('li', {}, el('strong', {}, key + ' ' + idName(art, key, version.id)), ' ', version.approval.reason))),
    el('p', { class: 'muted' }, 'Do you want something else? Request a new version on its card.'));
}

// The versions a decision shows. This page may have been opened before they came.
const shownIn = ({ action, vfx }) => [...(['pick', 'each'].includes(action.type) ? action.options : ['approve', 'finish'].includes(action.type) ? [action] : []),
  ...(action.along ?? []).filter(entry => entry.type === 'approve'),
  ...(vfx?.action.version ? [vfx.action] : []), ...(vfx?.action.assembled ? [{ key: 'model/assembled', version: vfx.action.assembled }] : [])];
const hasAll = (art, flow) => shownIn(flow).every(({ key, version }) => art.slots[key]?.versions.some(entry => entry.id === version));

export function showBeside(root, id) {
  const target = root.querySelector('#' + id);
  target?.focus({ preventScroll: true });
  target?.scrollIntoView({ block: 'start' });
}

// `reload` brings the page up to date when a run ends or a new version came.
// `level` is the level of the building on the page.
export function flowPanel(art, reload, listen, level = 1) {
  const body = el('div');
  const node = el('section', { class: 'panel flow-panel', 'aria-label': 'Flow' }, el('h2', {}, 'Flow'), body);
  let shown = '';
  let first = true;
  let wereOpen = [];
  let effects = null; // those a unit can take
  async function draw() {
    const [all, runs] = await Promise.all([loadFlow(art), loadRuns().catch(() => null)]);
    // The levels are what this level shows; the voice and the effects are of the whole unit.
    const flow = all && { level, ...(all.levels?.find(entry => entry.level === level) ?? all), voice: all.voice, picture: all.picture, upgrades: all.upgrades, vfx: all.vfx, auto: all.auto };
    if (!flow) {
      node.hidden = true;
      return;
    }
    const mine = runs?.runs.filter(entry => entry.race === art.race && entry.unit === art.unit) ?? [];
    const run = mine.find(entry => (entry.track ?? 'art') === 'art');
    const vfxRun = mine.find(entry => entry.track === 'vfx');
    const upgradeRun = mine.find(entry => entry.track === 'upgrades');
    // The Unreal part of the effects writes the film of the unit, so the stages wait for it.
    const alone = Boolean(vfxRun?.alone && isOpen(vfxRun));
    const open = Boolean(run && isOpen(run)) || alone;
    const everything = Boolean(run?.auto && isOpen(run));
    const nowOpen = [run, vfxRun, upgradeRun].filter(entry => entry && isOpen(entry)).map(entry => entry.id);
    if (wereOpen.some(id => !nowOpen.includes(id)) || (!nowOpen.length && !hasAll(art, flow))) {
      wereOpen = [];
      await reload();
      return;
    }
    wereOpen = nowOpen;
    // Its files came while another run is open: the page shows them when that one ends.
    const vfx = flow.vfx && (hasAll(art, { action: {}, vfx: flow.vfx }) ? flow.vfx : null);
    effects ??= Object.entries((await api('/api/effects').catch(() => null))?.effects ?? {})
      .filter(([, effect]) => effect.state === 'made' && effect.units).map(([id, effect]) => ({ id, ...effect }));
    // Drawn again only when something changed, so a note being typed stays.
    const now = JSON.stringify([flow, [run, vfxRun, upgradeRun].map(entry => [entry?.id, entry?.state, entry?.message]), runs?.paired]);
    if (now === shown) return;
    shown = now;
    body.replaceChildren(...[
      ...stageTrack(flow.stages, flow),
      run ? el('div', { class: 'run-line' }, stateBadge(run), ' ', el('span', { class: 'muted' }, run.message)) : null,
      run ? runDetails(run, runs.paired) : null,
      everything ? el('p', {}, 'Claude does everything, up to Unreal, and a reviewer approves each result. To stop it, answer Claude.') : null,
      ...(open ? (alone ? [el('p', {}, 'The stages wait while Claude puts the effect in Unreal.')] : []) : decision(art, flow, draw, reload)),
      !nowOpen.length && flow.auto?.left.length ? autoForm(art, flow.auto.left, draw) : null,
      reviewedPart(art),
      // One chat makes all of it: nothing to press beside it.
      ...(everything ? [] : [flow.voice ? voicePart(art, flow.voice, reload, listen) : null,
      flow.picture ? picturePart(art, flow.picture, reload) : null,
      flow.upgrades ? upgradesPart(art, flow.upgrades, { run: upgradeRun, paired: runs?.paired, done: draw }) : null,
      vfx ? vfxPart(art, vfx, { run: vfxRun, paired: runs?.paired, effects, busy: Boolean(run && isOpen(run)), done: draw, reload }) : null]),
    ].filter(Boolean));
    if (first && ['#vfx', '#picture', '#upgrades'].includes(location.hash)) showBeside(node, location.hash.slice(1));
    first = false;
  }
  void draw();
  const stop = whileVisible(() => (node.isConnected ? draw() : stop()));
  // Something was approved or asked for on a card.
  node.refresh = () => void draw();
  return node;
}
