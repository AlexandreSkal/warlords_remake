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

function decision(art, { action, stages }, done, reload) {
  const base = { race: art.race, unit: art.unit, stage: action.stage };
  const versionOf = (key, id) => art.slots[key].versions.find(version => version.id === id);
  const parts = [];
  if (action.type === 'pick') {
    parts.push(el('p', {}, 'Choose one. Claude refines it into the final concept.'),
      action.options.length ? el('div', { class: 'flow-options' }, action.options.map(option =>
        el('article', { class: 'art-slot', 'aria-label': option.title }, el('h3', {}, option.title),
          versionMedia(art, option.key, versionOf(option.key, option.version), option.title),
          runButton('Choose ' + option.title, { ...base, option: option.key }, done)))) : empty('No options yet.'));
  } else if (action.type === 'approve') {
    parts.push(el('p', {}, 'Is this the final concept? Everything after it is made from it.'),
      versionMedia(art, action.key, versionOf(action.key, action.version), 'Concept ' + idName(art, action.key, action.version)),
      runButton(action.label, { ...base, version: action.version }, done));
  } else if (action.type === 'launch') {
    const last = stages.findLast(stage => stage.state === 'done');
    if (last && action.label.startsWith('Approve')) parts.push(el('p', {}, 'Look at the result (' + last.name + ') below before you go on.'));
    parts.push(runButton(action.label, base, done));
  } else if (action.type === 'finish') {
    parts.push(el('p', {}, 'It is in Unreal. Approve it to finish the art steps; that also approves the animation still in review.'),
      versionMedia(art, action.key, versionOf(action.key, action.version), 'In the game ' + idName(art, action.key, action.version)),
      finishButton(art, action, reload));
  } else parts.push(el('p', {}, 'Finished: it is in the Unreal game and approved.'));
  if (action.redo) parts.push(redoForm(art, action.redo, done));
  return parts;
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
const shownIn = ({ action }) => (action.type === 'pick' ? action.options : ['approve', 'finish'].includes(action.type) ? [action] : []);
const hasAll = (art, flow) => shownIn(flow).every(({ key, version }) => art.slots[key]?.versions.some(entry => entry.id === version));

// `reload` brings the page up to date when a run ends or a new version came.
export function flowPanel(art, reload, listen) {
  const body = el('div');
  const node = el('section', { class: 'panel flow-panel', 'aria-label': 'Flow' }, el('h2', {}, 'Flow'), body);
  let shown = '';
  let wasOpen = false;
  async function draw() {
    const [flow, runs] = await Promise.all([loadFlow(art), loadRuns().catch(() => null)]);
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
