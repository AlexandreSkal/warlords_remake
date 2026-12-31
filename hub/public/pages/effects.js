// Special effects (T280): our films beside what the reference games do.
import { api } from '../api.js';
import { el, link, list, main } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { artUrl } from '../art-data.js';
import { heading } from '../components/page.js';
import { isOpen, loadRuns, runButton, runDetails, stateBadge, whileVisible } from '../components/runs.js';

const path = 'effects/library.json';
const states = { made: 'In Unreal', idea: 'Idea' };

function region(id, title, field, ...children) {
  const name = 'effect-' + id;
  return el('section', { class: 'panel effect', ...(field && { id: field }), 'aria-labelledby': name },
    el('div', { class: 'section-heading' }, el('h3', { id: name }, title), field && commentButton(path, field, title)),
    ...children);
}

const clip = ({ file, label }) => el('figure', {},
  el('video', { src: '/effects-media/' + file + '.mp4', poster: '/effects-media/' + file + '.jpg?w=480', controls: '', loop: '',
    muted: '', playsinline: '', preload: 'metadata', 'aria-label': label }),
  el('figcaption', { class: 'muted' }, label));

// The chat about one effect: what it says now, or a note to start one (T536).
function work(id, made, { paired, runs }, done) {
  const run = runs.find(entry => entry.track === 'effect' && entry.effect === id);
  const parts = run ? [el('div', { class: 'run-line' }, stateBadge(run), ' ', el('span', { class: 'muted' }, run.message)), runDetails(run, paired)] : [];
  if (!run || !isOpen(run)) {
    const field = 'redo-effect-' + id;
    const note = el('textarea', { id: field, rows: '3', maxlength: '4000', placeholder: made ? 'What looks wrong, what you want instead' : 'How it should look' });
    parts.push(el('details', { class: 'run-redo' }, el('summary', {}, made ? 'Redo this effect' : 'Make this effect'),
      el('p', { class: 'muted' }, 'It opens a chat with Claude. The new film comes to this page, and you answer here or in Orca until it is right.'),
      el('label', { for: field }, made ? 'What should change?' : 'What do you want?'), note,
      runButton('Start the chat', () => ({ redoEffect: id, note: note.value }), done)));
  }
  return parts;
}

function effect([id, { name, state, tells, ours, clips, units, games: theirs }], games, slot) {
  return region(id, name, 'effects.' + id,
    el('p', {}, el('span', { class: 'badge ' + (state === 'made' ? 'badge-decided' : 'badge-open') }, states[state] ?? state), ' ', tells),
    clips.length ? el('div', { class: 'effect-clips' }, clips.map(clip)) : null,
    ours.length ? list(ours) : null,
    units?.length ? el('p', {}, el('strong', {}, 'Used by: '), units.flatMap((unit, index) => [index ? ', ' : '', link(unit.split('/')[1].replaceAll('-', ' '), artUrl(...unit.split('/')) + '#vfx')])) : null,
    slot,
    el('dl', { class: 'effect-games' }, Object.entries(theirs).flatMap(([game, text]) =>
      [el('dt', {}, games[game]?.name ?? game), el('dd', {}, text)])));
}

// Nothing at all when there is no such point.
const points = (title, found) => found.length ? [el('h2', {}, title),
  el('div', { class: 'effect-questions' }, found.map(([id, { ask, now, recommend, decided }]) =>
    region('ask-' + id, ask, 'questions.' + id,
      decided ? el('p', {}, el('strong', {}, 'Decided: '), decided) : el('p', {}, el('strong', {}, 'Now: '), now),
      decided ? null : el('p', {}, el('strong', {}, 'Suggestion: '), recommend))))] : [];

export default async function render() {
  const { summary, questions, effects, games } = await api('/api/effects');
  heading('Effects', path);
  const asked = Object.entries(questions);
  const slots = Object.fromEntries(Object.keys(effects).map(id => [id, el('div', { class: 'effect-work' })]));
  const shown = {};
  // A chat that moved is drawn again, but not under what the owner reads or writes.
  const draw = async pressed => {
    const now = await loadRuns().catch(() => null);
    if (!now) return;
    for (const [id, slot] of Object.entries(slots)) {
      const state = JSON.stringify([now.paired, now.runs.filter(run => run.track === 'effect' && run.effect === id).map(run => [run.id, run.state, run.message])[0]]);
      if (state === shown[id] || (pressed?.effect !== id && slot.querySelector('details[open]'))) continue;
      shown[id] = state;
      slot.replaceChildren(...work(id, effects[id].state === 'made', now, draw).filter(Boolean));
    }
  };
  main.append(el('p', {}, summary),
    ...points('To decide', asked.filter(([, { decided }]) => !decided)),
    el('h2', {}, 'Effects of our game'),
    ...Object.entries(effects).map(entry => effect(entry, games, slots[entry[0]])),
    ...points('Decided', asked.filter(([, { decided }]) => decided)),
    el('h2', {}, 'What the other games do'),
    ...Object.entries(games).map(([id, { name, summary: text, sources }]) => region('game-' + id, name, null,
      el('p', {}, text), sources.length ? list(sources.map(({ label, url }) => link(label, url))) : null)));
  await draw();
  whileVisible(draw);
}
