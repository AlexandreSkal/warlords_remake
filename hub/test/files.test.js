import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { cp, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { addFeedback, loadContent, loadReference, readFeedback, writeJson } from '../server/files.js';

async function temporary(t) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-hub-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  return directory;
}

test('loads seed races, world, and unit files with comment paths', async () => {
  const root = fileURLToPath(new URL('../../content/', import.meta.url));
  const { races, worlds, units } = await loadContent(root);
  const humans = races.find(race => race.id === 'humans');
  assert.ok(humans.draft);
  assert.ok(!races.some(race => race.id === 'demons'), 'the race is Daemons');
  assert.ok(worlds.some(world => world.regions.some(region => region.homeRace === 'humans')));
  assert.deepEqual(units.filter(unit => unit.race === 'humans').map(unit => unit.id),
    ['black-mage', 'griffon', 'knight', 'peasant', 'red-mage', 'white-mage']);
  const peasant = units.find(unit => unit.id === 'peasant');
  assert.equal(peasant.role, 'Builder');
  assert.equal(peasant.path, 'races/humans/units/peasant/unit.json');
  assert.equal(peasant.model, null);
  assert.deepEqual(peasant.stats, {});
});

test('writes one comment per file and reads pending and done statuses', async t => {
  const directory = await temporary(t);
  const target = { path: 'races/humans/units/peasant/unit.json', field: 'role' };
  const [comment, another] = await Promise.all([
    addFeedback(directory, { target, text: 'Try a different role.', suggestion: 'Engineer' }),
    addFeedback(directory, { target: { ...target, field: null }, text: 'Review the unit.', suggestion: '' }),
  ]);
  assert.notEqual(comment.id, another.id);
  assert.equal(comment.status, 'pending');
  assert.equal(comment.createdAt, comment.updatedAt);
  assert.equal(comment.suggestion, 'Engineer');
  assert.deepEqual(comment.target, target);
  assert.deepEqual(JSON.parse(await readFile(join(directory, comment.id + '.json'), 'utf8')), comment);
  await writeJson(directory, comment.id + '.json', { ...comment, status: 'done' });
  await writeJson(directory, 'update-request.json', { timestamp: comment.createdAt, pendingIds: [another.id] });
  const comments = await readFeedback(directory);
  assert.equal(comments.length, 2);
  assert.deepEqual(comments.filter(item => item.status === 'pending'), [another]);
  assert.equal(comments.find(item => item.id === comment.id).status, 'done');
});

test('loads grouped manual units and generic reference records, with missing-file state', async t => {
  const directory = await temporary(t);
  const manual = [{ race: 'Example', units: [{ name: 'Example unit', armor: { fire: 2 } }] }];
  const merged = [{ name: 'Example unit', combat: 8, raw: [1, 2] }];
  const buildings = [{ Name: 'Example building', Capacity: 2 }, { id: 7, available: false }];
  await Promise.all([['units.json', manual], ['units-merged.json', merged], ['buildings.json', buildings]]
    .map(([file, rows]) => writeFile(join(directory, file), JSON.stringify(rows))));
  assert.deepEqual(await loadReference(directory, 'manual'),
    { missing: false, total: 1, rows: [{ name: 'Example unit', armor: { fire: 2 }, race: 'Example', manual_index: 0 }] });
  assert.deepEqual(await loadReference(directory, 'units'), { missing: false, rows: merged });
  assert.deepEqual(await loadReference(directory, 'buildings'), { missing: false, rows: buildings });
  assert.deepEqual(await loadReference(directory, 'spells'), { missing: true, rows: [] });
  assert.equal(await loadReference(directory, '../other'), null);
});

test('lists unmatched manual rows with stable indices and rejects stale matches', async t => {
  const directory = await temporary(t);
  const knight = { name: 'Knight', Hits: '150', race: 'Humans', manual_index: 0 };
  const veteran = { name: 'Veteran', Hits: '170', race: 'Humans', manual_index: 1 };
  const catapult = { name: 'Catapult', race: 'Dwarves', manual_index: 2 };
  await writeJson(directory, 'units.json', [
    { race: 'Humans', units: [{ name: 'Knight', Hits: '150' }, { name: 'Veteran', Hits: '170' }] },
    { race: 'Dwarves', units: [{ name: 'Catapult' }] },
  ]);
  assert.deepEqual((await loadReference(directory, 'manual')).rows, [knight, veteran, catapult]);

  await writeJson(directory, 'units-merged.json', [
    { code: 'AHDX', manual_by_race: { Humans: knight } },
    { code: 'AHJX', manual_by_race: { Humans: { ...knight, manual_index: 1 } } },
    { code: 'ASCA', manual_by_race: { Humans: catapult } },
  ]);
  assert.deepEqual(await loadReference(directory, 'manual'),
    { missing: false, total: 3, rows: [veteran, catapult] });

  await writeJson(directory, 'units-merged.json', [
    { code: 'AHDX', manual_by_race: { Humans: knight } },
    { code: 'AHJX', manual_by_race: { Humans: veteran } },
    { code: 'ASCA', manual_by_race: { Dwarves: catapult } },
  ]);
  assert.deepEqual(await loadReference(directory, 'manual'), { missing: false, total: 3, rows: [] });
});

