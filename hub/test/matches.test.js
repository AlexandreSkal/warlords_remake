import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, utimes, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { chance, findings, sumUp, summary } from '../public/match-analysis.js';
import { loadMatch, loadMatches, matchPicture } from '../server/matches.js';

const sideSample = (side, extra = {}) => ({ side, stock: [100, 100, 100, 100], earned: [0, 0, 0, 0], wasted: [0, 0, 0, 0], limit: 1000,
  army: 10, armyLimit: 40, soldiers: 5, idle: 0, builders: 2, buildings: 4, citadel: 1, mines: 3, worth: 500, lost: 0, killed: 0, ...extra });
const samples = (length, one = () => ({}), two = () => ({})) => Array.from({ length }, (_, index) => ({ t: index * 15, frame: 10, worst: 20,
  sides: [sideSample(1, { lost: index, ...one(index * 15) }), sideSample(2, { lost: index, ...two(index * 15) })] }));
const side = (number, extra = {}) => ({ side: number, race: 'dwarves', computer: true, orders: 10, commands: {}, units: {}, buildings: {}, ...extra });
const match = (extra = {}) => ({ format: 'warlords-match', version: 1, id: '20261224-183000-7', state: 'won', kind: 'computer', started: '2026-12-24T18:30:00.000Z',
  map: 'L_Match', seed: 7, seconds: 1500, winner: 1, build: 'abc1234', batch: 'night', dropped: 0, sides: [side(1), side(2)], samples: samples(101),
  events: [{ t: 100, side: 1, kind: 'researched', text: 'x' }, { t: 100, side: 2, kind: 'researched', text: 'x' }], problems: [], ...extra });
const ids = record => findings(record).map(finding => finding.id);
const problem = (kind, extra = {}) => ({ kind, text: 'something', side: 1, times: 1, first: 10, last: 20, places: [], ...extra });

test('a sound match has no findings', () => assert.deepEqual(ids(match()), []));

test('what the game itself reports comes first, bugs before oddities', () => {
  const found = findings(match({ problems: [problem('refused', { times: 40 }), problem('error', { side: 0 }), problem('stuck', { times: 4, places: [[1, 2]] })] }));
  assert.deepEqual(found.map(({ id, level }) => [id, level]), [['error', 'bug'], ['stuck', 'bug'], ['refused', 'odd']]);
  assert.equal(found[1].t, 10);
});

test('a few refusals of a computer are how it plays', () => assert.deepEqual(ids(match({ problems: [problem('refused', { times: 3 })] })), []));

test('units that stop short count once they are many', () => {
  assert.deepEqual(ids(match({ problems: [problem('gave up', { times: 4 })] })), []);
  assert.deepEqual(ids(match({ problems: [problem('gave up', { times: 5 })] })), ['gave-up']);
});

test('a record that stopped without an end is a crash, one that is written now is not', () => {
  assert.deepEqual(ids(match({ state: 'running', stale: true })), ['crash']);
  assert.deepEqual(ids(match({ state: 'running' })), []);
  assert.deepEqual(ids(match({ state: 'time' })), ['no-end']);
});

test('a full store for minutes is an oddity, a short one is not', () => {
  const full = (from, to) => time => (time >= from && time < to ? { stock: [980, 1000, 10, 10] } : {});
  const [finding] = findings(match({ samples: samples(101, full(300, 750)) }));
  assert.deepEqual([finding.id, finding.side, finding.t], ['full-store', 1, 300]);
  assert.deepEqual(ids(match({ samples: samples(101, full(300, 500)) })), []);
});

test('an army that stands and attacks that are called back are oddities', () => {
  assert.deepEqual(ids(match({ samples: samples(101, time => (time > 600 && time < 1200 ? { soldiers: 20, idle: 20 } : {})) })), ['idle-army']);
  const events = [1, 2, 3, 4].flatMap(wave => [{ t: wave * 100, side: 2, kind: 'computer', text: 'attacks with 10 soldiers at 100 s' },
    { t: wave * 100 + 50, side: 2, kind: 'computer', text: 'calls its attack back' }]);
  assert.deepEqual(ids(match({ events: [...match().events, ...events] })), ['called-back']);
});

test('nobody dies for ten minutes: nothing happens', () => {
  assert.deepEqual(ids(match({ samples: samples(101, () => ({ lost: 3 }), () => ({ lost: 3 })) })), ['quiet']);
});

test('slow frames count only in a match by hand', () => {
  const slow = samples(101).map(sample => ({ ...sample, frame: 45 }));
  assert.deepEqual(ids(match({ samples: slow })), []);
  assert.deepEqual(ids(match({ samples: slow, kind: 'player' })), ['slow']);
});

test('a test with rules off is not judged as a match, but bugs count', () => {
  const full = () => ({ stock: [1000, 1000, 1000, 1000], soldiers: 20, idle: 20, lost: 0 });
  const test = { kind: 'test', sides: [side(1, { computer: false }), side(2, { computer: false })], samples: samples(101, full, full) };
  assert.deepEqual(ids(match(test)), []);
  assert.deepEqual(ids(match({ ...test, problems: [problem('stuck', { times: 4 })] })), ['stuck']);
  assert.deepEqual(ids(match({ ...test, samples: test.samples.map(sample => ({ ...sample, frame: 45 })) })), ['slow']);
});

