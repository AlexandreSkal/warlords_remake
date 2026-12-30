// "Do the whole race" (T654). One press of the owner; then the Hub opens a chat for each unit
// and building, as many at once as there is room for, until nothing is left. Three parts are of
// the whole race: `base` comes first, `tech` goes beside the units, `final` looks at it in the game.
// What is running stays in race-runs.json, so a restart of the Hub goes on.
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { writeJson } from './files.js';

const fileName = 'race-runs.json';
const fail = (status, message) => Object.assign(new Error(message), { status });
export const parts = { base: 'Base of the race: look, faces, base prompt', tech: 'Tech tree and rules', final: 'Last look: a match with all of it' };
const over = state => ['done', 'left', 'stuck'].includes(state);
const busy = state => ['starting', 'working', 'unknown'].includes(state);
// A chat that ended its turn may only wait for a render.
const pause = 10 * 60_000;
const maxTries = 6;

// plan(race) -> items with { key, name, left, auto, after }, runs() -> chats with their state, board: { read(race) ->
// { auto, ready, parts }, begin(race), end(race) }, room() -> null or why there is none. startUnit(item, job),
// startPart(race, part, job) and goOn(run) open or wake a chat.
export function createRaceRuns({ directory, plan, runs, board, room, startUnit, startPart, goOn, limit = 8, now = Date.now }) {
  const load = async () => {
    try {
      return JSON.parse(await readFile(join(directory, fileName), 'utf8'));
    } catch (error) {
      if (error.code === 'ENOENT') return {};
      throw error;
    }
  };
  let queue = Promise.resolve();
  const serialized = task => {
    const run = queue.then(task);
    queue = run.catch(() => {});
    return run;
  };

  // Everything of the race in the order to start it, with what the job knows about each.
  async function entriesOf(race, job) {
    const [items, now_] = await Promise.all([plan(race), board.read(race)]);
    const part = id => ({ key: id, part: id, name: parts[id], left: now_.parts[id]?.left ? [now_.parts[id].left] : [], made: Boolean(now_.parts[id]) || (id === 'base' && now_.ready) });
    const all = [part('base'), part('tech'), ...items.map(item => ({ ...item, made: !item.left.length })), part('final')];
    return all.map(entry => ({ ...entry, item: job?.items[entry.key] ?? { state: entry.made ? 'done' : 'todo' } }));
  }

  // What the chat of an entry left behind. Its permission is gone when it ended by itself.
  function settle(entry, run) {
    const { item } = entry;
    if (over(item.state)) return;
    if (run && busy(run.state)) Object.assign(item, { state: 'working', idle: null });
    else if (run?.state === 'needs-you') Object.assign(item, { state: 'needs-you', idle: null });
    else if (entry.made) item.state = entry.part && entry.left.length ? 'left' : 'done';
    else if (run && !entry.part && !entry.auto) item.state = 'left';
    else if (run) {
      item.idle ??= now();
      item.state = now() - item.idle >= pause ? (item.tries >= maxTries ? 'stuck' : 'again') : 'idle';
    } else item.state = 'todo';
  }

  async function step(race, job) {
    const chats = await runs();
    const entries = await entriesOf(race, job);
    const chatOf = ({ item }) => chats.find(run => run.id === item.run);
    for (const entry of entries) {
      job.items[entry.key] = entry.item;
      settle(entry, chatOf(entry));
    }
    const state = key => job.items[key]?.state;
    if (state('final') === 'done' || state('final') === 'left') {
      Object.assign(job, { state: 'done', waits: null });
      await board.end(race);
      return;
    }
    const free = entry => {
      if (entry.part === 'base') return true;
      if (!over(state('base'))) return false;
      if (entry.part === 'final') return entries.every(other => other === entry || over(other.item.state));
      return !entry.after || !job.items[entry.after] || over(state(entry.after));
    };
    const next = entries.filter(entry => entry.item.state === 'again' || (entry.item.state === 'todo' && free(entry)));
    job.waits = null;
    if (!next.length || entries.filter(({ item }) => item.state === 'working').length >= limit) return;
    job.waits = await room();
    if (job.waits) return;
    // One at a time: the memory of the last one shows before the next.
    for (const entry of next) {
      const { item } = entry;
      const run = chatOf(entry);
      try {
        if (item.state === 'again' && run?.state === 'done') await goOn(run);
        else item.run = (entry.part ? await startPart(race, entry.part, job) : await startUnit(entry, job)).id;
      } catch (error) {
        if (!error.status) console.error('Race ' + race + ':', error);
        job.waits = error.message;
        // Taken by another chat: the next one may go. Without Orca none can.
        if (error.status === 409) continue;
        return;
      }
      Object.assign(item, { tries: item.state === 'again' ? (item.tries ?? 0) + 1 : item.tries ?? 0, state: 'working', idle: null });
      job.waits = null;
      return;
    }
  }

  const tick = () => serialized(async () => {
    const jobs = await load();
    const open = Object.entries(jobs).filter(([, job]) => job.state === 'running');
    for (const [race, job] of open) {
      try {
        await step(race, job);
      } catch (error) {
        console.error('Race ' + race + ':', error);
        job.waits = 'The Hub could not read the race: ' + error.message;
      }
      await writeJson(directory, fileName, jobs);
    }
  });

  async function show(race) {
    const [job, chats] = [(await load())[race], await runs()];
    const entries = await entriesOf(race, job);
    return { state: job?.state ?? 'none', waits: job?.state === 'running' ? job.waits ?? null : null, note: job?.note ?? '', limit,
      items: entries.map(({ key, name, part, race: owner, unit, exists, left, item }) => {
        const run = chats.find(chat => chat.id === item.run);
        return { key, name, part, race: owner, unit, exists: Boolean(exists), left, state: ['idle', 'again'].includes(item.state) ? 'working' : item.state, run: run?.id ?? null };
      }) };
  }

  const start = (race, note = '') => serialized(async () => {
    const jobs = await load();
    if (jobs[race]?.state === 'running') throw fail(409, 'This race is going on already.');
    await board.begin(race);
    // What is made stays made; what was left or stuck is tried again. Chats that are open go on.
    const kept = Object.entries(jobs[race]?.items ?? {}).filter(([, item]) => !over(item.state)).map(([key, item]) => [key, { ...item, tries: 0 }]);
    jobs[race] = { race, state: 'running', started: new Date(now()).toISOString(), note, waits: null, items: Object.fromEntries(kept) };
    await writeJson(directory, fileName, jobs);
  });

  const stop = race => serialized(async () => {
    const jobs = await load();
    if (jobs[race]?.state !== 'running') throw fail(409, 'This race is not running.');
    Object.assign(jobs[race], { state: 'stopped', waits: null });
    await writeJson(directory, fileName, jobs);
  });

  const all = async () => Object.entries(await load()).map(([race, { state, waits }]) => ({ race, state, waits }));
  return { tick, show, start, stop, all };
}
