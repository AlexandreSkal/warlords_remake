import assert from 'node:assert/strict';
import { test } from 'node:test';
import { combatOutcome } from '../server/models/combat-model.js';

test('combat floors average damage and a conditional unit bonus overrides the global bonus', () => {
  const rules = {
    armorModel: 'flat', minDamage: 4, hitChance: { base: 0.5, perSkill: 0, min: 0, max: 1 },
    tagBonuses: [{ attackerTag: 'archer', vsTag: 'mounted', multiplier: 3 }],
  };
  const attacker = { tags: ['archer'], stats: { damage: { min: 2, max: 14, type: 'pierce' } } };
  const defender = { tags: ['mounted'], stats: { armor: { pierce: 6 } } };
  assert.equal(combatOutcome(rules, { ...attacker, tags: [] }, defender).damageOnHit, 4);
  assert.equal(combatOutcome(rules, attacker, defender).expectedDamage, 9);
  assert.equal(combatOutcome(rules, {
    ...attacker, bonuses: [{ vsTag: 'mounted', multiplier: 2 }],
  }, defender).expectedDamage, 5);
});

test('combat handles percentage and flat armor and clamps negative armor to zero', () => {
  const rules = { minDamage: 1, hitChance: { base: 1, perSkill: 0, min: 0, max: 1 } };
  const attacker = { stats: { damage: { min: 10, max: 10, type: 'pierce' } } };
  const defender = armor => ({ stats: { armor: { pierce: armor } } });
  assert.equal(combatOutcome({ ...rules, armorModel: 'percentage' }, attacker, defender(0.3)).expectedDamage, 7);
  assert.equal(combatOutcome({ ...rules, armorModel: 'flat' }, attacker, defender(3)).expectedDamage, 7);
  for (const armorModel of ['percentage', 'flat', 'diminishing']) {
    assert.equal(combatOutcome({
      ...rules, armorModel, armorCurve: { halfReduction: 50 },
    }, attacker, defender(-3)).expectedDamage, 10);
  }
  assert.throws(() => combatOutcome({ ...rules, armorModel: 'unknown' }, attacker, defender(3)), RangeError);
});
