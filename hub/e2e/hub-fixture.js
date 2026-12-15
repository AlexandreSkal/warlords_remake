import { test as base } from '@playwright/test';
import { spawn } from 'node:child_process';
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
  hub: [async ({ referenceFixture, comparisonsFixture }, use) => {
    const root = await mkdtemp(join(tmpdir(), 'warlords-e2e-'));
    let server;
    let exited;
    try {
      await cp(fixtures, root, { recursive: true });
      if (comparisonsFixture) {
        await cp(join(fixtures, comparisonsFixture), join(root, 'reverse-engineering', 'comparisons.json'));
      }
      // The Update hook resolves its log directory from the server module's location.
      const isolatedHub = join(root, 'hub');
      await Promise.all(['server', 'public', 'node_modules/three', 'package.json'].map(path =>
        cp(join(hub, path), join(isolatedHub, path), { recursive: true })));
      const content = join(root, 'content');
      const tasks = join(root, 'tasks');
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
          CLAUDE_BIN: join(root, 'claude-disabled'),
          HUB_HOST: '127.0.0.1',
          HUB_PORT: '0',
          HUB_CONTENT_DIR: content,
          HUB_TASKS_DIR: tasks,
          HUB_REFERENCE_DIR: join(root, referenceFixture),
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
      await use({ baseURL, feedback: join(content, 'feedback'), logs: join(root, 'hub', 'logs'), taskSymlink });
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
