// The pictures of the upgrades of a building (T553): researches and next levels, each
// beside the WBC2 one it was drawn from. They are in the game without an approval.
import { el } from '../dom.js';
import { isOpen, runButton, runDetails, stateBadge } from './runs.js';

const words = { todo: 'Not made yet', retake: 'You asked for another one' };

export const upgradeCards = items => el('ul', { class: 'upgrade-cards', 'aria-label': 'Upgrades' }, items.map(item => el('li', { class: 'card-pictures' },
  item.image ? el('img', { src: item.image, alt: item.name, loading: 'lazy' }) : el('span', { class: 'upgrade-none', 'aria-hidden': 'true' }, '?'),
  el('img', { src: item.original, alt: item.name + ', WBC2 original', loading: 'lazy' }),
  el('div', { class: 'upgrade-text' }, el('strong', {}, item.name), item.effect ? el('small', { class: 'muted' }, item.effect) : null,
    words[item.state] ? el('small', {}, el('span', { class: 'badge badge-open' }, words[item.state])) : null))));

// Asks for one again. The steps that share its drawing change with it.
function again(art, items, done) {
  const made = items.filter(item => item.version && items.find(other => other.same === item.same && other.version) === item);
  if (!made.length) return null;
  const names = item => items.filter(other => other.same === item.same).map(({ name }) => name).join(', ');
  const base = 'upgrade-' + art.race + '-' + art.unit;
  const select = el('select', { id: base }, made.map(item => el('option', { value: item.slot }, names(item))));
  const note = el('textarea', { id: base + '-note', rows: '3', maxlength: '4000', placeholder: 'What was wrong, what you want instead' });
  return el('details', { class: 'run-redo' }, el('summary', {}, 'Not good? Ask for another one'),
    el('div', { class: 'edit-field' }, el('label', { for: base }, 'Which one?'), select),
    el('label', { for: base + '-note' }, 'What should change?'), note,
    runButton('Draw it again', () => {
      const item = made.find(entry => entry.slot === select.value);
      return { race: art.race, unit: art.unit, slot: item.slot, version: item.version, note: note.value };
    }, done, { class: 'quiet' }));
}

// `run` is the last chat about them, or none.
export function upgradeWork(art, { state, items }, { run, paired, done }) {
  const open = run && isOpen(run);
  return [run ? el('div', { class: 'run-line' }, stateBadge(run), ' ', el('span', { class: 'muted' }, run.message)) : null,
    run ? runDetails(run, paired) : null,
    open || state !== 'todo' ? null : runButton('Draw the missing pictures', { race: art.race, unit: art.unit, upgrades: true }, done, { class: 'quiet' }),
    open ? null : again(art, items, done)].filter(Boolean);
}

export const upgradesPart = (art, upgrades, work) => el('div', { class: 'flow-voice', role: 'group', 'aria-label': 'Upgrades', id: 'upgrades', tabindex: '-1' },
  el('p', {}, el('strong', {}, 'Upgrades. '), upgrades.made + ' of ' + upgrades.total + ' have a picture. The cards of the game show them without an approval.'),
  upgradeCards(upgrades.items), ...upgradeWork(art, upgrades, work));
