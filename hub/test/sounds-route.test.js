import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { cp, mkdtemp, rm, unlink } from 'node:fs/promises';
import { get } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

test('the Hub serves only catalogued WAVs and tolerates an absent catalog', { timeout: 10_000 }, async () => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-sounds-'));
  const fixtures = new URL('../e2e/fixtures/reference/', import.meta.url);
  let server;
  let closed;
  try {
    await cp(new URL('sounds/', fixtures), join(root, 'sounds'), { recursive: true });
    await cp(new URL('sounds.json', fixtures), join(root, 'sounds.json'));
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
    await unlink(join(root, 'sounds.json'));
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
