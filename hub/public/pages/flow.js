// The owner's desk on the phone: what is running, what waits for a decision and
// a way to start any unit of any race (T176).
import { el, empty, link, main } from '../dom.js';
import { api } from '../api.js';
import { heading } from '../components/page.js';
import { artUrl, firstRun, lightPicture } from '../art-data.js';
import { artName, entriesOf, isUnitArt, kinds, racesOf } from '../art-compare.js';
import { levelPictures } from '../components/building-levels.js';
import { racesRunning } from '../components/race-run.js';
import { stageTrack } from '../components/flow-panel.js';
import { isOpen, loadRuns, pictureButton, runButton, runDetails, stateBadge, voiceButton, whileVisible } from '../components/runs.js';

const decisions = { pick: 'Choose a concept', approve: 'Approve the concept', finish: 'Approve it in the game', each: 'Approve the portraits', asked: 'New versions requested', end: 'Finished' };

// The next thing to do on the building: of level 1, then of the first level that can go on (T372).
const nextFlow = unit => (unit.action.type !== 'end' ? unit : unit.levels?.find(({ action }) => action.type !== 'end' && !action.wait) ?? unit);
// The owner has something to decide about the effect (T531).
const vfxWaits = unit => ['approve', 'finish'].includes(unit.vfx?.action.type);
const levelState = ({ action, level }) => (action.type === 'end' ? 'finished' : action.wait ? 'waits for level ' + (level - 1) : (decisions[action.type] ?? action.label).toLowerCase());

function unitCard(unit, run, vfxRun, upgradeRun, paired, done) {
  const title = unit.name + (unit.styleName ? ' · ' + unit.styleName : '');
  const open = run && isOpen(run);
  const line = entry => el('div', { class: 'flow-wide' }, entry.message ? el('p', { class: 'muted' }, entry.message) : null, runDetails(entry, paired));
  return el('article', { class: 'flow-card', 'aria-label': title },
    unit.cover ? el('img', { class: 'flow-cover', src: unit.cover, ...lightPicture(unit.cover, unit.coverHash, '6rem'), alt: '', loading: 'lazy' })
      : el('span', { class: 'flow-cover', 'aria-hidden': 'true' }),
    el('div', {}, el('h3', {}, link(title, artUrl(unit.race, unit.unit))),
      el('small', { class: 'muted' }, unit.race.replaceAll('-', ' ') + (['building', 'screen'].includes(unit.kind) ? ' · ' + unit.kind : '')), ' ',
      open ? stateBadge(run) : el('p', {}, el('strong', {}, (nextFlow(unit).level > 1 ? 'Level ' + nextFlow(unit).level + ': ' : '') + (decisions[nextFlow(unit).action.type] ?? nextFlow(unit).action.label)))),
    stageTrack(unit.stages, unit),
    unit.levels ? el('ul', { class: 'flow-wide flow-card-levels', 'aria-label': 'Levels' }, unit.levels.slice(1).map(entry =>
      el('li', {}, link('Level ' + entry.level, artUrl(unit.race, unit.unit, entry.level)), ' ', el('span', { class: 'muted' }, levelState(entry))))) : null,
    unit.voice?.state === 'todo' ? el('div', { class: 'flow-wide' }, voiceButton(unit, done))
      : unit.voice?.state === 'review' ? el('p', { class: 'flow-wide' }, link('Listen to the voice', artUrl(unit.race, unit.unit) + '#voice')) : null,
    unit.picture?.state === 'todo' && !unit.picture.wait ? el('div', { class: 'flow-wide' }, pictureButton('Make the picture', unit, null, done))
      : unit.picture?.state === 'review' ? el('p', { class: 'flow-wide' }, link('Approve the picture', artUrl(unit.race, unit.unit) + '#picture')) : null,
    unit.upgrades && upgradeRun && isOpen(upgradeRun) ? [el('p', { class: 'flow-wide' }, el('strong', {}, 'Upgrades '), stateBadge(upgradeRun)), line(upgradeRun)]
      : unit.upgrades?.state === 'todo' ? el('div', { class: 'flow-wide' }, runButton('Draw the upgrades (' + (unit.upgrades.total - unit.upgrades.made) + ' missing)', { race: unit.race, unit: unit.unit, upgrades: true }, done, { class: 'quiet' })) : null,
    open ? line(run) : null,
    vfxRun && isOpen(vfxRun) ? [el('p', { class: 'flow-wide' }, el('strong', {}, 'VFX '), stateBadge(vfxRun)), line(vfxRun)]
      : vfxWaits(unit) ? el('p', { class: 'flow-wide' }, link(unit.vfx.action.type === 'approve' ? 'Approve the concept of the effect' : 'Approve the effect', artUrl(unit.race, unit.unit) + '#vfx')) : null);
}

