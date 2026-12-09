import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import { mkdir, mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import { loadContent, readFeedback, writeJson } from '../server/files.js';

const script = fileURLToPath(new URL('../scripts/migrate-content.js', import.meta.url));
const serverFile = fileURLToPath(new URL('../server/index.js', import.meta.url));
const targets = JSON.parse(await readFile(new URL('./fixtures/legacy-targets.json', import.meta.url), 'utf8'));

async function startHub(t, content, reference) {
  const server = spawn(process.execPath, [serverFile], {
    env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0',
      HUB_CONTENT_DIR: content, HUB_REFERENCE_DIR: reference },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const closed = once(server, 'close');
  t.after(async () => {
    server.kill();
    await closed;
  });
  const output = createInterface({ input: server.stdout });
  const [address] = await Promise.race([
    once(output, 'line'),
    closed.then(([code]) => assert.fail('Hub exited with code ' + code)),
  ]);
  output.close();
  return 'http://' + address.split(' ').at(-1);
}

async function snapshot(root) {
  const paths = (await readdir(root, { recursive: true, withFileTypes: true }))
    .filter(entry => entry.isFile())
    .map(entry => join(entry.parentPath, entry.name))
    .sort();
  return Promise.all(paths.map(async path => [path, await readFile(path)]));
}

test('rejects orphan units without changing their source', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeJson(join(root, 'units/orphan'), 'scout.json', { name: 'Scout' });
  const before = await snapshot(root);
  const result = spawnSync(process.execPath, [script, '--content', root], { encoding: 'utf8' });
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /orphan units.*orphan/i);
  assert.deepEqual(await snapshot(root), before);
});

test('rejects colliding region ids before writing the campaign', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeJson(join(root, 'worlds'), 'frontier.json', { name: 'Frontier', maps: ['River', 'Hill'] });
  await writeJson(join(root, 'worlds'), 'frontier-2.json', { name: 'Coast', maps: ['Harbor'] });
  const before = await snapshot(root);
  const result = spawnSync(process.execPath, [script, '--content', root], { encoding: 'utf8' });
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /duplicate region id.*frontier-2/i);
  assert.deepEqual(await snapshot(root), before);
});

test('indexed map comments follow their specific conquest region', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeJson(join(root, 'worlds'), 'coast.json', { name: 'Coast', maps: ['Harbor'] });
  await writeJson(join(root, 'worlds'), 'frontier.json', { name: 'Frontier', maps: ['River', 'Hill'] });
  const id = 'eaca627e-5f71-4508-ba0e-000000000000';
  const legacy = { path: 'worlds/frontier.json', field: 'maps.1' };
  const createdAt = '2026-12-09T00:00:00Z';
  await writeJson(join(root, 'feedback'), id + '.json', { id, target: legacy, createdAt });
  const outOfRangeId = 'eaca627e-5f71-4508-ba0e-000000000001';
  const outOfRange = { path: 'worlds/frontier.json', field: 'maps.5' };
  await writeJson(join(root, 'feedback'), outOfRangeId + '.json',
    { id: outOfRangeId, target: outOfRange, createdAt });
  const result = spawnSync(process.execPath, [script, '--content', root], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
  const comments = await readFeedback(join(root, 'feedback'));
  assert.deepEqual(comments.find(comment => comment.id === id).target,
    { path: 'world/world.json', field: 'regions.2.map', legacy });
  assert.deepEqual(comments.find(comment => comment.id === outOfRangeId).target,
    { ...outOfRange, unresolved: true, legacy: outOfRange });
  const campaign = await loadContent(root);
  assert.equal(campaign.worlds[0].regions[2].name, 'Frontier — Hill');
});

