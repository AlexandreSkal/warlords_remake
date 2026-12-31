import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { symlink, unlink, writeFile } from 'node:fs/promises';
import { createInterface } from 'node:readline';
import { after, before, test } from 'node:test';
import { fileURLToPath } from 'node:url';

const servers = [];
const fixtureRoot = new URL('./fixtures/tasks/', import.meta.url);
let origin;

async function startHub({ root = fixtureRoot, preload } = {}) {
  const args = preload ? ['--import', 'data:text/javascript,' + encodeURIComponent(preload)] : [];
  args.push(fileURLToPath(new URL('../server/index.js', import.meta.url)));
  const server = spawn(process.execPath, args, {
    env: {
      ...process.env,
      HUB_HOST: '127.0.0.1',
      HUB_PORT: '0',
      HUB_TASKS_DIR: fileURLToPath(root),
      HUB_REFERENCE_DIR: fileURLToPath(fixtureRoot),
    },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  servers.push(server);
  const output = createInterface({ input: server.stdout });
  const [line] = await once(output, 'line', { signal: AbortSignal.timeout(5000) });
  assert.match(line, /^Warlords Hub listening on 127\.0\.0\.1:\d+$/);
  return 'http://' + line.split(' ').at(-1);
}

before(async () => {
  origin = await startHub();
});

after(() => Promise.all(servers.map(async server => {
  if (!server.pid || server.exitCode !== null || server.signalCode !== null) return;
  const exited = once(server, 'exit');
  server.kill();
  await exited;
})));

test('tasks are listed by category then id, with malformed files visible', async () => {
  const response = await fetch(origin + '/api/tasks');
  assert.equal(response.status, 200);
  const tasks = await response.json();
  assert.deepEqual(tasks.map(({ id, category }) => [id, category]), [
    ['T009', 'Todo by user'], ['T012', 'Todo by user'],
    ['T010', 'Working'], ['T011', 'Working'],
    ['T002', 'Open'], ['T014', 'Open'], ['T015', 'Open'], ['T016', 'Open'],
    ['T013', 'Closed'],
  ]);
  assert.equal(tasks[0].owner_action, 'Confirm #2 & continue');
  assert.deepEqual(tasks[2], {
    id: 'T010', title: 'Active work', status: 'in-progress', category: 'Working',
    implementer: 'codex', depends_on: ['T002', 'T009'], area: [], owner_action: '',
  });
  assert.equal(tasks[4].title, 'Plan next step');
  assert.ok(tasks.find(task => task.id === 'T014').error);
});

test('JSON task responses disable MIME sniffing', async () => {
  for (const path of ['/api/tasks', '/api/tasks/T010', '/api/tasks/T999']) {
    const response = await fetch(origin + path);
    assert.equal(response.headers.get('x-content-type-options'), 'nosniff');
  }
});

test('a task id resolves only to a task file and returns the raw body', async () => {
  const response = await fetch(origin + '/api/tasks/T010');
  assert.equal(response.status, 200);
  const { frontMatter, body } = await response.json();
  assert.equal(frontMatter.id, 'T010');
  assert.deepEqual(frontMatter.depends_on, ['T002', 'T009']);
  assert.equal(body.replaceAll('\r\n', '\n'), '\nLine one\n<script>alert("fixture")</script> & text\n');
  for (const id of ['T999', 'TEMPLATE', 'T010-active.md', 'T010%0A', '..%2F..%2Fpackage.json', '..%5C..%5Cpackage.json',
    '..%252F..%252Fpackage.json']) {
    assert.equal((await fetch(origin + '/api/tasks/' + id)).status, 404, id);
  }
});

test('task directory failures render inside the Hub and filesystem paths stay private', async () => {
  const brokenOrigin = await startHub({ root: new URL('TEMPLATE.md', fixtureRoot) });
  for (const path of ['/tasks', '/tasks/T010']) {
    const response = await fetch(brokenOrigin + path);
    assert.equal(response.status, 500);
    assert.match(response.headers.get('content-type'), /^text\/html/);
    assert.match(await response.text(), /<main id="main">[\s\S]*Unable to load Hub data/);
  }
  const icon = await fetch(origin + '/reference-assets/icons/units/missing.png');
  assert.equal(icon.status, 404);
  assert.deepEqual(await icon.json(), { error: 'Not found' });
});

test('the board exposes owner actions and collapses closed tasks, with escaped task details', async () => {
  const board = await fetch(origin + '/tasks');
  assert.equal(board.status, 200);
  const html = await board.text();
  assert.match(html, /href="\/production\/tasks"[^>]*>Tasks<\/a>/);
  assert.match(html, /Todo by user \(2\)[\s\S]*Confirm #2 &amp; continue[\s\S]*Working \(2\)[\s\S]*Open \(4\)/);
  assert.match(html, /<details id="closed-tasks">\s*<summary>Closed \(1\)<\/summary>[\s\S]*T013/);
  assert.match(html, /T014[\s\S]*Task file error/);
  assert.match(html, /Your action: Confirm #2 &amp; continue/);
  assert.match(html, /Your action: Review and approve/);
  assert.doesNotMatch(html, /<small>\s*<\/small>/);

  const detail = await fetch(origin + '/tasks/T010');
  assert.equal(detail.status, 200);
  const page = await detail.text();
  assert.match(page, /<title>T010 · Active work · Warlords Hub<\/title>/);
  assert.match(page, /<th scope="row">depends_on<\/th><td>T002, T009<\/td>/);
  assert.match(page, /<p>Line one &lt;script&gt;alert\("fixture"\)&lt;\/script&gt; &amp; text<\/p>/);
  assert.doesNotMatch(page, /<script>alert\("fixture"\)<\/script>/);
  const missing = await fetch(origin + '/tasks/T999');
  assert.equal(missing.status, 404);
  assert.match(await missing.text(), /<h1 class="page-heading">Page not found<\/h1>\s*<a href="\/production\/tasks">All tasks<\/a>/);
});
test('an oversized task gets a badge on the board and in its detail', async () => {
  const name = 'T097-large.md';
  const file = new URL('./fixtures/tasks/' + name, import.meta.url);
  await writeFile(file, Buffer.alloc(256 * 1024 + 1, 'a'), { flag: 'wx' });
  try {
    const response = await fetch(origin + '/api/tasks');
    assert.equal(response.status, 200);
    const task = (await response.json()).find(task => task.id === 'T097');
    assert.equal(task.error, 'Task file too large');
    const detail = await fetch(origin + '/tasks/T097');
    assert.equal(detail.status, 200);
    assert.match(await detail.text(), /Task file too large/);
  } finally {
    await unlink(file);
  }
});

test('unreadable tasks get a badge and tasks that vanish during the read are skipped', async () => {
  // Inject filesystem failures after directory enumeration, consistently on Windows and Linux.
  const faultyOrigin = await startHub({ preload: `
    import fs from 'node:fs/promises';
    import { syncBuiltinESMExports } from 'node:module';
    const open = fs.open;
    fs.open = (path, ...args) => {
      const code = path.includes('T014-') ? 'EACCES' : path.includes('T015-') ? 'ENOENT' : null;
      if (code) throw Object.assign(new Error(path), { code });
      return open(path, ...args);
    };
    syncBuiltinESMExports();
  ` });
  const response = await fetch(faultyOrigin + '/api/tasks');
  assert.equal(response.status, 200);
  const tasks = await response.json();
  assert.equal(tasks.find(task => task.id === 'T014').error, 'Unable to read task file');
  assert.equal(tasks.some(task => task.id === 'T015'), false);
  const detail = await fetch(faultyOrigin + '/tasks/T014');
  assert.equal(detail.status, 200);
  assert.match(await detail.text(), /Task file error: Unable to read task file/);
  assert.equal((await fetch(faultyOrigin + '/api/tasks/T015')).status, 404);
  assert.equal((await fetch(faultyOrigin + '/tasks/T015')).status, 404);
});

test('a task replaced between enumeration and open is inaccessible', async () => {
  const swappedOrigin = await startHub({ preload: `
    import { constants } from 'node:fs';
    import fs from 'node:fs/promises';
    import { syncBuiltinESMExports } from 'node:module';
    import { dirname, join } from 'node:path';
    const open = fs.open;
    fs.open = (path, flags) => {
      if (!path.includes('T014-')) return open(path, flags);
      if (constants.O_NOFOLLOW && (flags & constants.O_NOFOLLOW)) {
        throw Object.assign(new Error('Symbolic link'), { code: 'ELOOP' });
      }
      return open(join(dirname(path), 'TEMPLATE.md'), flags);
    };
    syncBuiltinESMExports();
  ` });
  assert.equal((await fetch(swappedOrigin + '/api/tasks/T014')).status, 404);
  const tasks = await (await fetch(swappedOrigin + '/api/tasks')).json();
  assert.equal(tasks.some(task => task.id === 'T014'), false);
});

test('T098-link.md is absent from the board and inaccessible by id', async t => {
  const link = new URL('T098-link.md', fixtureRoot);
  try {
    await symlink('TEMPLATE.md', link, 'file');
  } catch (error) {
    if (process.platform !== 'win32' || !['EACCES', 'EPERM'].includes(error.code)) throw error;
    t.skip('Windows does not grant file symlink creation');
    return;
  }
  try {
    const tasks = await (await fetch(origin + '/api/tasks')).json();
    assert.equal(tasks.some(task => task.id === 'T098'), false);
    assert.equal((await fetch(origin + '/api/tasks/T098')).status, 404);
    assert.equal((await fetch(origin + '/tasks/T098')).status, 404);
  } finally {
    await unlink(link);
  }
});
