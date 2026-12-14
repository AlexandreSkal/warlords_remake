import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadSearchIndex } from '../server/search-index.js';

const fixture = path => fileURLToPath(new URL('../e2e/fixtures/' + path, import.meta.url));

test('search includes game entities when reference data is absent', async () => {
  const index = await loadSearchIndex({
    content: fixture('content'),
    knowledge: fixture('content/knowledge'),
    tasks: fixture('tasks'),
    reference: fixture('absent-reference'),
  });
  assert.ok(index.some(entry => entry.url === '/races/rangers/units/sentinel'));
  assert.ok(!index.some(entry => entry.type === 'Reference'));
  for (const [url, title] of [
    ['/races/rangers/hero', 'Ranger Champion'],
    ['/heroes/classes/trail-warden', 'Trail Warden'],
    ['/magic/mist/spells/veil', 'Veil'],
    ['/world/neutral/units/wolf', 'Wolf'],
  ]) {
    assert.equal(index.find(entry => entry.url === url)?.title, title, url);
  }
});
