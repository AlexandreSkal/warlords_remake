import { test as base } from '@playwright/test';
import { execFileSync, spawn } from 'node:child_process';
import { cp, mkdtemp, rm, symlink } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';

const hub = fileURLToPath(new URL('../', import.meta.url));
const fixtures = fileURLToPath(new URL('./fixtures/', import.meta.url));

export const test = base.extend({
  referenceFixture: ['reference', { option: true, scope: 'worker' }],
  comparisonsFixture: [null, { option: true, scope: 'worker' }],
  // Adds editable balance and mechanics files and commits the content folder
  // to a fresh git repository, so Pending changes has a baseline.
  editableContent: [false, { option: true, scope: 'worker' }],
  hub: [async ({ referenceFixture, comparisonsFixture, editableContent }, use) => {
    const root = await mkdtemp(join(tmpdir(), 'warlords-e2e-'));
    let server;
    let exited;
    try {
      await cp(fixtures, root, { recursive: true });
      if (comparisonsFixture) {
        await cp(join(fixtures, comparisonsFixture), join(root, 'reverse-engineering', 'comparisons.json'));
      }
      // The UI references read their hand-written regions from the committed notes.
      for (const notes of ['wbc2-ui.json', 'aoe2-ui.json']) {
        await cp(join(hub, '../reverse-engineering/notes', notes), join(root, 'reverse-engineering', 'notes', notes));
      }
      // The Update hook resolves its log directory from the server module's location.
      const isolatedHub = join(root, 'hub');
      await Promise.all(['server', 'public', 'node_modules/three', 'package.json'].map(path =>
        cp(join(hub, path), join(isolatedHub, path), { recursive: true })));
      const content = join(root, 'content');
      await cp(join(hub, 'e2e/fake-orca.cjs'), join(root, 'orca', 'orca.cjs'));
      const tasks = join(root, 'tasks');
      if (editableContent) {
        await cp(join(fixtures, '..', 'fixtures-editable'), content, { recursive: true });
        const git = (...args) => execFileSync('git', ['-c', 'user.name=e2e', '-c', 'user.email=e2e@example.invalid',
          '-c', 'commit.gpgsign=false', ...args], { cwd: content, stdio: 'ignore' });
        git('init', '-q');
        git('add', '-A');
        git('commit', '-q', '-m', 'fixture');
      }
      let taskSymlink = true;
      try {
        await symlink(join(root, 'outside-task.md'), join(tasks, 'T098-link.md'), 'file');
      } catch (error) {
        if (process.platform !== 'win32' || !['EPERM', 'EACCES'].includes(error.code)) throw error;
        taskSymlink = false;
      }

      server = spawn(process.execPath, ['server/index.js'], {
        cwd: isolatedHub,
        env: {
          ...process.env,
          CODEX_BIN: join(root, 'codex-disabled'),
          HUB_HOST: '127.0.0.1',
          HUB_PORT: '0',
          HUB_CONTENT_DIR: content,
          HUB_TASKS_DIR: tasks,
          HUB_REFERENCE_DIR: join(root, referenceFixture),
          HUB_ART_MEDIA_DIR: join(root, 'art-media'),
          HUB_STATE_DIR: join(root, 'hub-state'),
          HUB_PREVIEW_WARM: '0',
          HUB_RACE_ROOM: 'free',
          HUB_BLENDER: join(hub, 'e2e/fake-blender.cjs'),
          HUB_VOICE_PYTHON: join(hub, 'e2e/fake-voice.cjs'),
          ORCA_BIN: join(root, 'orca', 'orca.cjs'),
        },
        stdio: ['ignore', 'pipe', 'pipe'],
      });
      let stderr = '';
      server.stderr.setEncoding('utf8').on('data', chunk => { stderr += chunk; });
      exited = new Promise(resolve => server.once('close', resolve));

      const lines = createInterface({ input: server.stdout });
      let startupTimer;
      let baseURL;
      try {
        baseURL = await new Promise((resolve, reject) => {
          startupTimer = setTimeout(() => reject(new Error('Hub startup timed out: ' + stderr)), 10_000);
          server.once('error', reject);
          server.once('close', code => reject(new Error('Hub exited (' + code + '): ' + stderr)));
          lines.on('line', line => {
            const match = /^Warlords Hub listening on (127\.0\.0\.1:\d+)$/.exec(line);
            if (match) resolve('http://' + match[1]);
          });
        });
      } finally {
        clearTimeout(startupTimer);
        lines.close();
        server.stdout.resume();
      }
      await use({ baseURL, content, orca: join(root, 'orca'), media: join(root, 'art-media'), feedback: join(content, 'feedback'), logs: join(root, 'hub', 'logs'), taskSymlink });
    } finally {
      if (server) {
        server.kill();
        await exited;
      }
      await rm(root, { recursive: true, force: true, maxRetries: 3 });
    }
  }, { scope: 'worker' }],
  baseURL: async ({ hub }, use) => use(hub.baseURL),
});

export { expect } from '@playwright/test';
