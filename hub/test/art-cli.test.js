import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';

const run = promisify(execFile);
const cli = fileURLToPath(new URL('../server/art-cli.js', import.meta.url));

test('the art CLI creates, adds files with tool data and approves', async t => {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-art-cli-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const env = { ...process.env, HUB_CONTENT_DIR: join(directory, 'content'), HUB_ART_MEDIA_DIR: join(directory, 'media') };
  const call = (...args) => run(process.execPath, [cli, ...args], { env });
  await writeFile(join(directory, 'walk.mp4'), 'video');
  await writeFile(join(directory, 'body.png'), 'png');
  await call('create', 'dwarves', 'dwarf-infantry', 'Dwarf Infantry');
  await call('add', 'dwarves', 'dwarf-infantry', 'concept', 'body', join(directory, 'body.png'),
    '--author', 'claude', '--note', 'T-pose', '--tool', '{"provider":"canva"}', '--verdict', 'pass', '--reason', 'strict front');
  const { stdout } = await call('add', 'dwarves', 'dwarf-infantry', 'animation', 'walk', join(directory, 'walk.mp4'), '--author', 'tripo');
  assert.match(stdout, /animation\/walk v001/);
  await call('approve', 'dwarves', 'dwarf-infantry', 'concept', 'body', 'v001');
  const art = JSON.parse(await readFile(join(directory, 'content/art/dwarves/dwarf-infantry/art.json'), 'utf8'));
  assert.equal(art.slots['concept/body'].approved, 'v001');
  assert.deepEqual(art.slots['concept/body'].versions[0].tool, { provider: 'canva' });
  assert.deepEqual(art.slots['concept/body'].versions[0].verdict, { result: 'pass', reason: 'strict front' });
  assert.equal(await readFile(join(directory, 'media/art/dwarves/dwarf-infantry/animation/walk/v001/walk.mp4'), 'utf8'), 'video');
  await assert.rejects(call('add', 'dwarves', 'dwarf-infantry', 'sketch', 'x', join(directory, 'body.png')), /Unknown stage/);
  const { stdout: report } = await call('validate');
  assert.match(report, /1 unit, no problems/);
  assert.match((await call('delete', 'dwarves', 'dwarf-infantry', 'animation', 'walk', 'v001')).stdout, /Deleted animation\/walk v001/);
  assert.match((await call('delete', 'dwarves', 'dwarf-infantry')).stdout, /Deleted dwarves\/dwarf-infantry/);
  assert.match((await call('validate')).stdout, /0 units, no problems/);
  await call('create', 'dwarves', 'dwarf-infantry', 'Dwarf Infantry', '--unit-id', 'adix');
  await assert.rejects(call('create', 'dwarves', 'adix', 'Dwarf Infantry'), /already has art at dwarves\/dwarf-infantry/);
});

test('the art CLI records where a version came from', async t => {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-art-cli-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const env = { ...process.env, HUB_CONTENT_DIR: join(directory, 'content'), HUB_ART_MEDIA_DIR: join(directory, 'media') };
  const call = (...args) => run(process.execPath, [cli, ...args], { env });
  const file = join(directory, 'a.png');
  await writeFile(file, 'png');
  await call('create', 'dwarves', 'x', 'X');
  await call('add', 'dwarves', 'x', 'concept', 'axe', file);
  await call('add', 'dwarves', 'x', 'concept', 'shield', file);
  await call('add', 'dwarves', 'x', 'model', 'assembled', file, '--from', 'concept/axe@v001,concept/shield@v001');
  await call('add', 'dwarves', 'x', 'views', 'axe', file);
  assert.match((await call('link', 'dwarves', 'x', 'views', 'axe', 'v001', 'concept/axe@v001')).stdout, /views\/axe v001 from concept\/axe@v001/);
  const art = JSON.parse(await readFile(join(directory, 'content/art/dwarves/x/art.json'), 'utf8'));
  assert.deepEqual(art.slots['model/assembled'].versions[0].sources, ['concept/axe@v001', 'concept/shield@v001']);
  assert.deepEqual(art.slots['views/axe'].versions[0].sources, ['concept/axe@v001']);
});

test('the art CLI names an option and marks art as a building (T173)', async t => {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-art-cli-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const env = { ...process.env, HUB_CONTENT_DIR: join(directory, 'content'), HUB_ART_MEDIA_DIR: join(directory, 'media') };
  const call = (...args) => run(process.execPath, [cli, ...args], { env });
  const read = async () => JSON.parse(await readFile(join(directory, 'content/art/dwarves/citadel/art.json'), 'utf8'));
  const file = join(directory, 'a.png');
  await writeFile(file, 'png');
  await call('create', 'dwarves', 'citadel', 'Citadel');
  await call('add', 'dwarves', 'citadel', 'concept', 'option-a', file, '--title', 'Clay');
  assert.equal((await read()).slots['concept/option-a'].title, 'Clay');
  assert.match((await call('title', 'dwarves', 'citadel', 'concept', 'option-a', 'Barro e Ferro')).stdout, /concept\/option-a: Barro e Ferro/);
  assert.equal((await read()).slots['concept/option-a'].title, 'Barro e Ferro');
  await assert.rejects(call('title', 'dwarves', 'citadel', 'concept', 'option-b', 'Pedreira'), /Slot not found/);
  await assert.rejects(call('title', 'dwarves', 'citadel', 'concept', 'option-a', 'x'.repeat(61)), /Invalid title/);
  await call('set', 'dwarves', 'citadel', '--kind', 'building', '--unit-id', 'bkd0');
  assert.equal((await read()).kind, 'building');
  assert.equal((await read()).unitId, 'bkd0');
  await assert.rejects(call('set', 'dwarves', 'citadel', '--kind', 'ship'), /Unknown kind/);
  assert.match((await call('validate')).stdout, /no problems/);
});
