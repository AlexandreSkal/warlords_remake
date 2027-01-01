import assert from 'node:assert/strict';
import test from 'node:test';
import { editablePath, mechanicCatalog, validateEditable } from '../public/editable.js';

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

test('a table has room for a row for each skill level or unit, up to 200', () => {
  const rows = count => ({ ...mechanic, tables: [{ id: 'levels', name: 'Levels', columns: ['Skill'], rows: Array.from({ length: count }, (_, level) => [level]) }] });
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', rows(200))), []);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', rows(201))), ['tables.0.rows: Use at most 200 entries']);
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

const catalog = mechanicCatalog([
  mechanic,
  { ...mechanic, id: 'damage-multiplier', parameters: [{ id: 'vs-tag', type: 'id' }, { id: 'multiplier', type: 'number', default: 2 }] },
]);

test('rules must reference a mechanic id from the catalog and its declared parameters', () => {
  assert.deepEqual(validateEditable('balance/units/knight.json', unit, { catalog }), []);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json',
    { ...unit, rules: [{ mechanic: 'teleport' }] }, { catalog })),
  ['rules.0.mechanic: Unknown mechanic teleport']);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json',
    { ...unit, rules: [{ mechanic: 'damage-multiplier', params: { 'vs-tag': 'cavalry', speed: 2 } }] }, { catalog })),
  ['rules.0.params.speed: damage-multiplier has no parameter speed']);
  assert.deepEqual(messages(validateEditable('attributes/command.json', attribute, { catalog })),
    ['mechanics.0: Unknown mechanic conversion']);
  // Without a catalog only the shape is checked.
  assert.deepEqual(validateEditable('balance/units/knight.json', { ...unit, rules: [{ mechanic: 'teleport' }] }), []);
});

test('balance sheets carry races, tags, view, build time, army points and rule notes', () => {
  const sheet = { ...unit, races: ['humans', 'dwarves'], tags: ['cavalry'],
    stats: { ...unit.stats, view: 'short', buildTime: 110, armyPoints: 0.25 },
    rules: [{ mechanic: 'morale-aura', params: { radius: 4 }, note: 'Manual: adds +1 Morale.' }] };
  assert.deepEqual(validateEditable('balance/units/knight.json', sheet), []);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json',
    { ...sheet, stats: { ...sheet.stats, view: 'far' } })),
  ['stats.view: Use one of very-short, short, average, long, very-long, extreme']);
  const attributes = { str: 6, dex: 4, int: 5, cha: 5 };
  assert.deepEqual(validateEditable('balance/units/knight.json', { ...sheet, attributes }), []);
  assert.deepEqual(messages(validateEditable('balance/units/knight.json', { ...sheet, attributes: { ...attributes, cha: -1, luck: 1 } })).length, 2);
});

test('mechanics have a category, parameter defaults and lookup tables', () => {
  const full = { ...mechanic, category: 'combat',
    parameters: [{ id: 'radius', type: 'number', default: 4, description: 'Cells.' }],
    tables: [{ id: 'morale', name: 'Morale', columns: ['Skill', 'Combat'], rows: [[1, 0], [2, 1]] }] };
  assert.deepEqual(validateEditable('mechanics/morale-aura.json', full), []);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json', { ...full, category: 'magic-ish' })),
    ['category: Use one of combat, magic, economy, progression, movement, buildings, interface']);
  assert.deepEqual(messages(validateEditable('mechanics/morale-aura.json',
    { ...full, tables: [{ ...full.tables[0], rows: [[1, 0, 3]] }] })),
  ['tables.0.rows.0: Expected 2 values, one per column']);
});

test('attributes can state their formula', () => {
  assert.deepEqual(validateEditable('attributes/command.json', { ...attribute, formula: 'CHA+CHA' }), []);
});