test('skips reference indices without an extraction and retries unresolved targets', async t => {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const root = join(directory, 'content');
  const reference = join(directory, 'reference');
  const feedback = join(root, 'feedback');
  const path = 'reverse-engineering/extracted/units-merged.json#0';
  const original = { path, field: 'name' };
  const targets = [original, { ...original, unresolved: true }, { ...original, unresolved: true, legacy: original }];
  for (const [index, target] of targets.entries()) {
    const id = 'eaca627e-5f71-4508-ba0e-00000000000' + index;
    await writeJson(feedback, id + '.json', { id, target, createdAt: '2026-12-09T00:00:00Z' });
  }
  const run = (...args) => {
    const result = spawnSync(process.execPath, [script, '--content', root, ...args], { encoding: 'utf8' });
    assert.equal(result.status, 0, result.stderr);
    return result.stdout;
  };
  const before = await snapshot(feedback);
  assert.match(run(), /skipped \(no --reference\)/);
  assert.deepEqual(await snapshot(feedback), before);
  await writeJson(reference, 'units-merged.json', [{ name: 'Scout', code: 'SCOUT' }]);
  run('--reference', reference);
  for (const { target } of await readFeedback(feedback)) {
    assert.deepEqual(target, { path: path.replace('#0', '#SCOUT'), field: 'name', legacy: original });
  }
});

