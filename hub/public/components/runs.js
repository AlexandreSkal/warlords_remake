// Starting and following Claude runs from the Hub (T176).
import { button, el } from '../dom.js';
import { api } from '../api.js';
import { announce } from './comments.js';

export const loadRuns = () => api('/api/runs');
export const loadFlow = art => api('/api/flow/' + art.race + '/' + art.unit).catch(() => null);
export const isOpen = run => ['starting', 'working', 'needs-you', 'unknown'].includes(run.state);

const stateNames = { starting: 'Starting', working: 'Working', 'needs-you': 'Needs you', done: 'Finished', closed: 'Chat closed', unknown: 'Orca is not answering' };
export const stateBadge = run => el('span', { class: 'status-badge run-' + run.state }, stateNames[run.state]);

// Asks for the code the PC shows. Resolves to true once this device is paired.
function pairDevice() {
  return new Promise(resolve => {
    const error = el('p', { class: 'field-error', role: 'alert' });
    let paired = false;
    const input = el('input', { id: 'pair-code', inputmode: 'numeric', autocomplete: 'one-time-code', required: '', maxlength: '9' });
    const form = el('form', {}, el('h2', {}, 'Pair this device'),
      el('p', {}, 'Claude can do anything on the PC, so the Hub starts it only from devices you paired. On the PC, or in any Orca chat, run:'),
      el('pre', {}, 'node hub/server/pair.js'),
      el('div', { class: 'edit-field' }, el('label', { for: 'pair-code' }, 'Code'), input), error,
      el('div', { class: 'actions' }, button('Cancel', () => dialog.close(), { class: 'quiet' }), el('button', { type: 'submit' }, 'Pair')));
    const dialog = el('dialog', { 'aria-label': 'Pair this device' }, form);
    form.addEventListener('submit', async event => {
      event.preventDefault();
      try {
        await api('/api/devices/pair', { code: input.value });
        paired = true;
        dialog.close();
      } catch (failure) {
        error.textContent = failure.message;
      }
    });
    dialog.addEventListener('close', () => { dialog.remove(); resolve(paired); });
    document.body.append(dialog);
    dialog.showModal();
  });
}

// Pairs first when needed. Resolves to the run, or null when the owner gave up.
// `input` may be a function, called after that.
export const isPaired = async () => (await loadRuns()).paired || await pairDevice();

export async function startRun(input) {
  if (!await isPaired()) return null;
  const run = await api('/api/runs', typeof input === 'function' ? await input() : input);
  announce('Claude started on ' + run.name + '. The chat is in Orca too.');
  return run;
}

// The Hub makes the voice itself, in a few seconds (T267).
async function makeVoice({ race, unit }) {
  if (!await isPaired()) return null;
  announce('Making the voice…');
  const made = await api('/api/voice/' + race + '/' + unit, {});
  announce('The voice of ' + made.name + ' is ready: ' + made.lines + ' lines.');
  return made;
}
export const voiceButton = (art, done) => pressOnce('Make the voice', () => makeVoice(art), done, { class: 'quiet' });

// The Hub makes the picture on the cards itself too (T534). `view` is asked for at the press.
export const pictureButton = (label, art, view, done, attrs = { class: 'quiet' }) => pressOnce(label, async () => {
  if (!await isPaired()) return null;
  announce('Making the picture…');
  const made = await api('/api/picture/' + art.race + '/' + art.unit, { view: view?.() ?? {} });
  announce('The picture of ' + made.name + ' is ready.');
  return made;
}, done, attrs);

// The owner saw it in the game: the last steps are done, and no chat starts (T371).
async function finishArt({ race, unit }, version, level) {
  if (!await isPaired()) return null;
  const flow = await api('/api/flow/' + race + '/' + unit + '/finish', { version, level });
  announce('Approved in the game. All art steps are done' + (level > 1 ? ' for level ' + level : '') + '.');
  return flow;
}
export const finishButton = (art, action, done, level = 1) => pressOnce(action.label, () => finishArt(art, action.version, level), done);

