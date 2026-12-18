import assert from 'node:assert/strict';
import test from 'node:test';
import { editablePath, validateEditable } from '../public/editable.js';

const mechanic = {
  format: 'warlords-mechanic', version: 1, id: 'morale-aura', name: 'Morale aura',
  status: 'proposed', summary: 'Nearby allies gain morale.',
  parameters: [{ id: 'radius', type: 'number', description: 'Aura radius in tiles.' }],
};

const unit = {
  format: 'warlords-balance-unit', version: 1, id: 'knight', name: 'Knight', race: 'humans',
  stats: { hits: 150, combat: 12, damage: 30, speed: 14, range: 0, setupPoints: 3 },
  damageType: 'slashing',
  armor: { piercing: 3, crushing: 3, slashing: 4, fire: 1, magic: 1 },
  cost: { gold: 200, metal: 50, crystal: 0, stone: 0 },
  rules: [{ mechanic: 'morale-aura', params: { radius: 4 } }],
};

const attribute = {
  format: 'warlords-attribute', version: 1, id: 'command', name: 'Command', kind: 'hero-skill',
  summary: 'Raises conversion radius.', mechanics: ['conversion'],
};

const messages = errors => errors.map(({ field, message }) => field + ': ' + message);

test('editable paths are limited to the balance, mechanics and attributes folders', () => {
  assert.equal(editablePath('mechanics/morale-aura.json')?.kind, 'mechanic');
  assert.equal(editablePath('balance/units/knight.json')?.kind, 'balance-unit');
  assert.equal(editablePath('attributes/command.json')?.kind, 'attribute');
  assert.equal(editablePath('balance/units/knight.json')?.id, 'knight');
  for (const path of ['races/humans/race.json', 'mechanics/../races/x.json', 'mechanics/Knight.json',
    'mechanics/sub/x.json', '/mechanics/x.json', 'balance/x.json', 'attributes/x.md', 'mechanics/x.json\0',
    'feedback/x.json', 'mechanics/-x.json', '', null]) {
    assert.equal(editablePath(path), null, String(path));
  }
});

test('valid mechanic, balance unit and attribute files pass', () => {
  assert.deepEqual(validateEditable('mechanics/morale-aura.json', mechanic), []);
  assert.deepEqual(validateEditable('balance/units/knight.json', unit), []);
  assert.deepEqual(validateEditable('attributes/command.json', attribute), []);
});

test('mechanic status is one of proposed, accepted, implemented or verified', () => {
  for (const status of ['proposed', 'accepted', 'implemented', 'verified']) {
    assert.deepEqual(validateEditable('mechanics/morale-aura.json', { ...mechanic, status }), [], status);
  }
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', { ...mechanic, status: 'done' })),
    ['status: Use one of proposed, accepted, implemented, verified']);
});

test('unknown fields, formats and versions are rejected', () => {
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', { ...mechanic, extra: 1 })),
    ['extra: Unknown field']);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json',
    { ...unit, stats: { ...unit.stats, mana: 3 } })), ['stats.mana: Unknown field']);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', { ...mechanic, version: 2 })),
    ['version: Unsupported version 2 of warlords-mechanic']);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', { ...mechanic, format: 'warlords-attribute' })),
    ['format: Expected warlords-mechanic']);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', [])), [': Expected an object']);
});

test('the id matches the file name and values have the declared types', () => {
  assert.deepEqual(messages(validateEditable('mechanics/other.json', mechanic)),
    ['id: Must match the file name (other)']);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json',
    { ...unit, stats: { ...unit.stats, hits: -1, speed: '14' } })),
  ['stats.hits: Expected a number of at least 0', 'stats.speed: Expected a number of at least 0']);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json',
    { ...unit, rules: [{ mechanic: 'Bad Id' }] })), ['rules.0.mechanic: Expected a lowercase id']);
  assert.deepEqual(messages(validateEditable('attributes/command.json', { ...attribute, name: 'x'.repeat(121) })),
    ['name: Use at most 120 characters']);
});

test('a draft check skips missing required fields but still reports wrong values', () => {
  const { name, summary, ...partial } = mechanic;
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', partial)),
    ['name: Required', 'summary: Required']);
  assert.deepEqual(validateEditable('mechanics/morale-aura.json', partial, { draft: true }), []);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', { ...partial, status: 'x' }, { draft: true })),
    ['status: Use one of proposed, accepted, implemented, verified']);
});

test('files outside the editable folders cannot be validated as editable', () => {
  assert.deepEqual(messages(validateEditable('races/humans/race.json', {})),
    [': This path cannot be edited from the Hub']);
});
