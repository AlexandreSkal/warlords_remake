// The screens of the game (T538): their list in the UI page, and every option of
// one beside each other, to compare, to start again from another or to ask for more.
import { button, el, empty, link } from '../dom.js';
import { artSlug, slotName, versionName } from '../art-compare.js';
import { artUrl, createArt, lightPicture, treeUrl, versionMedia } from '../art-data.js';
import { runButton } from './runs.js';

const failed = version => version.verdict?.result === 'hard_fail';

export function screenOptions(art, done) {
  const design = art.slots['concept/character']?.versions.at(-1);
  // Before there is a design the flow shows them, with the button to choose.
  const options = design ? Object.entries(art.slots).filter(([key]) => key.startsWith('concept/option-')).sort(([a], [b]) => a.localeCompare(b)) : [];
  const card = ([key, slot]) => {
    const version = slot.versions.findLast(entry => !failed(entry)) ?? slot.versions.at(-1);
    const title = slot.title ? slotName(key, slot) : 'Option ' + key.slice('concept/option-'.length).toUpperCase();
    const chosen = design.sources?.some(source => source.startsWith(key + '@'));
    return el('article', { class: 'art-slot', 'aria-label': title },
      el('div', { class: 'section-heading' }, el('h3', {}, title), chosen ? el('span', { class: 'status-badge art-status-approved' }, 'The design comes from this one') : null),
      versionMedia(art, key, version, title), version.note ? el('p', {}, version.note) : null,
      el('p', { class: 'muted' }, versionName(version) + ' · ', link(slot.versions.length === 1 ? 'Genealogy' : slot.versions.length + ' versions', treeUrl(art, key + '@' + version.id))),
      chosen ? null : runButton('Start again from ' + title, () => ({ race: art.race, unit: art.unit, stage: 'concept', option: key }), done, { class: 'quiet' }));
  };
  const note = el('textarea', { id: 'more-options', rows: '3', maxlength: '4000', placeholder: 'What to try: places, sizes, a game to look at' });
  return el('section', { class: 'panel', 'aria-label': 'All options' }, el('h2', {}, 'All options'),
    options.length ? el('div', { class: 'screen-options' }, options.map(card)) : el('p', { class: 'muted' }, 'They stay here, beside each other, after one is chosen.'),
    el('details', { class: 'run-redo' }, el('summary', {}, 'Ask for another option'),
      el('label', { for: 'more-options' }, 'What should it be like?'), note,
      runButton('Draw another option', () => ({ race: art.race, unit: art.unit, more: true, note: note.value }), done)));
}

const stateOf = ({ steps }) => (steps ? steps.done + ' of ' + steps.total + ' steps' + (steps.next ? ' · Next: ' + steps.next : ' · All done') : '');

// What is behind the panels of the match, one set for each civilization (T551): art of kind screen that belongs to a race.
const panelsUnit = 'hud-panels';
const panelsName = 'Panel backgrounds';
const panelsOf = (arts, race) => arts.find(art => art.race === race && art.unit === panelsUnit);

async function firstPanels({ id: race, name }) {
  await createArt({ race, unit: panelsUnit, name: name + ': panel backgrounds', kind: 'screen' }).catch(failure => { if (!failure.existing) throw failure; });
  return { race, unit: panelsUnit, stage: 'options' };
}

export function panelsPanel(arts, races, done) {
  return el('section', { class: 'panel', 'aria-label': panelsName }, el('h2', {}, panelsName),
    el('p', { class: 'muted' }, 'What is behind the panels of the match, one set for each civilization. The places and the words are those of the Match HUD.'),
    el('ul', { class: 'screen-list' }, races.filter(race => race.id !== 'common').map(race => {
      const art = panelsOf(arts, race.id);
      return el('li', {}, art?.cover ? el('img', { src: art.cover, ...lightPicture(art.cover, art.coverHash, '20rem'), alt: '', loading: 'lazy' }) : null,
        art ? el('div', {}, el('strong', {}, link(race.name, artUrl(race.id, panelsUnit))), el('br'), el('small', { class: 'muted' }, stateOf(art)))
          : el('div', {}, el('strong', {}, race.name), runButton('Draw three options', () => firstPanels(race), done, { class: 'quiet' })));
    })));
}

// On the page of a race: its own, once it has them.
export function panelsLink(arts, race) {
  const art = panelsOf(arts, race);
  return art ? el('p', {}, link(panelsName, artUrl(race, panelsUnit)), ' ', el('small', { class: 'muted' }, stateOf(art))) : null;
}

export function screensPanel(arts) {
  const screens = arts.filter(art => art.kind === 'screen' && art.race === 'ui');
  const error = el('p', { class: 'field-error', role: 'alert' });
  const name = el('input', { id: 'new-screen', required: '', maxlength: '80', autocomplete: 'off', placeholder: 'Main menu' });
  const form = el('form', { class: 'edit-form' }, el('div', { class: 'edit-field' }, el('label', { for: 'new-screen' }, 'Name'), name),
    button('New screen', () => {}, { type: 'submit', class: 'quiet' }), error);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    try {
      const made = await createArt({ race: 'ui', unit: artSlug(name.value), name: name.value, kind: 'screen' });
      location.assign(artUrl(made.race, made.unit));
    } catch (failure) {
      error.textContent = failure.message;
    }
  });
  return el('section', { class: 'panel', 'aria-label': 'Screens' }, el('h2', {}, 'Screens'),
    el('p', { class: 'muted' }, 'Each screen has its flow: options beside each other, one design you approve, then Unreal.'),
    screens.length ? el('ul', { class: 'screen-list' }, screens.map(art => el('li', {},
      art.cover ? el('img', { src: art.cover, ...lightPicture(art.cover, art.coverHash, '20rem'), alt: '', loading: 'lazy' }) : null,
      el('div', {}, el('strong', {}, link(art.name, artUrl(art.race, art.unit))), el('br'), el('small', { class: 'muted' }, stateOf(art)))))) : empty('No screens yet.'),
    form);
}
