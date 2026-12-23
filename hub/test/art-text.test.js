import assert from 'node:assert/strict';
import test from 'node:test';
import { describe, summarise } from '../public/art-text.js';

test('the short line keeps what a person needs from a note', () => {
  assert.equal(summarise('Veteran (option A) with a smaller hat and a fuller beard, full detail (T145)'),
    'Veteran (option A) with a smaller hat and a fuller beard, full detail');
  assert.equal(summarise('T137 tier 1: haft inside the closed hand, shield near the wrist (answers r001)'),
    'Tier 1: haft inside the closed hand, shield near the wrist');
  assert.equal(summarise('Option E, sheepskin hat: leather coat; three views and a battle scene (T145)'), 'Option E, sheepskin hat: leather coat');
  assert.equal(summarise('Blender model, 1.35 m tall. Procedural materials.'), 'Blender model, 1.35 m tall');
  assert.equal(summarise(''), '');
  assert.equal(summarise('(T145)'), '');
});

test('details are sorted by subject and in plain words', () => {
  const { about, inspiration, check, made, prompt, technical } = describe({
    id: 'v002', created: '2026-12-23T10:00:00.000Z', author: 'claude', note: 'Longer beard (T145)', basedOn: 'v001',
    sources: ['concept/option-a@v001'], files: [], verdict: { result: 'soft_fail', reason: 'boss covers the anvil' },
    tool: { provider: 'OpenAI ImageGen', references: ['WBC2 portrait'], prompt: 'a dwarf', settings: 'HD', job: 'x1', fps: 24 },
  });
  assert.equal(about, 'Longer beard (T145)');
  assert.deepEqual(inspiration, ['WBC2 portrait']);
  assert.deepEqual(check, { title: 'Usable, with points to watch', reason: 'boss covers the anvil' });
  assert.deepEqual(made, ['OpenAI ImageGen', 'HD']);
  assert.equal(prompt, 'a dwarf');
  assert.deepEqual(technical, [['job', 'x1'], ['fps', '24']]);
  assert.equal(describe({ id: 'v001', files: [], verdict: null, tool: null, note: '' }).check, null);
  assert.equal(describe({ id: 'v001', files: [], verdict: { result: 'pass', reason: '' } }).check.title, 'Passed its check');
  // A reference that is not a list, or a nested value, still shows.
  const odd = describe({ id: 'v001', files: [], tool: { references: 'sheet', source: { a: 1 } } });
  assert.deepEqual(odd.inspiration, ['sheet']);
  assert.deepEqual(odd.technical, [['source', '{"a":1}']]);
});
