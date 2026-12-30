// "Do the whole race" (T654): the Hub opens the chats of a race one after another, as many at
// once as the PC takes, until nothing is left.
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { cp, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { hubServer } from '../e2e/hub-server.js';
import { raceItems } from '../server/race-items.js';
import { buildPartPrompt } from '../server/race-prompts.js';
import { createRaceRuns } from '../server/race-run.js';

const hub = fileURLToPath(new URL('../', import.meta.url));
const minute = 60_000;

// A race of paper: `plan` is what the art says, `chats` what Orca says.
async function paper(t, { units = ['quasit', 'hydra', 'imp'], limit = 2, baseReady = false } = {}) {
  const directory = await mkdtemp(join(tmpdir(), 'hub-race-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const world = { clock: 0, full: null, chats: [], said: [], board: { auto: false, ready: baseReady, parts: {} },
    plan: units.map(unit => ({ key: 'daemons/' + unit, race: 'daemons', unit, name: unit, left: ['3D'], auto: false, after: null })) };
  const open = (name, unit = null) => {
    const chat = { id: 'run-' + (world.chats.length + 1), session: 's' + (world.chats.length + 1), state: 'working', name, unit };
    world.chats.push(chat);
    return chat;
  };
  const make = () => createRaceRuns({ directory, limit, now: () => world.clock, room: async () => world.full,
    plan: async () => structuredClone(world.plan), runs: async () => structuredClone(world.chats),
    board: { read: async () => structuredClone(world.board), begin: async () => { world.board.auto = true; world.board.parts = {}; }, end: async () => { world.board.auto = false; } },
    startUnit: async entry => {
      if (world.refuse === entry.unit) throw Object.assign(new Error('Claude is already working on ' + entry.unit + '.'), { status: 409 });
      world.plan.find(({ key }) => key === entry.key).auto = true;
      return open(entry.name, entry.unit);
    },
    startPart: async (race, part) => open(part),
    goOn: async run => { world.said.push(run.name); world.chats.find(({ id }) => id === run.id).state = 'working'; } });
  const race = make();
  const tick = async (times = 1) => { for (let index = 0; index < times; index += 1) { world.clock += minute; await race.tick(); } };
  const names = () => world.chats.map(({ name }) => name);
  const end = name => {
    const chat = world.chats.findLast(entry => entry.name === name);
    chat.state = 'done';
    const entry = world.plan.find(({ unit }) => unit === chat.unit);
    if (entry) Object.assign(entry, { left: [], auto: false });
    else { world.board.parts[name] = { left: '' }; if (name === 'base') world.board.ready = true; }
  };
  return { world, race, make, tick, names, end, state: async () => race.show('daemons') };
}

test('first the base, then as many as fit, and the last look when all is done', async t => {
  const { race, tick, names, end, state, world } = await paper(t);
  await race.start('daemons');
  await tick(3);
  assert.deepEqual(names(), ['base'], 'everything is drawn from the base');
  end('base');
  await tick(5);
  assert.deepEqual(names(), ['base', 'tech', 'quasit'], 'two at once');
  end('quasit');
  await tick(3);
  assert.deepEqual(names().slice(3), ['hydra']);
  end('tech');
  end('hydra');
  await tick(3);
  end('imp');
  await tick(3);
  assert.deepEqual(names().slice(4), ['imp', 'final']);
  assert.equal((await state()).state, 'running');
  end('final');
  await tick();
  const { state: last, items } = await state();
  assert.equal(last, 'done');
  assert.ok(items.every(item => item.state === 'done'));
  assert.equal(world.board.auto, false, 'the reviewer approves nothing more');
  await tick(5);
  assert.equal(names().length, 6);
});

test('it starts one chat at a time, only with room, and says what it waits for', async t => {
  const { race, tick, names, state, world } = await paper(t, { limit: 8, baseReady: true });
  world.full = 'The PC has not enough free memory.';
  await race.start('daemons');
  await tick(2);
  assert.deepEqual(names(), []);
  assert.equal((await state()).waits, 'The PC has not enough free memory.');
  world.full = null;
  await tick();
  assert.equal(names().length, 1);
  await tick(2);
  assert.equal(names().length, 3);
  assert.equal((await state()).waits, null);
});

test('a unit waits for the one it is made from, and one that is taken does not stop the others', async t => {
  const { race, tick, names, end, world } = await paper(t, { limit: 8, baseReady: true });
  world.plan[0].after = 'daemons/hydra';
  world.refuse = 'imp';
  await race.start('daemons');
  await tick(5);
  assert.deepEqual(names(), ['tech', 'hydra']);
  world.refuse = null;
  end('hydra');
  await tick(3);
  assert.deepEqual(names().slice(2), ['quasit', 'imp']);
});

test('a chat that stopped half way is told to go on; one that gave up is left for the owner', async t => {
  const { race, tick, names, world, state } = await paper(t, { units: ['quasit', 'hydra'], limit: 8, baseReady: true });
  await race.start('daemons');
  await tick(3);
  const chat = name => world.chats.findLast(entry => entry.name === name);
  chat('quasit').state = 'done'; // the permission is still there: it was cut off
  await tick(5);
  assert.deepEqual(world.said, [], 'it may only be waiting for a render');
  await tick(8);
  assert.deepEqual(world.said, ['quasit']);

  chat('hydra').state = 'closed';
  await tick(13);
  assert.equal(names().filter(name => name === 'hydra').length, 2, 'a closed chat is opened anew');

  chat('hydra').state = 'done';
  world.plan[1].auto = false; // it ended its permission with something left
  await tick();
  assert.deepEqual((await state()).items.filter(item => item.name === 'hydra').map(item => [item.state, item.left]), [['left', ['3D']]]);
  assert.equal((await state()).items.find(item => item.name === 'quasit').state, 'working');
});

test('after six tries it is stuck, and a new press tries again', async t => {
  const { race, tick, world, state, end } = await paper(t, { units: ['quasit'], limit: 8, baseReady: true });
  await race.start('daemons');
  await tick(2);
  end('tech');
  const cut = async () => { world.chats.find(({ name }) => name === 'quasit').state = 'done'; await tick(12); };
  for (let index = 0; index < 7; index += 1) await cut();
  assert.equal(world.said.length, 6);
  const quasit = async () => (await state()).items.find(item => item.name === 'quasit').state;
  assert.equal(await quasit(), 'stuck');
  end('final');
  await tick();
  assert.equal((await state()).state, 'done');
  await race.start('daemons');
  assert.notEqual(await quasit(), 'stuck');
});

test('stop opens nothing more, and a restart of the Hub goes on where it was', async t => {
  const { race, make, tick, names, world, state } = await paper(t, { limit: 8, baseReady: true });
  await race.start('daemons');
  await tick();
  const other = make();
  world.clock += minute;
  await other.tick();
  assert.equal(names().length, 2);
  await assert.rejects(race.start('daemons'), /going on already/);
  await race.stop('daemons');
  await tick(3);
  assert.equal(names().length, 2);
  assert.equal((await state()).state, 'stopped');
});

test('the items of a race: what is shared is not made twice, a base comes first', async t => {
  const content = await mkdtemp(join(tmpdir(), 'hub-items-'));
  t.after(() => rm(content, { recursive: true, force: true }));
  await mkdir(join(content, 'art/dwarves/aafb'), { recursive: true });
  await mkdir(join(content, 'balance/units'), { recursive: true });
  const unit = (id, race, reference, races) => writeFile(join(content, 'balance/units', id + '.json'), JSON.stringify({ id, name: id, race, reference, ...(races ? { races } : {}) }));
  await unit('firebat', 'dark-dwarves', 'AAFB', ['dark-dwarves', 'daemons']);
  await unit('daemon-queen', 'daemons', 'AVIX');
  await unit('titan-daemon', 'daemons', 'ATVX');
  await unit('daemon-hero', 'daemons', null);
  await writeFile(join(content, 'art/dwarves/aafb/art.json'), JSON.stringify({ format: 'warlords-art', version: 1, race: 'dwarves', unit: 'aafb', name: 'Firebat', unitId: 'aafb', slots: {} }));
  await writeFile(join(content, 'art/shared-parts.json'), JSON.stringify({ groups: [{ id: 'women', base: { art: 'daemons/daemon-queen', slot: 'model/body' },
    uses: [{ unit: 'daemon-queen', how: 'base' }, { unit: 'titan-daemon', how: 'base' }] }] }));
  const catalog = { id: 'daemons', name: 'Daemons', units: [{ id: 'aafb', name: 'Firebat' }, { id: 'atvx', name: 'Titan (Daemon)' }, { id: 'avix', name: 'Daemon Queen' }],
    buildings: [{ id: 'bapi', name: 'Pit' }, { id: 'bkv0', name: 'Doomspire - Level 1', levels: [1, 2] }, { id: 'bwe0', name: 'Walls (2x2 evil)' }, { id: 'bwe1', name: 'Walls (2x1 evil)' }] };
  const items = await raceItems(content, catalog);
  assert.deepEqual(items.map(({ key, name, exists, after }) => [key, name, exists, after]), [
    ['daemons/doomspire', 'Doomspire', false, null],
    ['daemons/daemon-queen', 'Daemon Queen', false, null],
    ['dwarves/aafb', 'Firebat', true, null],
    ['daemons/titan-daemon', 'Titan (Daemon)', false, 'daemons/daemon-queen'],
    ['daemons/daemon-hero', 'daemon-hero', false, null],
    ['daemons/pit', 'Pit', false, 'daemons/doomspire'],
    ['daemons/walls', 'Walls', false, 'daemons/doomspire'],
    ['daemons/hud-panels', 'Daemons: panel backgrounds', false, 'daemons/doomspire'],
  ]);
});

test('the reviewer approves the base prompt only in a run of the whole race', async t => {
  const content = await mkdtemp(join(tmpdir(), 'hub-prompt-'));
  t.after(() => rm(content, { recursive: true, force: true }));
  await mkdir(join(content, 'art/daemons'), { recursive: true });
  const file = join(content, 'art/daemons/reference.json');
  const board = { format: 'warlords-race-reference', version: 1, race: 'daemons', background: '', prompt: 'PEOPLE: a Daemon', images: [], links: [], proofs: [] };
  await writeFile(file, JSON.stringify(board));
  const cli = (...args) => promisify(execFile)(process.execPath, [join(hub, 'server/art-cli.js'), ...args], { env: { ...process.env, HUB_CONTENT_DIR: content } })
    .then(({ stdout }) => stdout, error => { throw new Error(error.stderr); });
  const approve = () => cli('approve-prompt', 'daemons', '--by', 'reviewer', '--reason', 'Four proofs are one people');
  await assert.rejects(approve(), /did not press/);
  await assert.rejects(cli('race', 'daemons', 'done', 'base'), /did not press/);
  await writeFile(file, JSON.stringify({ ...board, auto: { started: '2026-12-30T00:00:00.000Z' } }));
  await assert.rejects(cli('approve-prompt', 'daemons', '--reason', 'x'), /--by reviewer/);
  await approve();
  assert.match(await cli('prompt', 'daemons'), /PEOPLE/);
  await cli('race', 'daemons', 'done', 'base', '--left', 'A picture is missing');
  const now = JSON.parse(await readFile(file, 'utf8'));
  assert.deepEqual([now.approved.by, now.approved.reason, now.parts.base.left], ['reviewer', 'Four proofs are one people', 'A picture is missing']);
});

test('each part of the race has its orders and says how it ends', () => {
  for (const [part, wanted] of [['base', /approve-prompt daemons --by reviewer/], ['tech', /content\/balance\/buildings\/daemons\.json/], ['final', /\?Race=daemons/]]) {
    const orders = buildPartPrompt({ id: 'daemons', name: 'Daemons' }, part, { note: 'Darker', items: [] });
    for (const expected of [wanted, /Darker/, /art-reviewer/, new RegExp('race daemons done ' + part), /with-ram\.py/, /agents\/new-task\.sh claude/]) assert.match(orders, expected, part);
  }
});

test('from the Hub: only a paired device, then the chats open by themselves (T654)', async t => {
  const reference = await mkdtemp(join(tmpdir(), 'hub-ref-'));
  t.after(() => rm(reference, { recursive: true, force: true }));
  await cp(join(hub, 'e2e/fixtures/catalog'), reference, { recursive: true });
  const { call, pair, calls, content } = await hubServer(t, { HUB_REFERENCE_DIR: reference, HUB_RACE_TICK_MS: '150', HUB_RACE_ROOM: 'free' });
  assert.equal((await call('/api/race-run/minotaurs', { start: true })).status, 401);
  const before = (await call('/api/race-run/minotaurs')).data;
  assert.equal(before.state, 'none');
  assert.ok(before.items.length > 3);
  await pair();
  assert.equal((await call('/api/race-run/nobody', { start: true })).status, 404);
  assert.equal((await call('/api/race-run/minotaurs', { start: true, note: 'Greek' })).status, 200);
  const launches = async count => {
    for (let index = 0; index < 60 && (await calls('launch')).length < count; index += 1) await new Promise(resolve => setTimeout(resolve, 100));
    return calls('launch');
  };
  const [first] = await launches(1);
  assert.match(first.join(' '), /the base of the race/i);
  const file = join(content, 'art/minotaurs/reference.json');
  const board = JSON.parse(await readFile(file, 'utf8'));
  assert.ok(board.auto.started);
  await writeFile(file, JSON.stringify({ ...board, parts: { base: { date: 'x', left: '' } } }));
  const { agents } = JSON.parse(await readFile(join(content, '../state.json'), 'utf8'));
  await writeFile(join(content, '../state.json'), JSON.stringify({ agents: agents.map(agent => ({ ...agent, state: 'done' })) }));
  const all = await launches(3);
  assert.ok(all.some(args => /do everything, up to the Unreal game/.test(args.join(' ')) && /one of many chats/.test(args.join(' ')) && /Greek/.test(args.join(' '))));
  assert.equal((await call('/api/race-run/minotaurs', { stop: true })).data.state, 'stopped');
});
