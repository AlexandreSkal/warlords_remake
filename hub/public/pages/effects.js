// Special effects (T280): our films beside what the reference games do.
import { api } from '../api.js';
import { el, link, list, main } from '../dom.js';
import { commentButton } from '../components/comments.js';
import { artUrl } from '../art-data.js';
import { heading } from '../components/page.js';

const path = 'effects/library.json';
const states = { made: 'In Unreal', idea: 'Idea' };

function region(id, title, field, ...children) {
  const name = 'effect-' + id;
  return el('section', { class: 'panel effect', ...(field && { id: field }), 'aria-labelledby': name },
    el('div', { class: 'section-heading' }, el('h3', { id: name }, title), field && commentButton(path, field, title)),
    ...children);
}

const clip = ({ file, label }) => el('figure', {},
  el('video', { src: '/effects-media/' + file + '.mp4', poster: '/effects-media/' + file + '.jpg', controls: '', loop: '',
    muted: '', playsinline: '', preload: 'metadata', 'aria-label': label }),
  el('figcaption', { class: 'muted' }, label));

function effect([id, { name, state, tells, ours, clips, units, games: theirs }], games) {
  return region(id, name, 'effects.' + id,
    el('p', {}, el('span', { class: 'badge ' + (state === 'made' ? 'badge-decided' : 'badge-open') }, states[state] ?? state), ' ', tells),
    clips.length ? el('div', { class: 'effect-clips' }, clips.map(clip)) : null,
    ours.length ? list(ours) : null,
    units?.length ? el('p', {}, el('strong', {}, 'Used by: '), units.flatMap((unit, index) => [index ? ', ' : '', link(unit.split('/')[1].replaceAll('-', ' '), artUrl(...unit.split('/')) + '#vfx')])) : null,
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
  main.append(el('p', {}, summary),
    ...points('To decide', asked.filter(([, { decided }]) => !decided)),
    el('h2', {}, 'Effects of our game'),
    ...Object.entries(effects).map(entry => effect(entry, games)),
    ...points('Decided', asked.filter(([, { decided }]) => decided)),
    el('h2', {}, 'What the other games do'),
    ...Object.entries(games).map(([id, { name, summary: text, sources }]) => region('game-' + id, name, null,
      el('p', {}, text), sources.length ? list(sources.map(({ label, url }) => link(label, url))) : null)));
}
