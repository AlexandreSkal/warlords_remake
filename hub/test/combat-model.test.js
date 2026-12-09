import assert from 'node:assert/strict';
import { test } from 'node:test';

test('combat applies typed armor, a tag multiplier, hit bounds and a damage floor', async () => {
  const { combatOutcome } = await import('../server/models/combat-model.js');
  const rules = {
    armorModel: 'diminishing', armorCurve: { halfReduction: 50 }, minDamage: 2,
    hitChance: { base: 0.7, perSkill: 0.05, min: 0.2, max: 0.95 },
    tagBonuses: [{ vsTag: 'mounted', multiplier: 3 }],
  };
  const attacker = { stats: { combatSkill: 6, damage: { min: 6, max: 14, type: 'piercing' } } };
  const defender = { stats: { combatSkill: 4, armor: { piercing: 50, fire: 400 } }, tags: ['mounted'] };
  const outcome = combatOutcome(rules, attacker, defender);
  assert.equal(outcome.damageOnHit, 15);
  assert.ok(Math.abs(outcome.hitChance - 0.8) < 1e-12);
  assert.ok(Math.abs(outcome.expectedDamage - 12) < 1e-12);
  assert.equal(combatOutcome(rules, attacker, {
    stats: { combatSkill: 50, armor: { piercing: 500 } },
  }).damageOnHit, 2);
  assert.equal(combatOutcome(rules, attacker, { stats: { combatSkill: 50 } }).hitChance, 0.2);
  assert.equal(combatOutcome(rules, attacker, { stats: { combatSkill: 0 } }).hitChance, 0.95);
});
