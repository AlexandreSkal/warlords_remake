import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdir, mkdtemp, rm, symlink, unlink, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { pendingChanges } from '../server/pending-changes.js';

async function repository(t) {
  const root = await mkdtemp(join(tmpdir(), 'warlords-pending-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const write = async (path, text) => {
    await mkdir(dirname(join(root, path)), { recursive: true });
    await writeFile(join(root, path), text);
  };
  const git = (...args) => execFileSync('git', ['-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
    '-c', 'commit.gpgsign=false', ...args], { cwd: root });
  git('init', '-q');
  await write('README.md', 'root\n');
  await write('content/mechanics/conversion.json', '{\n  "status": "proposed"\n}\n');
  await write('content/races/humans/race.json', '{}\n');
  await write('content/feedback/old.json', '{}\n');
  git('add', '-A');
  git('commit', '-q', '-m', 'seed');
  return { root, content: join(root, 'content'), write };
}

test('pending changes list content files changed since the last commit, with a diff', async t => {
  const { root, content, write } = await repository(t);
  await write('content/mechanics/conversion.json', '{\n  "status": "accepted"\n}\n');
  await write('content/attributes/command.json', '{"name":"Command"}\n');
  await unlink(join(content, 'races/humans/race.json'));
  await write('README.md', 'changed outside content\n');
  await write('content/feedback/new.json', '{}\n');
  await write('secret.txt', 'outside secret\n');
  await symlink(join(root, 'secret.txt'), join(content, 'leak.json'));

  const { available, files } = await pendingChanges(content);
  assert.equal(available, true);
  assert.deepEqual(files.map(({ path, status }) => [path, status]), [
    ['attributes/command.json', 'added'],
    ['leak.json', 'added'],
    ['mechanics/conversion.json', 'modified'],
    ['races/humans/race.json', 'deleted'],
  ]);
  const [added, leak, modified, deleted] = files;
  assert.doesNotMatch(leak.diff, /outside secret/);
  assert.match(modified.diff, /^- {2}"status": "proposed"$/m);
  assert.match(modified.diff, /^\+ {2}"status": "accepted"$/m);
  assert.match(added.diff, /^\+\{"name":"Command"\}$/m);
  assert.match(deleted.diff, /^-\{\}$/m);
});

test('pending changes report when content is not in a git repository', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-nogit-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const result = await pendingChanges(root);
  assert.equal(result.available, false);
  assert.deepEqual(result.files, []);
});
