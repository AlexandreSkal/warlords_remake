import assert from 'node:assert/strict';
import { test } from 'node:test';
import { validateContent } from '../server/schema/index.js';

test('combat validation reports missing parameters and warns about an undeclared damage type', () => {
  const report = validateContent({
    'systems/combat.json': { damageTypes: ['slash'], armorModel: 'diminishing' },
    'races/guard/race.json': { name: 'Guard', draft: true },
    'races/guard/units/scout/unit.json': {
      name: 'Scout', draft: true, stats: { damage: { type: 'fire', min: 2, max: 3 } },
    },
  });
  assert.deepEqual(report.errors.map(issue => issue.path), [
    'systems/combat.json#armorCurve', 'systems/combat.json#hitChance',
  ]);
  assert.ok(report.warnings.some(issue => issue.path.endsWith('#stats.damage.type')));
});