test('resumes after an interruption during source cleanup', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeJson(join(root, 'races'), 'test.json', { name: 'Test', worlds: ['frontier'] });
  await writeJson(join(root, 'units/test'), 'scout.json', { name: 'Scout' });
  await writeJson(join(root, 'worlds'), 'frontier.json', { name: 'Frontier' });
  const id = 'eaca627e-5f71-4508-ba0e-000000000000';
  await writeJson(join(root, 'feedback'), id + '.json', {
    id, createdAt: '2026-12-09T00:00:00Z', target: { path: 'races/test.json', field: 'worlds' },
  });
  const interrupt = `import fs from 'node:fs/promises';
    import { syncBuiltinESMExports } from 'node:module';
    const unlink = fs.unlink;
    fs.unlink = async path => {
      await unlink(path);
      if (path.endsWith('test.json')) process.exit(42);
    };
    syncBuiltinESMExports();`;
  const args = [script, '--content', root];
  const interrupted = spawnSync(process.execPath,
    ['--import', 'data:text/javascript,' + encodeURIComponent(interrupt), ...args], { encoding: 'utf8' });
  assert.equal(interrupted.status, 42, interrupted.stderr);
  assert.ok((await readdir(root)).includes('.migration-cleanup.json'));
  const before = await snapshot(root);
  const dryRun = spawnSync(process.execPath, [...args, '--dry-run'], { encoding: 'utf8' });
  assert.equal(dryRun.status, 0, dryRun.stderr);
  assert.match(dryRun.stdout, /Remove empty directory units\/test\//);
  assert.deepEqual(await snapshot(root), before);

  const resumed = spawnSync(process.execPath, args, { encoding: 'utf8' });
  assert.equal(resumed.status, 0, resumed.stderr);
  assert.match(resumed.stdout, /Remove empty directory units\/test\//);
  const directories = await readdir(root);
  assert.ok(!directories.includes('units') && !directories.includes('worlds'));
  const content = await loadContent(root);
  assert.equal(content.worlds[0].regions[0].homeRace, 'test');
  assert.equal(content.units[0].name, 'Scout');
  const [comment] = await readFeedback(join(root, 'feedback'));
  assert.equal(comment.target.path, 'races/test/race.json');
  const after = await snapshot(root);
  assert.match(spawnSync(process.execPath, args, { encoding: 'utf8' }).stdout, /No changes/);
  assert.deepEqual(await snapshot(root), after);
});

test('migrates legacy content and feedback once, with a read-only dry run', { timeout: 10_000 }, async t => {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-layout-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const root = join(directory, 'content');
  const reference = join(directory, 'reference');
  const comments = targets.map(([path, field], index) => ({
    id: 'eaca627e-5f71-4508-ba0e-' + String(index).padStart(12, '0'),
    status: index % 2 ? 'pending' : 'done',
    createdAt: '2026-12-09T00:00:00Z', updatedAt: '2026-12-09T01:00:00Z',
    target: { path, field }, text: 'Revisão · texto — original…',
  }));
  for (const comment of comments) await writeJson(join(root, 'feedback'), comment.id + '.json', comment);
  await writeJson(join(root, 'races'), 'test.json', { name: 'Test', worlds: ['borderlands'] });
  await writeJson(join(root, 'units/test'), 'scout.json', {
    name: 'Scout', draft: true, damageCalculation: 'Custom damage', notes: 'Original notes',
    stats: { hits: 10 }, model: 'test/scout.glb',
  });
  await writeJson(join(root, 'units/test'), 'guard.json', {
    name: 'Guard', damageCalculation: 'Formula and inputs are pending.',
  });
  await writeJson(join(root, 'worlds'), 'borderlands.json', {
    name: 'Borderlands', description: 'A frontier', maps: ['River Crossing', 'Hill Pass'],
  });
  await writeJson(reference, 'units-merged.json', [{ name: 'Scout', code: 'SCOUT' }]);
  await writeJson(reference, 'units.json', [{ race: 'Test', units: [{ name: 'Scout' }] }]);
  const model = Buffer.from('glTF fixture');
  await mkdir(join(root, 'models/test'), { recursive: true });
  await writeFile(join(root, 'models/test/scout.glb'), model);
  await mkdir(join(root, 'knowledge'));
  await writeFile(join(root, 'knowledge/vision.md'), '---\ntitle: Vision\narea: game\norder: 1\nstatus: draft\n---\n## Pillars\n');
  const run = (...args) => {
    const result = spawnSync(process.execPath, [script, '--content', root, '--reference', reference, ...args],
      { encoding: 'utf8' });
    assert.equal(result.status, 0, result.stderr);
    return result.stdout;
  };
  const before = await snapshot(root);
  assert.match(run('--dry-run'), /borderlands/);
  assert.deepEqual(await snapshot(root), before);
  assert.match(run(), /races\/test\.json#worlds removed: \["borderlands"\]/);
  const content = await loadContent(root);
  const scout = content.units.find(unit => unit.id === 'scout');
  const guard = content.units.find(unit => unit.id === 'guard');
  assert.equal(scout.notes, 'Original notes\n\nCustom damage');
  assert.equal(scout.model, 'model.glb');
  assert.equal(guard.damageCalculation, undefined);
  assert.equal(guard.notes, undefined);
  assert.equal(content.races[0].worlds, undefined);
  assert.equal(content.worlds[0].regions[0].map, 'river-crossing');
  assert.equal(content.worlds[0].regions[1].map, 'hill-pass');
  const migrated = new Map((await readFeedback(join(root, 'feedback'))).map(comment => [comment.id, comment]));
  for (const [index, comment] of comments.entries()) {
    const [path, field, nextPath, nextField, unresolved] = targets[index];
    const changed = path !== nextPath || field !== nextField || unresolved;
    assert.deepEqual(migrated.get(comment.id), {
      ...comment, target: { path: nextPath, field: nextField,
        ...(changed ? { legacy: { path, field } } : {}), ...(unresolved ? { unresolved } : {}) },
    });
  }
  const after = await snapshot(root);
  assert.match(run(), /No changes/);
  assert.deepEqual(await snapshot(root), after);

  const url = await startHub(t, root, reference);
  const post = target => fetch(url + '/api/feedback', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ target, text: 'Review this field.' }),
  });
  for (const { target } of migrated.values()) {
    const response = await post(target);
    assert.equal(response.status, 201, target.path + '#' + target.field);
  }
  for (const field of ['regions.2.map', 'regions.length', 'regions.00.map', 'regions.0.benefit.kind.extra']) {
    assert.equal((await post({ path: 'world/world.json', field })).status, 400, field);
  }
  const asset = await fetch(url + '/model-assets/races/test/units/scout/model.glb');
  assert.equal(asset.status, 200);
  assert.deepEqual(Buffer.from(await asset.arrayBuffer()), model);
});
