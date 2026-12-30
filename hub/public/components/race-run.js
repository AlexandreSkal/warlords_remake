// "Do the whole race" (T654): one press, then the Hub opens a chat for each unit and building,
// as many at once as the PC takes. Shown on the page of the race, with a line on the Flow page.
import { el, link } from '../dom.js';
import { api } from '../api.js';
import { artUrl } from '../art-data.js';
import { announce } from './comments.js';
import { isPaired, pressOnce, whileVisible } from './runs.js';

const words = { todo: 'Waits its turn', working: 'Working', 'needs-you': 'Needs you', done: 'Finished', left: 'Something is left', stuck: 'Stopped by itself' };
const order = ['needs-you', 'stuck', 'left', 'working', 'todo', 'done'];

function lines(items) {
  return order.flatMap(state => {
    const group = items.filter(item => item.state === state);
    if (!group.length) return [];
    return [el('details', { class: 'race-group', 'data-state': state, ...(['done', 'todo'].includes(state) ? {} : { open: '' }) },
      el('summary', {}, words[state] + ' (' + group.length + ')'),
      el('ul', { 'aria-label': words[state] }, group.map(item => el('li', {},
        // What nobody started has no page yet.
        item.part || (state === 'todo' && !item.exists) ? item.name : link(item.name, artUrl(item.race, item.unit)),
        item.left.length && state !== 'todo' ? el('small', { class: 'muted' }, ' · ' + item.left.join(', ')) : null))))];
  });
}

export function racePanel(id, name) {
  const body = el('div');
  const node = el('section', { class: 'panel', 'aria-label': 'Whole race' }, el('h2', {}, 'Whole race'), body);
  const path = '/api/race-run/' + id;
  const send = async input => (await isPaired() ? api(path, input) : null);
  let shown = '';
  function draw(job) {
    const now = JSON.stringify(job);
    if (now === shown) return;
    shown = now;
    const { state, items, waits, limit } = job;
    const open = items.filter(item => item.state !== 'done').length;
    const made = el('p', {}, el('strong', {}, items.length - open + ' of ' + items.length), ' finished.');
    const groups = el('div', { class: 'race-items' }, lines(items));
    if (state === 'running') {
      body.replaceChildren(made, el('p', {}, 'The Hub opens the next chat by itself, up to ' + limit + ' at once. You can close this page.'),
        waits ? el('p', { role: 'status' }, waits) : '', groups,
        pressOnce('Stop opening chats', () => send({ stop: true }), result => { announce('No more chats open. Those that work go on to their end.'); draw(result); }, { class: 'quiet' }));
      return;
    }
    const note = el('textarea', { id: 'race-note', rows: '3', maxlength: '4000', placeholder: 'What matters to you in this race' });
    body.replaceChildren(made, state === 'stopped' ? el('p', {}, 'You stopped it. Chats that were open go on to their end.') : state === 'done' ? el('p', {}, 'The last run ended.') : '', groups,
      el('details', { class: 'run-redo' }, el('summary', {}, state === 'none' ? 'Do the whole race' : 'Go on with the whole race'),
        el('p', {}, 'First the base of the race, then every unit, building, panel and the tech tree, up to Unreal: many chats at once, as many as the memory of the PC and the limits of Claude allow. Another agent reviews and approves for you, the base prompt of the race too. It stops when everything is finished. This takes days and uses many Tripo credits and most of your Claude limit.'),
        el('label', { for: 'race-note' }, 'What should Claude know? (optional)'), note,
        pressOnce('Do the whole race', () => send({ start: true, note: note.value }), result => { announce(name + ' started.'); draw(result); })));
  }
  const load = async () => {
    try {
      draw(await api(path));
    } catch (error) {
      if (!shown) body.replaceChildren(el('p', { class: 'field-error', role: 'alert' }, error.message));
    }
  };
  void load();
  const stop = whileVisible(() => (node.isConnected ? load() : stop()));
  return node;
}

// The races that are being made now, for the top of the Flow page.
export function racesRunning() {
  const node = el('div');
  api('/api/race-run').then(jobs => node.replaceChildren(...jobs.filter(job => job.state === 'running').map(({ race, waits }) =>
    el('p', { class: 'panel' }, link('Whole race: ' + race.replaceAll('-', ' '), '/races/' + race), waits ? ' · ' + waits : ' · running'))), () => {});
  return node;
}
