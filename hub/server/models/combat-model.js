// Probabilities and percentage armor are fractions. Each matching tag bonus
// multiplies damage once, before armor and the minimum damage per hit.
export function combatOutcome(rules, attacker, defender) {
  const { damage, combatSkill: attackSkill = 0 } = attacker.stats;
  const { armor = {}, combatSkill: defenseSkill = 0 } = defender.stats;
  const rating = armor[damage.type] ?? 0;
  let damageOnHit = (damage.min + damage.max) / 2;
  for (const { vsTag, multiplier } of [...(rules.tagBonuses ?? []), ...(attacker.bonuses ?? [])]) {
    if (defender.tags?.includes(vsTag)) damageOnHit *= multiplier;
  }
  switch (rules.armorModel) {
    case 'diminishing':
      damageOnHit *= rules.armorCurve.halfReduction / (rules.armorCurve.halfReduction + Math.max(0, rating));
      break;
    case 'percentage':
      damageOnHit *= 1 - Math.min(1, rating);
      break;
    case 'flat':
      damageOnHit -= rating;
      break;
    default:
      throw new RangeError('Unknown armor model: ' + rules.armorModel);
  }
  damageOnHit = Math.max(rules.minDamage, damageOnHit);
  const { base, perSkill, min, max } = rules.hitChance;
  const hitChance = Math.min(max, Math.max(min, base + perSkill * (attackSkill - defenseSkill)));
  return { damageOnHit, hitChance, expectedDamage: damageOnHit * hitChance };
}