// The owner likes the effect, and with it the new film of the unit (T531).
export const finishVfxButton = (art, { label, version, assembled }, done) => pressOnce(label, async () => {
  if (!await isPaired()) return null;
  const now = await api('/api/vfx/' + art.race + '/' + art.unit + '/finish', { version, assembled });
  announce('The effect is approved.');
  return now;
}, done);

// A button that starts a run, once, and says what went wrong next to it.
export const runButton = (label, input, done, attrs) => pressOnce(label, () => startRun(input), done, attrs);

// One chat for all that is left; a reviewer agent approves in the owner's place (T650). It
// spends credits and takes long, so it says what it does before the button.
export function autoForm(art, left, done) {
  const id = 'auto-' + art.race + '-' + art.unit;
  const note = el('textarea', { id, rows: '3', maxlength: '4000', placeholder: 'What matters to you in this one' });
  return el('details', { class: 'run-redo' }, el('summary', {}, 'Do everything, up to Unreal'),
    el('p', {}, 'Claude makes all that is left: ' + left.join(', ') + '. Another agent reviews each result and approves it for you, and first looks for models that can be used again. It takes hours and uses Tripo credits.'),
    el('label', { for: id }, 'What should Claude know? (optional)'), note,
    runButton('Do everything', () => ({ race: art.race, unit: art.unit, auto: true, note: note.value }), done));
}

export function pressOnce(label, task, done, attrs = {}) {
  const error = el('p', { class: 'field-error', role: 'alert' });
  const control = button(label, async () => {
    control.disabled = true;
    error.textContent = '';
    try {
      const run = await task();
      if (run) return await done(run);
    } catch (failure) {
      error.textContent = failure.message;
    }
    control.disabled = false;
  }, attrs);
  return el('div', { class: 'run-button' }, control, error);
}

// "Not good": a note, then a new round of the same stage.
export function redoForm(art, redo, done, level = 1) {
  const id = 'redo-' + art.race + '-' + art.unit;
  const note = el('textarea', { id, rows: '3', maxlength: '4000', placeholder: 'What was wrong, what you want instead' });
  return el('details', { class: 'run-redo' }, el('summary', {}, 'Not good? ' + redo.label),
    el('label', { for: id }, 'What should change?'), note,
    runButton(redo.label, () => ({ race: art.race, unit: art.unit, stage: redo.stage, ...(level > 1 ? { level } : {}), redo: true, note: note.value }), done, { class: 'quiet' }));
}

// The last thing Claude said, and a place to answer.
export function runDetails(run, paired) {
  if (!paired || !run.session) return null;
  const body = el('div', { class: 'run-messages' });
  const id = 'reply-' + run.id;
  const text = el('textarea', { id, rows: '2', maxlength: '4000', required: '' });
  const error = el('p', { class: 'field-error', role: 'alert' });
  const form = el('form', {}, el('label', { for: id }, 'Answer Claude'), text, el('button', { type: 'submit' }, 'Send'), error);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    try {
      await api('/api/runs/' + run.id + '/reply', { text: text.value });
      form.reset();
      error.textContent = '';
      announce('Sent to Claude.');
    } catch (failure) {
      error.textContent = failure.message;
    }
  });
  const details = el('details', { class: 'run-details', 'data-run': run.id }, el('summary', {}, run.state === 'needs-you' ? 'Read and answer' : 'What Claude said'), body, form);
  details.addEventListener('toggle', async () => {
    if (!details.open) return;
    body.replaceChildren(el('p', { role: 'status' }, 'Loading…'));
    try {
      const { messages } = await api('/api/runs/' + run.id);
      body.replaceChildren(...(messages.length ? messages.map(message => el('p', { class: 'run-message' }, message)) : [el('p', { class: 'empty' }, 'Nothing yet.')]));
    } catch (failure) {
      body.replaceChildren(el('p', { class: 'field-error' }, failure.message));
    }
  });
  return details;
}

// Calls `tick` every ten seconds while the page is on the screen.
export function whileVisible(tick) {
  const timer = setInterval(() => { if (!document.hidden) void tick(); }, 10_000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) void tick(); });
  return () => clearInterval(timer);
}
