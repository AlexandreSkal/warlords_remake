import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { loadSearchIndex } from '../server/search-index.js';

const fixture = path => fileURLToPath(new URL('../e2e/fixtures/' + path, import.meta.url));
const searchContent = fileURLToPath(new URL('./fixtures/search-content/', import.meta.url));

test('search encodes the region identifier in the canonical world URL', async () => {
  const index = await loadSearchIndex({
    content: searchContent,
    knowledge: fixture('content/knowledge'),
    tasks: fixture('tasks'),
    reference: fixture('absent-reference'),
  });
  assert.equal(index.find(entry => entry.type === 'Regions')?.url, '/world/frontier?region=river%26hill%23east');
});

test('search skips malformed races and units while keeping valid records', async () => {
  const index = await loadSearchIndex({
    content: searchContent,
    knowledge: fixture('content/knowledge'),
    tasks: fixture('tasks'),
    reference: fixture('absent-reference'),
  });
  assert.deepEqual(index.filter(entry => ['Races', 'Units'].includes(entry.type)), [
    { type: 'Races', title: 'Rangers', url: '/races/rangers' },
    { type: 'Units', title: 'Sentinel', url: '/races/rangers/units/sentinel' },
  ]);
});

test('search distinguishes reference buildings by level', async () => {
  const index = await loadSearchIndex({
    content: fixture('content'),
    knowledge: fixture('content/knowledge'),
    tasks: fixture('tasks'),
    reference: fileURLToPath(new URL('./fixtures/search-reference/', import.meta.url)),
  });
  assert.deepEqual(index.filter(entry => entry.type === 'Reference'), [
    { type: 'Reference', title: 'Crystal Mine (level 1)', url: '/reference/buildings/BRC1' },
    { type: 'Reference', title: 'Crystal Mine (level 2)', url: '/reference/buildings/BRC2' },
  ]);
});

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
