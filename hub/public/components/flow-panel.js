// The next decision about a unit, with everything needed to take it on a phone:
// the pictures, one button to go on and one to ask for something else (T176).
import { button, el, empty } from '../dom.js';
import { idName, versionMedia } from '../art-data.js';
import { finishButton, isOpen, loadFlow, loadRuns, redoForm, runButton, runDetails, stateBadge, voiceButton, whileVisible } from './runs.js';

// The voice stands apart at the end: it can be made at any time (T267).
export function stageTrack(stages, voice) {
  return el('ol', { class: 'flow-track', 'aria-label': 'Stages' }, [...stages.map(stage =>
    el('li', { class: 'flow-' + stage.state, ...(stage.state === 'now' ? { 'aria-current': 'step' } : {}) }, stage.name)),
  ...(voice ? [el('li', { class: 'flow-side flow-' + ({ review: 'now', retake: 'now' }[voice.state] ?? voice.state) }, 'Voice')] : [])]);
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
    parts.push(levels.node, el('p', {}, 'Choose one. Claude refines it into the final concept.'),
      action.options.length ? el('div', { class: 'flow-options' }, action.options.map(option =>
        el('article', { class: 'art-slot', 'aria-label': option.title }, el('h3', {}, option.title),
          versionMedia(art, option.key, versionOf(option.key, option.version), option.title),
          runButton('Choose ' + option.title, order({ option: option.key }), done)))) : empty('No options yet.'));
  } else if (action.type === 'approve') {
    parts.push(el('p', {}, 'Is this the final concept? Everything after it is made from it.'),
      concept(), levels.node, runButton(action.label, order({ version: action.version }), done));
  } else if (action.type === 'launch') {
    const last = stages.findLast(stage => stage.state === 'done');
    if (last && action.label.startsWith('Approve')) parts.push(el('p', {}, 'Look at the result (' + last.name + ') below before you go on.'));
    parts.push(levels.node, runButton(action.label, order(), done));
  } else if (action.type === 'finish') {
    parts.push(el('p', {}, 'It is in Unreal. Approve it to finish the art steps; that also approves the animation still in review.'),
      versionMedia(art, action.key, versionOf(action.key, action.version), 'In the game ' + idName(art, action.key, action.version)),
      finishButton(art, action, reload, level));
  } else parts.push(el('p', {}, 'Finished: it is in the Unreal game and approved.'));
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

// The versions a decision shows. This page may have been opened before they came.
const shownIn = ({ action }) => [...(action.type === 'pick' ? action.options : ['approve', 'finish'].includes(action.type) ? [action] : []),
  ...(action.along ?? []).filter(entry => entry.type === 'approve')];
const hasAll = (art, flow) => shownIn(flow).every(({ key, version }) => art.slots[key]?.versions.some(entry => entry.id === version));

// `reload` brings the page up to date when a run ends or a new version came.
// `level` is the level of the building on the page.
export function flowPanel(art, reload, listen, level = 1) {
  const body = el('div');
  const node = el('section', { class: 'panel flow-panel', 'aria-label': 'Flow' }, el('h2', {}, 'Flow'), body);
  let shown = '';
  let wasOpen = false;
  async function draw() {
    const [all, runs] = await Promise.all([loadFlow(art), loadRuns().catch(() => null)]);
    // The levels are what this level shows; the voice is of the whole unit.
    const flow = all && { level, ...(all.levels?.find(entry => entry.level === level) ?? all), voice: all.voice };
    if (!flow) {
      node.hidden = true;
      return;
    }
    const run = runs?.runs.find(entry => entry.race === art.race && entry.unit === art.unit);
    const open = Boolean(run && isOpen(run));
    if ((wasOpen && !open) || (!open && !hasAll(art, flow))) {
      wasOpen = false;
      await reload();
      return;
    }
    wasOpen = open;
    // Drawn again only when something changed, so a note being typed stays.
    const now = JSON.stringify([flow, run?.id, run?.state, run?.message, runs?.paired]);
    if (now === shown) return;
    shown = now;
    body.replaceChildren(stageTrack(flow.stages, flow.voice), ...[
      run ? el('div', { class: 'run-line' }, stateBadge(run), ' ', el('span', { class: 'muted' }, run.message)) : null,
      run ? runDetails(run, runs.paired) : null,
      ...(open ? [] : decision(art, flow, draw, reload)),
      flow.voice ? voicePart(art, flow.voice, reload, listen) : null,
    ].filter(Boolean));
  }
  void draw();
  const stop = whileVisible(() => (node.isConnected ? draw() : stop()));
  // Something was approved or asked for on a card.
  node.refresh = () => void draw();
  return node;
}
