import assert from 'node:assert/strict';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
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
  assert.ok(races.some(race => race.id === 'demons'));
  assert.ok(worlds.some(world => world.id === humans.worlds[0]));
  assert.deepEqual(units.filter(unit => unit.race === 'humans').map(unit => unit.id),
    ['black-mage', 'griffon', 'knight', 'peasant', 'red-mage', 'white-mage']);
  const peasant = units.find(unit => unit.id === 'peasant');
  assert.equal(peasant.role, 'Builder');
  assert.equal(peasant.path, 'units/humans/peasant.json');
  assert.equal(peasant.model, null);
  assert.deepEqual(peasant.stats, {});
});

test('writes one comment per file and reads pending and done statuses', async t => {
  const directory = await temporary(t);
  const target = { path: 'units/humans/peasant.json', field: 'role' };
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
    { missing: false, rows: [{ name: 'Example unit', armor: { fire: 2 }, race: 'Example' }] });
  assert.deepEqual(await loadReference(directory, 'units'), { missing: false, rows: merged });
  assert.deepEqual(await loadReference(directory, 'buildings'), { missing: false, rows: buildings });
  assert.deepEqual(await loadReference(directory, 'spells'), { missing: true, rows: [] });
  assert.equal(await loadReference(directory, '../other'), null);
});

test('lists only unmatched manual rows and retains them if merged data is missing', async t => {
  const directory = await temporary(t);
  const knight = { name: 'Knight', Hits: '150' };
  const veteran = { name: 'Knight', Hits: '170' };
  const manual = [{ race: 'Humans', units: [knight, veteran] }];
  await writeJson(directory, 'units.json', manual);
  assert.deepEqual((await loadReference(directory, 'manual')).rows,
    [{ ...knight, race: 'Humans' }, { ...veteran, race: 'Humans' }]);

  await writeJson(directory, 'units-merged.json', [{ code: 'AHDX', manual_index: 0, manual: { Hits: '150' } }]);
  assert.deepEqual((await loadReference(directory, 'manual')).rows, [{ ...veteran, race: 'Humans' }]);

  await writeJson(directory, 'units-merged.json', [
    { code: 'AHDX', manual_index: 0, manual: { Hits: '150' } },
    { code: 'AHJX', manual_index: 1, manual: { Hits: '170' } },
  ]);
  assert.deepEqual(await loadReference(directory, 'manual'), { missing: false, rows: [] });
});