function startForm(catalog, all, done) {
  const units = all.filter(isUnitArt);
  const pick = { race: racesOf(catalog, units)[0]?.id, kind: 'units', id: null };
  const box = el('div');
  const picture = el('img', { class: 'flow-original', alt: 'WBC2 original' });
  const levels = el('div');
  let free = [];
  const chosen = () => free.find(entry => entry.id === pick.id);
  const select = (id, label, options, value, change) => {
    const control = el('select', { id }, options.map(([key, text]) => el('option', { value: key }, text)));
    control.value = value;
    control.addEventListener('change', () => change(control.value));
    return el('div', { class: 'edit-field' }, el('label', { for: id }, label), control);
  };
  const show = () => {
    const entry = chosen();
    const path = entry?.portrait ?? entry?.icon;
    const grown = levelPictures(entry);
    levels.replaceChildren(grown ?? '');
    picture.hidden = !path || Boolean(grown);
    if (path) picture.src = '/reference-assets/' + path;
  };
  function draw() {
    // Art that exists already is under the other headings.
    free = entriesOf(catalog, units, pick.race, pick.kind).filter(entry => !entry.art);
    pick.id = free[0]?.id ?? null;
    box.replaceChildren(
      select('start-race', 'Race', racesOf(catalog, units).map(entry => [entry.id, entry.name]), pick.race, value => { pick.race = value; draw(); }),
      select('start-kind', 'Type', kinds, pick.kind, value => { pick.kind = value; draw(); }),
      ...(free.length ? [select('start-unit', 'Name', free.map(entry => [entry.id, artName(entry)]), pick.id, value => { pick.id = value; show(); }), picture, levels,
        runButton('Create three concepts', () => firstRun(pick.race, pick.kind, chosen()), done),
        runButton('Do everything, up to Unreal', async () => ({ ...await firstRun(pick.race, pick.kind, chosen()), stage: undefined, auto: true }), done, { class: 'quiet' }),
        el('small', { class: 'muted' }, 'Everything: concept, 3D, animation, voice, picture, effects and Unreal in one chat. Another agent reviews and approves for you. It takes hours and uses Tripo credits.')] : [empty('All of them have art already.')]));
    show();
  }
  draw();
  return el('section', { class: 'panel', id: 'start', 'aria-label': 'Start a unit or building' }, el('h2', {}, 'Start a unit or building'), box);
}

export default async function render() {
  heading('Flow');
  main.append(el('p', { class: 'muted' }, 'From the concept to the Unreal game. Each button starts Claude on the PC; it stops when there is something for you to decide. "Do everything" goes on by itself: another agent reviews each result.'));
  const board = el('div');
  const starter = el('div');
  main.append(el('p', {}, link('Start a unit or building', '#start')), racesRunning(), board, starter);
  let shown = '';
  async function draw(first = false) {
    const [units, { paired, runs }] = await Promise.all([api('/api/flow'), loadRuns()]);
    const now = JSON.stringify([units, runs, paired]);
    // An open message or answer is not closed by the clock.
    if (now === shown || (first !== true && board.querySelector('.run-details[open]'))) return;
    shown = now;
    const last = (unit, track = 'art') => runs.find(run => run.race === unit.race && run.unit === unit.unit && (run.track ?? 'art') === track);
    const place = unit => {
      const open = [last(unit), last(unit, 'vfx'), last(unit, 'upgrades')].filter(run => run && isOpen(run));
      if (open.length) return open.some(run => run.state === 'needs-you') ? 'Needs you' : 'Claude is working';
      if (vfxWaits(unit)) return 'Needs you';
      return { pick: 'Needs you', each: 'Needs you', approve: 'Needs you', finish: 'Needs you', end: 'Finished' }[nextFlow(unit).action.type] ?? 'Next step';
    };
    board.replaceChildren(...['Claude is working', 'Needs you', 'Next step', 'Finished'].flatMap(name => {
      const group = units.filter(unit => place(unit) === name);
      return group.length ? [el('section', { 'aria-label': name }, el('h2', {}, name + ' (' + group.length + ')'),
        el('div', { class: 'flow-cards' }, group.map(unit => unitCard(unit, last(unit), last(unit, 'vfx'), last(unit, 'upgrades'), paired, () => draw(true)))))] : [];
    }));
    return units;
  }
  const units = await draw(true);
  const catalog = await api('/api/catalog').catch(() => null);
  const refresh = async () => {
    starter.replaceChildren(startForm(catalog, await draw(true) ?? await api('/api/flow'), refresh));
    window.scrollTo({ top: 0 });
  };
  starter.replaceChildren(startForm(catalog, units, refresh));
  whileVisible(() => draw().catch(() => {}));
}
