import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { writeJson } from '../server/files.js';
import { worldRoute } from '../server/world-route.js';

test('the neutral catalogue skips malformed JSON and warns about mismatched IDs', async t => {
  const root = await mkdtemp(join(tmpdir(), 'warlords-neutrals-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const broken = 'neutral/units/broken/broken.json';
  const wolf = 'neutral/units/wolf/wolf.json';
  await writeJson(join(root, 'neutral/units/broken'), 'broken.json', {});
  await writeFile(join(root, broken), '{ invalid');
  await writeJson(join(root, 'neutral/units/wolf'), 'wolf.json', { id: 'other', name: 'Wolf' });
  const warn = t.mock.method(console, 'warn', () => {});

  const result = await worldRoute(null, '/api/world/neutrals', root, (_, status, body) => ({ status, body }));
  assert.deepEqual(result, {
    status: 200,
    body: { units: [{ id: 'wolf', name: 'Wolf', path: wolf }], objects: [] },
  });
  const messages = warn.mock.calls.map(call => call.arguments.join(' '));
  assert.ok(messages.some(message => message.includes(broken) && /invalid json/i.test(message)));
  assert.ok(messages.some(message => message.includes(wolf) && message.includes('other') && /id/i.test(message)));
});
