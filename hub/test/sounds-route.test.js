import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { cp, mkdtemp, rm, symlink, unlink, utimes, writeFile } from 'node:fs/promises';
import { get } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

test('the Hub serves only available, catalogued WAVs and tolerates an absent catalog', { timeout: 10_000 }, async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-sounds-'));
  const fixtures = new URL('../e2e/fixtures/reference/', import.meta.url);
  let server;
  let closed;
  try {
    await cp(new URL('sounds/', fixtures), join(root, 'sounds'), { recursive: true });
    await cp(new URL('sounds.json', fixtures), join(root, 'sounds.json'));
    const catalog = join(root, 'sounds.json');
    const fixedTime = new Date(2020, 0, 1);
    await utimes(catalog, fixedTime, fixedTime);
    await cp(join(root, 'sounds/speech/URESSelect1.wav'), join(root, 'sounds/speech/unlisted.wav'));
    server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
      env: { ...process.env, HUB_HOST: '127.0.0.1', HUB_PORT: '0', HUB_REFERENCE_DIR: root },
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    closed = new Promise(resolve => server.once('close', resolve));
    const lines = createInterface({ input: server.stdout });
    const origin = await new Promise((resolve, reject) => {
      server.once('error', reject);
      server.once('close', code => reject(new Error('Hub exited: ' + code)));
      lines.on('line', line => {
        const address = /^Warlords Hub listening on (127\.0\.0\.1:\d+)$/.exec(line);
        if (address) resolve('http://' + address[1]);
      });
    });
    lines.close();
    const listed = '/reference-sounds/speech/URESSelect1.wav';
    const sound = await fetch(origin + listed);
    assert.equal(sound.status, 200);
    assert.equal(sound.headers.get('content-type'), 'audio/wav');
    assert.equal(Buffer.from(await sound.arrayBuffer()).toString('ascii', 0, 4), 'RIFF');
    for (const path of [
      '/reference-sounds/speech/URESReady.wav',
      '/reference-sounds/speech/unlisted.wav',
      '/reference-sounds/sfx/URESSelect1.wav',
      '/reference-sounds/speech/../speech/URESSelect1.wav',
      '/reference-sounds/speech/%2e%2e/speech/URESSelect1.wav',
      '/reference-sounds/speech/..%5cspeech%5cURESSelect1.wav',
    ]) {
      const status = await new Promise((resolve, reject) => {
        get(origin, { path }, response => {
          response.resume();
          resolve(response.statusCode);
        }).on('error', reject);
      });
      assert.equal(status, 404, path);
    }
    await t.test('a listed symlink outside the sound directory returns 404',
      { skip: process.platform === 'win32' }, async () => {
        const outside = join(root, 'outside.wav');
        await cp(join(root, 'sounds/speech/URESSelect1.wav'), outside);
        await symlink(outside, join(root, 'sounds/speech/URESReady.wav'));
        assert.equal((await fetch(origin + '/reference-sounds/speech/URESReady.wav')).status, 404);
      });
    await writeFile(catalog, '{invalid JSON');
    await utimes(catalog, fixedTime, fixedTime);
    assert.equal((await fetch(origin + listed)).status, 404, 'reload a changed size with the same timestamp');
    await cp(new URL('sounds.json', fixtures), catalog);
    assert.equal((await fetch(origin + listed)).status, 200);
    await writeFile(catalog, '{invalid JSON');
    assert.equal((await fetch(origin + listed)).status, 404);
    await unlink(catalog);
    const absent = await fetch(origin + '/api/reference/sounds?building=BRC1');
    assert.equal(absent.status, 200);
    assert.deepEqual(await absent.json(), { unit: null, building: null, missing: true });
    assert.equal((await fetch(origin + listed)).status, 404);
    assert.equal((await fetch(origin + '/reference')).status, 200);
  } finally {
    if (server) {
      server.kill();
      await closed;
    }
    await rm(root, { recursive: true, force: true });
  }
});
