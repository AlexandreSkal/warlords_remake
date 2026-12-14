// Expected values for Hub analysis. The lockstep simulation may use a different formula.
// The floor applies to average damage after bonuses and armor, once per landed hit.
// Probabilities and percentage armor are fractions. Negative armor counts as zero.
export function combatOutcome(rules, attacker, defender) {
  const { damage, combatSkill: attackSkill = 0 } = attacker.stats;
  const { armor = {}, combatSkill: defenseSkill = 0 } = defender.stats;
  const rating = Math.max(0, armor[damage.type] ?? 0);
  let damageOnHit = (damage.min + damage.max) / 2;
  // The last applicable bonus for a defender tag wins; unit bonuses follow globals.
  const bonuses = new Map();
  for (const { attackerTag, vsTag, multiplier } of [...(rules.tagBonuses ?? []), ...(attacker.bonuses ?? [])]) {
    if ((!attackerTag || attacker.tags?.includes(attackerTag)) && defender.tags?.includes(vsTag)) {
      bonuses.set(vsTag, multiplier);
    }
  }
  for (const multiplier of bonuses.values()) damageOnHit *= multiplier;
  switch (rules.armorModel) {
    case 'diminishing':
      damageOnHit *= rules.armorCurve.halfReduction / (rules.armorCurve.halfReduction + rating);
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