test('marks of the player are listed, with their picture', () => {
  const [finding] = findings(match({ kind: 'player', events: [...match().events, { t: 61, side: 1, kind: 'mark', text: 'a-1.png', at: [3, 4] }] }));
  assert.deepEqual([finding.id, finding.level, finding.t, finding.picture], ['mark', 'look', 61, 'a-1.png']);
});

test('a few units of one type that do most of the killing are an oddity', () => {
  const army = (killed, made = 24) => [side(1, { units: { catapult: { made, killed }, 'dwarf-infantry': { made: 500, killed: 200 } } }), side(2)];
  const [finding] = findings(match({ sides: army(700), kind: 'battle' }));
  assert.deepEqual([finding.id, finding.level], ['one-unit', 'odd']);
  assert.match(finding.text, /catapult.*78%.*5%/);
  assert.deepEqual(ids(match({ sides: army(150) })), []);
  assert.deepEqual(ids(match({ sides: army(700, 600) })), [], 'many of them may well do most of it');
  assert.deepEqual(ids(match({ sides: [side(1, { units: { catapult: { made: 1, killed: 9 }, 'dwarf-infantry': { made: 50, killed: 1 } } }), side(2)] })), [], 'too few deaths to tell');
});

test('chance of a split at least this uneven', () => {
  assert.equal(chance(5, 10), 1);
  assert.ok(Math.abs(chance(9, 10) - 22 / 1024) < 1e-9);
  assert.equal(chance(0, 0), 1);
});

test('a batch adds up its matches', () => {
  const records = Array.from({ length: 10 }, (_, index) => match({ id: 'm' + index, seconds: 1000 + index * 100, winner: 2,
    sides: [side(1, { units: { runner: { made: 4, lost: 2, killed: 1, dealt: 50, taken: 20 } } }), side(2, { units: { runner: { made: 1, lost: 0, killed: 3, dealt: 5, taken: 2 } } })],
    problems: index < 3 ? [problem('stuck', { times: 5 })] : [] }));
  records.push(match({ id: 'late', state: 'time', winner: 0 }));
  const batch = sumUp(records.map(summary));
  assert.deepEqual([batch.matches, batch.ended, batch.wins, batch.median], [11, 10, { 2: 10 }, 1450]);
  assert.deepEqual(batch.units.runner, { made: 50, lost: 20, killed: 40, dealt: 550, taken: 220 });
  assert.deepEqual(batch.findings.map(({ id, matches }) => [id, matches]), [['stuck', 3], ['one-side', 10], ['no-end', 1]]);
});

test('records are read from the folder; what is broken is named and nothing leaves it', async t => {
  const folder = await mkdtemp(join(tmpdir(), 'warlords-matches-'));
  t.after(() => rm(folder, { recursive: true, force: true }));
  const { stale: _, ...old } = match({ id: '20261224-100000-1', state: 'running' });
  await writeFile(join(folder, old.id + '.json'), JSON.stringify(old));
  await utimes(join(folder, old.id + '.json'), new Date(0), new Date(0));
  await writeFile(join(folder, '20261224-183000-7.json'), JSON.stringify(match()));
  await writeFile(join(folder, '20261224-183001-8.json'), '{"format":');
  await writeFile(join(folder, '20261224-183000-7.json.part'), 'x');
  await mkdir(join(folder, 'logs'));
  const list = await loadMatches(folder);
  assert.deepEqual(list.matches.map(({ id, state }) => [id, state]), [['20261224-183000-7', 'won'], ['20261224-100000-1', 'crash']]);
  assert.deepEqual(list.broken, ['20261224-183001-8.json']);
  assert.deepEqual(list.batches.map(({ name, matches }) => [name, matches]), [['night', 2]]);
  assert.equal(list.matches[0].samples, undefined);
  const one = await loadMatch(folder, '20261224-183000-7');
  assert.equal(one.samples.length, 101);
  assert.deepEqual(one.findings, []);
  for (const id of ['../secret', 'nothing', '20261224-183001-8', '']) assert.equal(await loadMatch(folder, id), null);
  assert.equal(matchPicture('/match-pictures/20261224-183000-7-1.png'), '20261224-183000-7-1.png');
  for (const path of ['/match-pictures/../x.png', '/match-pictures/x.json', '/match-pictures/']) assert.equal(matchPicture(path), null);
  assert.deepEqual(await loadMatches(join(folder, 'missing')), { matches: [], batches: [], broken: [] });
});

test('the summary tells the level of a computer that has one', () => {
  const { sides } = summary(match({ sides: [side(1), side(2, { level: 'lord' })] }));
  assert.deepEqual(sides.map(({ level }) => level), [undefined, 'lord']);
});
