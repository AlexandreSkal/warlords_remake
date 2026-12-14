import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import { mkdir, mkdtemp, rm, symlink, writeFile } from 'node:fs/promises';
import { syncBuiltinESMExports } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { productionRoute } from '../server/update-status.js';

async function fixture(t) {
  const content = await mkdtemp(join(tmpdir(), 'warlords-assets-'));
  t.after(() => rm(content, { recursive: true, force: true }));
  return {
    content,
    async put(path, data = 'fixture') {
      const absolute = join(content, path);
      await mkdir(dirname(absolute), { recursive: true });
      await writeFile(absolute, data);
    },
    async list(query = '') {
      let result;
      await productionRoute('/api/assets', {
        content, searchParams: new URLSearchParams(query),
        json: (_, status, body) => { result = { status, body }; },
      });
      return result;
    },
  };
}

test('asset ownership follows neutral, shared building and race hero layouts', async t => {
  const { put, list } = await fixture(t);
  const cases = [
    ['neutral/units/wolf/model.png', 'neutral/units/wolf/wolf.json', '/world/neutral/units/wolf'],
    ['buildings/shared/tower/model.png', 'buildings/shared/tower/building.json', null],
    ['races/rangers/hero.png', 'races/rangers/hero.json', '/races/rangers/hero'],
  ];
  for (const [path, descriptor] of cases) {
    await put(path);
    await put(descriptor, '{}');
  }
  const { status, body: { assets } } = await list();
  assert.equal(status, 200);
  for (const [path, descriptor, url] of cases) {
    assert.deepEqual(assets.find(asset => asset.path === path)?.owner, { path: descriptor, url });
  }
  assert.deepEqual((await list('race=rangers')).body.assets.map(asset => asset.path), ['races/rangers/hero.png']);
  for (const query of ['race=', 'race=Rangers', 'race=..%2Frangers']) {
    assert.equal((await list(query)).status, 400);
  }
});

test('the library marks invalid, truncated and oversized model metadata', async t => {
  const { put, list } = await fixture(t);
  const truncated = Buffer.alloc(20);
  truncated.write('glTF');
  truncated.writeUInt32LE(2, 4);
  truncated.writeUInt32LE(truncated.length, 8);
  truncated.writeUInt32LE(4, 12);
  truncated.write('JSON', 16);
  const large = Buffer.concat([
    Buffer.from('{"asset":{"version":"2.0"}}'),
    Buffer.alloc(1024 * 1024, 32),
  ]);
  await put('invalid.glb');
  await put('truncated.glb', truncated);
  await put('large.gltf', large);
  assert.deepEqual((await list()).body.assets.map(({ path, validation }) => [path, validation]), [
    ['invalid.glb', 'invalid'], ['large.gltf', 'metadata too large'], ['truncated.glb', 'invalid'],
  ]);
});

test('the library skips symlinked assets and directories', async t => {
  const { content, put, list } = await fixture(t);
  await put('real/picture.png');
  try {
    await symlink(join(content, 'real/picture.png'), join(content, 'alias.png'), 'file');
  } catch (error) {
    if (process.platform !== 'win32' || !['EPERM', 'EACCES'].includes(error.code)) throw error;
    t.diagnostic('File symlinks require additional permissions on Windows; checking a directory junction');
  }
  await symlink(join(content, 'real'), join(content, 'alias'), process.platform === 'win32' ? 'junction' : 'dir');
  assert.deepEqual((await list()).body.assets.map(asset => asset.path), ['real/picture.png']);
});

test('the asset library skips entries when the filesystem denies access', async t => {
  const { content, put, list } = await fixture(t);
  await put('visible.png');
  await put('blocked.gltf', '{"asset":{"version":"2.0"}}');
  await put('blocked-directory/hidden.png');
  const { open, opendir } = fs;
  const denied = code => Object.assign(new Error('Access denied'), { code });
  const fileMock = t.mock.method(fs, 'open', (path, ...args) => {
    if (path === join(content, 'blocked.gltf')) throw denied('EPERM');
    return open(path, ...args);
  });
  const directoryMock = t.mock.method(fs, 'opendir', (path, ...args) => {
    if (path === join(content, 'blocked-directory')) throw denied('EACCES');
    return opendir(path, ...args);
  });
  syncBuiltinESMExports();
  try {
    const { status, body } = await list();
    assert.equal(status, 200);
    assert.deepEqual(body.assets.map(asset => asset.path), ['visible.png']);
  } finally {
    fileMock.mock.restore();
    directoryMock.mock.restore();
    syncBuiltinESMExports();
  }
});

test('the asset library reports when the walk exceeds eight directory levels', async t => {
  const { put, list } = await fixture(t);
  await put('a/b/c/d/e/f/g/h/visible.png');
  await put('a/b/c/d/e/f/g/h/i/deep.png');
  const { body } = await list();
  assert.equal(body.truncated, true);
  assert.deepEqual(body.assets.map(asset => asset.path), ['a/b/c/d/e/f/g/h/visible.png']);
});

test('the asset library scans at most 2000 files, including non-assets', async t => {
  const { put, list } = await fixture(t);
  await Promise.all(Array.from({ length: 100 }, (_, dir) => put(dir + '/asset.png')));
  for (let entry = 0; entry < 20; entry++) {
    await Promise.all(Array.from({ length: 100 }, (_, dir) => put(dir + '/note-' + entry + '.txt')));
  }
  const { body } = await list();
  assert.equal(body.truncated, true);
  assert.ok(body.assets.length < 100);
});

test('the asset cache expires after ten seconds and is shared across race filters', async t => {
  t.mock.timers.enable({ apis: ['Date'], now: 0 });
  const { put, list } = await fixture(t);
  const other = await fixture(t);
  await put('races/rangers/first.png');
  await other.put('separate.png');
  assert.equal((await list()).body.assets.length, 1);
  await put('races/rangers/second.png');
  t.mock.timers.tick(9999);
  assert.deepEqual((await list('race=rangers')).body.assets.map(asset => asset.path), ['races/rangers/first.png']);
  assert.deepEqual((await other.list()).body.assets.map(asset => asset.path), ['separate.png']);
  t.mock.timers.tick(1);
  assert.equal((await list('race=rangers')).body.assets.length, 2);
});