test('accepts feedback on the original manual index after an earlier row matches', { timeout: 10_000 }, async t => {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-hub-'));
  let server;
  t.after(async () => {
    if (server?.pid && server.exitCode === null && server.signalCode === null) {
      const closed = once(server, 'close');
      server.kill();
      await closed;
    }
    await rm(directory, { recursive: true, force: true });
  });
  const hub = join(directory, 'hub');
  const reference = join(directory, 'reference');
  await cp(fileURLToPath(new URL('../server/', import.meta.url)), join(hub, 'server'), { recursive: true });
  await cp(fileURLToPath(new URL('../public/', import.meta.url)), join(hub, 'public'), { recursive: true });
  await writeJson(hub, 'package.json', { type: 'module' });
  await writeJson(reference, 'units.json', [
    { race: 'Humans', units: [{ name: 'Knight' }, { name: 'Veteran', Hits: '170' }] },
  ]);
  await writeJson(reference, 'units-merged.json', [
    { code: 'AHDX', name: 'Knight', manual_by_race: { Humans: { name: 'Knight', manual_index: 0 } } },
    { manual_by_race: { Dwarves: { name: 'Veteran', manual_index: 1 } } },
  ]);
  server = spawn(process.execPath, [join(hub, 'server', 'index.js')], {
    env: { ...process.env, HUB_REFERENCE_DIR: reference, HUB_HOST: '127.0.0.1', HUB_PORT: '0' },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const output = createInterface({ input: server.stdout });
  const [address] = await Promise.race([
    once(output, 'line', { signal: t.signal }),
    once(server, 'close', { signal: t.signal }).then(([code]) => assert.fail('Hub exited with code ' + code)),
  ]);
  const endpoint = 'http://' + address.split(' ').at(-1) + '/api/feedback';
  const target = { path: 'reverse-engineering/extracted/units.json#1', field: 'Hits' };
  const post = target => fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ target, text: 'Review this manual stat.' }),
  });

  const accepted = await post(target);
  assert.equal(accepted.status, 201);
  assert.deepEqual((await accepted.json()).target, target);
  const response = await fetch(new URL('/api/reference/manual/0', endpoint));
  assert.deepEqual(await response.json(), {
    rows: [{ name: 'Knight', race: 'Humans', manual_index: 0 }],
    match: { name: 'Knight', code: 'AHDX', position: 0 },
  });
  const matched = await post({ path: 'reverse-engineering/extracted/units.json#0', field: null });
  assert.equal(matched.status, 201);
});


test('warns about duplicate manual indices and keeps the first valid match', async t => {
  const directory = await temporary(t);
  const entry = { name: 'Knight', manual_index: 0 };
  await writeJson(directory, 'units.json', [{ race: 'Humans', units: [{ name: 'Knight' }] }]);
  await writeJson(directory, 'units-merged.json', [
    { code: 'AHDX', manual_by_race: { Humans: entry } },
    { code: 'AHJX', manual_by_race: { Humans: entry } },
  ]);
  const list = await loadReference(directory, 'manual');
  assert.match(list.warning, /^\[units\].*duplicate manual_index 0/);
  assert.deepEqual(list.rows, []);
  const detail = await loadReference(directory, 'manual', 0);
  assert.equal(detail.warning, list.warning);
  assert.equal(detail.match.code, 'AHDX');
});

test('warns about malformed buildings with a stable dataset prefix', async t => {
  const directory = await temporary(t);
  await writeFile(join(directory, 'buildings.json'), '{');
  const buildings = await loadReference(directory, 'buildings');
  assert.deepEqual(buildings.rows, []);
  assert.match(buildings.warning, /^\[buildings\].*buildings\.json/);
});

test('warns about malformed merged units while keeping manual rows available', async t => {
  const directory = await temporary(t);
  await writeJson(directory, 'units.json', [{ race: 'Humans', units: [{ name: 'Knight' }] }]);
  for (const invalid of ['{', '{}', '[null]']) {
    await writeFile(join(directory, 'units-merged.json'), invalid);
    const units = await loadReference(directory, 'units');
    assert.deepEqual(units.rows, []);
    assert.match(units.warning, /^\[units\].*units-merged\.json/);
    const manual = await loadReference(directory, 'manual');
    assert.equal(manual.rows[0].name, 'Knight');
    assert.equal(manual.warning, units.warning);
  }
});
