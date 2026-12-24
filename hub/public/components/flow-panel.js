// The next decision about a unit, with everything needed to take it on a phone:
// the pictures, one button to go on and one to ask for something else (T176).
import { el, empty } from '../dom.js';
import { idName, versionMedia } from '../art-data.js';
import { isOpen, loadFlow, loadRuns, redoForm, runButton, runDetails, stateBadge, whileVisible } from './runs.js';

export function stageTrack(stages) {
  return el('ol', { class: 'flow-track', 'aria-label': 'Stages' }, stages.map(stage =>
    el('li', { class: 'flow-' + stage.state, ...(stage.state === 'now' ? { 'aria-current': 'step' } : {}) }, stage.name)));
}

function decision(art, { action, stages }, done) {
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
  } else parts.push(el('p', {}, 'Everything up to the animation is here. The Unreal steps come next, in a chat.'));
  if (action.redo) parts.push(redoForm(art, action.redo, done));
  return parts;
}

// The versions a decision shows. This page may have been opened before they came.
const shownIn = ({ action }) => (action.type === 'pick' ? action.options : action.type === 'approve' ? [action] : []);
const hasAll = (art, flow) => shownIn(flow).every(({ key, version }) => art.slots[key]?.versions.some(entry => entry.id === version));

// `reload` brings the page up to date when a run ends or a new version came.
export function flowPanel(art, reload) {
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
    body.replaceChildren(stageTrack(flow.stages), ...[
      run ? el('div', { class: 'run-line' }, stateBadge(run), ' ', el('span', { class: 'muted' }, run.message)) : null,
      run ? runDetails(run, runs.paired) : null,
      ...(open ? [] : decision(art, flow, draw)),
    ].filter(Boolean));
  }
  void draw();
  const stop = whileVisible(() => (node.isConnected ? draw() : stop()));
  return node;
}
