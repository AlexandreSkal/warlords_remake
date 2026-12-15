import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { loadTasks } from '../server/files.js';

test('a retired task is valid and listed as Closed', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-tasks-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(join(root, 'T900-old.md'), '---\nid: T900\ntitle: Old idea\nstatus: retired\n---\n\nRetired.\n');
  const [task] = await loadTasks(root);
  assert.equal(task.error, undefined);
  assert.equal(task.status, 'retired');
  assert.equal(task.category, 'Closed');
});
