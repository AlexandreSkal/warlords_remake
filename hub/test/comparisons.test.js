import assert from 'node:assert/strict';
import { copyFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { comparisonsRoute } from '../server/comparisons.js';

async function fixture(t, { missingContent = false } = {}) {
  const directory = await mkdtemp(join(tmpdir(), 'warlords-comparisons-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  await copyFile(new URL('../e2e/fixtures/reference-orphaned-pairings.json', import.meta.url),
    join(directory, 'comparisons.json'));
  const content = missingContent ? join(directory, 'missing-content')
    : fileURLToPath(new URL('../e2e/fixtures/content', import.meta.url));
  return async (method, query, input) => {
    let result;
    await comparisonsRoute({ method }, null, '/api/comparisons', new URLSearchParams(query), {
      body: async () => input,
      json: (_, status, data) => { result = { status, data }; },
      content, directory, reference: join(directory, 'missing-reference'),
    });
    return result;
  };
}

test('the orphan report skips unavailable datasets and still detects missing content', async t => {
  const call = await fixture(t);
  assert.deepEqual(await call('GET', 'orphaned'), {
    status: 200,
    data: {
      pairs: [{ path: 'races/rangers/units/deleted/unit.json', pair: 'units:URES' }],
      missingDatasets: ['units'],
    },
  });
});

test('the orphan report is unavailable when the content root is missing', async t => {
  const call = await fixture(t, { missingContent: true });
  await assert.rejects(call('GET', 'orphaned'), { status: 503, message: 'Content is unavailable.' });
});

test('repeating removal of a missing content pairing succeeds', async t => {
  const call = await fixture(t);
  const input = { path: 'races/rangers/units/deleted/unit.json', remove: 'units:URES' };
  assert.deepEqual(await call('POST', '', input), { status: 200, data: [] });
  assert.deepEqual(await call('POST', '', input), { status: 200, data: [] });
  assert.deepEqual(await call('POST', '', { path: '__proto__', remove: 'units:URES' }),
    { status: 200, data: [] });
});
