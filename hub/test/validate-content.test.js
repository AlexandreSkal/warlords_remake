import { deepEqual, equal, match } from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { createServer } from 'node:http';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';

const hub = fileURLToPath(new URL('../', import.meta.url));

test('the CLI reports malformed content and broken references with relative paths', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-schema-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const files = JSON.parse(await readFile(new URL('./fixtures/schema-v2.json', import.meta.url), 'utf8'));
  async function write(path, contents) {
    const file = join(root, path);
    await mkdir(dirname(file), { recursive: true });
    await writeFile(file, contents, 'utf8');
  }
  for (const [path, data] of Object.entries(files)) await write(path, JSON.stringify(data));
  const command = 'npm run --silent validate-content';
  const run = () => spawnSync(command, {
    cwd: hub,
    env: { ...process.env, HUB_CONTENT_DIR: root },
    shell: true,
    encoding: 'utf8',
  });
  await write('races/humans.json', '{');
  await write('world/old/world.json', '{');
  await write('knowledge/ignored.json', '{');
  const valid = run();
  equal(valid.status, 0, valid.stderr);
  deepEqual(JSON.parse(valid.stdout), {
    errors: [],
    warnings: [
      { path: 'races/humans.json', message: 'v1 layout, migrated by T017' },
      { path: 'world/old/world.json', message: 'Unrecognised content file' },
    ],
    validatedFiles: 5,
  });
  await write('world/world.json', '{');
  await rm(join(root, 'buildings', 'shared', 'hall', 'building.json'));
  const invalid = run();
  equal(invalid.status, 1, invalid.stderr);
  const { errors } = JSON.parse(invalid.stdout);
  match(errors.find(issue => issue.path === 'world/world.json').message, /Invalid JSON/);
  equal(errors.some(issue => issue.path === 'races/humans/race.json#sharedBuildings.0'), true);
});

test('the validation route serves the same report as the CLI', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-validate-route-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await mkdir(join(root, 'world'));
  await writeFile(join(root, 'world', 'world.json'), '{', 'utf8');
  const { validateRoute } = await import('../server/validate-route.js');
  const server = createServer((_request, response) => validateRoute(response, root));
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  t.after(() => new Promise(resolve => server.close(resolve)));
  const response = await fetch(`http://127.0.0.1:${server.address().port}/api/validate`);
  equal(response.status, 200);
  match(response.headers.get('content-type'), /^application\/json/);
  deepEqual(await response.json(), {
    errors: [{ path: 'world/world.json', message: 'Invalid JSON' }], warnings: [], validatedFiles: 0,
  });
});
