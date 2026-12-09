import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createInterface } from 'node:readline';
import { after, before, test } from 'node:test';
import { fileURLToPath } from 'node:url';

let server;
let origin;

before(async () => {
  server = spawn(process.execPath, [fileURLToPath(new URL('../server/index.js', import.meta.url))], {
    env: {
      ...process.env,
      HUB_HOST: '127.0.0.1',
      HUB_PORT: '0',
      HUB_TASKS_DIR: fileURLToPath(new URL('./fixtures/tasks/', import.meta.url)),
    },
    stdio: ['ignore', 'pipe', 'inherit'],
  });
  const output = createInterface({ input: server.stdout });
  const [line] = await once(output, 'line', { signal: AbortSignal.timeout(5000) });
  assert.match(line, /^Warlords Hub listening on 127\.0\.0\.1:\d+$/);
  origin = 'http://' + line.split(' ').at(-1);
});

after(async () => {
  if (!server?.pid || server.exitCode !== null || server.signalCode !== null) return;
  const exited = once(server, 'exit');
  server.kill();
  await exited;
});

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
    implementer: 'codex', depends_on: ['T002', 'T009'], owner_action: '',
  });
  assert.equal(tasks[4].title, 'Plan next step');
  assert.ok(tasks.find(task => task.id === 'T014').error);
});

test('a task id resolves only to a task file and returns the raw body', async () => {
  const response = await fetch(origin + '/api/tasks/T010');
  assert.equal(response.status, 200);
  const { frontMatter, body } = await response.json();
  assert.equal(frontMatter.id, 'T010');
  assert.deepEqual(frontMatter.depends_on, ['T002', 'T009']);
  assert.equal(body.replaceAll('\r\n', '\n'), '\nLine one\n<script>alert("fixture")</script> & text\n');
  for (const id of ['T999', 'TEMPLATE', 'T010-active.md', 'T010%0A', '..%2F..%2Fpackage.json', '..%5C..%5Cpackage.json']) {
    assert.equal((await fetch(origin + '/api/tasks/' + id)).status, 404, id);
  }
});

test('the board exposes owner actions and collapses closed tasks, with escaped task details', async () => {
  const board = await fetch(origin + '/tasks');
  assert.equal(board.status, 200);
  const html = await board.text();
  assert.match(html, /href="\/tasks">Tasks<\/a>/);
  assert.match(html, /Todo by user \(2\)[\s\S]*Confirm #2 &amp; continue[\s\S]*Working \(2\)[\s\S]*Open \(4\)/);
  assert.match(html, /<details id="closed-tasks">\s*<summary>Closed \(1\)<\/summary>[\s\S]*T013/);
  assert.match(html, /T014[\s\S]*Task file error/);

  const detail = await fetch(origin + '/tasks/T010');
  assert.equal(detail.status, 200);
  const page = await detail.text();
  assert.match(page, /<th scope="row">depends_on<\/th><td>T002, T009<\/td>/);
  assert.match(page, /<pre[^>]*>[\s\S]*&lt;script&gt;alert\("fixture"\)&lt;\/script&gt; &amp; text[\s\S]*<\/pre>/);
  assert.doesNotMatch(page, /<script>alert\("fixture"\)<\/script>/);
  assert.equal((await fetch(origin + '/tasks/T999')).status, 404);
});
