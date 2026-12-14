import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { cp, mkdir, mkdtemp, rename, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { createInterface } from 'node:readline';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

test('history follows a renamed hero record and rejects paths outside content', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-design-records-'));
  let server;
  t.after(async () => {
    if (server?.exitCode === null) {
      const exited = once(server, 'exit');
      server.kill();
      await exited;
    }
    await rm(root, { recursive: true, force: true });
  });
  const content = join(root, 'content');
  await cp(new URL('./fixtures/design-records/', import.meta.url), root, { recursive: true });
  const path = 'heroes/abilities/trail-mark.json';
  const oldPath = join(dirname(join(content, path)), 'trail-sign.json');
  await rename(join(content, path), oldPath);
  await writeFile(join(root, 'outside.md'), '# Outside\n');
  await mkdir(join(content, 'feedback'));
  await writeFile(join(content, 'feedback', 'internal.md'), '# Feedback\n');
  const git = (...args) => execFileSync('git', ['-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test',
    '-c', 'commit.gpgSign=false', ...args], { cwd: root, stdio: 'pipe' });
  git('init', '-q');
  git('add', '.');
  git('commit', '-qm', 'Add trail marker');
  await rename(oldPath, join(content, path));
  git('add', '-A');
  git('commit', '-qm', 'Rename trail marker');

  server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
    env: { ...process.env, HUB_PORT: '0', HUB_HOST: '127.0.0.1', HUB_CONTENT_DIR: content },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const [line] = await once(createInterface({ input: server.stdout }), 'line', {
    signal: AbortSignal.timeout(10_000),
  });
  assert.match(line, /^Warlords Hub listening on 127\.0\.0\.1:\d+$/);
  const origin = 'http://' + line.split(' ').at(-1);
  const history = filename => fetch(origin + '/api/changes?' + new URLSearchParams({ path: filename }));

  const response = await history(path);
  assert.equal(response.status, 200);
  const records = await response.json();
  assert.deepEqual(records.map(record => record.message), ['Rename trail marker', 'Add trail marker']);
  assert.ok(records.every(record => Number.isFinite(Date.parse(record.date))));
  for (const outside of ['../outside.md', join(root, 'outside.md'), '..\\outside.md', ':(top)outside.md', 'heroes/../outside.md']) {
    assert.equal((await history(outside)).status, 404, outside);
  }

  await t.test('only public record directories expose history', async () => {
    assert.equal((await history('feedback/internal.md')).status, 404);
  });
  await t.test('a new HEAD refreshes history for the same record', async () => {
    await writeFile(join(content, path), '{"name":"Updated trail marker"}\n');
    git('add', '-A');
    git('commit', '-qm', 'Update trail marker');
    const refreshed = await history(path);
    assert.equal(refreshed.status, 200);
    assert.equal((await refreshed.json())[0].message, 'Update trail marker');
  });
  await t.test('a burst receives 503 responses and can retry afterward', async () => {
    const responses = await Promise.all(Array.from({ length: 20 }, () => history(path)));
    assert.ok(responses.every(result => [200, 503].includes(result.status)));
    assert.ok(responses.some(result => result.status === 503), 'expected a busy response');
    assert.equal((await history(path)).status, 200);
  });
});
