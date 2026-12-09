import assert from 'node:assert/strict';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { productionRoute } from '../server/update-status.js';

test('playtests omit malformed and oversized notes and reject bad IDs', async t => {
  const content = await mkdtemp(join(tmpdir(), 'warlords-playtests-'));
  t.after(() => rm(content, { recursive: true, force: true }));
  const directory = join(content, 'playtests');
  await mkdir(directory);
  const valid = '---\ntitle: Fixture\nraces: [rangers]\n---\n# Result\n';
  await writeFile(join(directory, '2026-12-09-valid.md'), valid);
  await writeFile(join(directory, '2026-12-09-malformed.md'), '---\ntitle: Unclosed\n');
  await writeFile(join(directory, '2026-12-09-oversized.md'), valid + 'x'.repeat(256 * 1024));

  async function request(path) {
    let result;
    const context = { content, json: (_, status, body) => { result = { status, body }; } };
    assert.equal(await productionRoute(path, context), true);
    return result;
  }

  const { status, body } = await request('/api/playtests');
  assert.equal(status, 200);
  assert.deepEqual(body.map(note => note.id), ['2026-12-09-valid']);
  for (const id of ['bad-id', '..%2F..%2FAGENTS', '2026-12-09-malformed', '2026-12-09-oversized']) {
    assert.deepEqual(await request('/api/playtests/' + id), { status: 404, body: { error: 'Playtest not found' } });
  }
});
