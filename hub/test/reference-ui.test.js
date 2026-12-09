import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { manualLabel, referenceGroup, rowName } from '../public/reference.js';

test('the feedback dialog is labelled by its heading', async () => {
  const html = await readFile(new URL('../public/index.html', import.meta.url), 'utf8');
  const label = /<dialog[^>]+aria-labelledby="([^"]+)"/.exec(html);
  assert.ok(label, 'feedback dialog needs aria-labelledby');
  assert.ok(html.includes('<h2 id="' + label[1] + '">Feedback</h2>'));
});

test('record names distinguish repeated building names and omit redundant levels', () => {
  assert.equal(rowName({ name: 'Gold Mine', level: 1, show_level: true }, 0, 'buildings'), 'Gold Mine (level 1)');
  assert.equal(rowName({ name: 'Fortress 3', level: 2, upgrade_chain: true, show_level: false }, 0, 'buildings'), 'Fortress 3');
  assert.equal(rowName({ name: 'Knight', code: 'AHDX' }, 0, 'units'), 'Knight (AHDX)');
  assert.equal(rowName({}, 4, 'items'), 'Record 5');
});

test('reference groups include the races of shared siege and naval units', () => {
  assert.equal(referenceGroup('units', { code: 'ASCA', races: ['Humans', 'Dwarves'] }),
    'Shared (siege/naval): Humans, Dwarves');
  assert.equal(referenceGroup('units', { code: 'ASCA', races: ['Humans'] }), 'Humans');
  assert.equal(referenceGroup('units', { code: 'ACMS', races: [] }), 'Neutral (animal)');
  assert.equal(referenceGroup('manual', { race: 'Allies' }), 'Allies');
  assert.equal(referenceGroup('units', {}), 'Unassigned');
});

test('manual label shows the unmatched count when the total is known', () => {
  assert.equal(manualLabel({ rows: [{}], total: 3 }), 'Unmatched manual rows (1 of 3)');
  assert.equal(manualLabel({ rows: [], total: 0 }), 'Unmatched manual rows (0 of 0)');
  assert.equal(manualLabel({ missing: true, rows: [] }), 'Unmatched manual rows');
});
